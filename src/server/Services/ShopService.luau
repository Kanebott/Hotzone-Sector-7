--!strict
-- Everything that is sold: game passes, developer product receipts, ruble crates, looks, insurance and the season.
-- The client only asks; prices, ownership and rolls are decided here. Purchases are kept in the saved data.
local HttpService = game:GetService("HttpService")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Shop = require(Shared.Config.Shop)
local Season = require(Shared.Config.Season)
local Skins = require(Shared.Config.Skins)
local Weapons = require(Shared.Config.Weapons)
local Inventory = require(Shared.Logic.Inventory)
local ShopLogic = require(Shared.Logic.Shop)
local SeasonLogic = require(Shared.Logic.Season)
local Cosmetics = require(Shared.Models.Cosmetics)
local DataService = require(script.Parent.DataService)
local EconomyService = require(script.Parent.EconomyService)
local NetService = require(script.Parent.NetService)

local SAVE_WAIT = 12 -- seconds a receipt waits for the save that holds it
local EMOTE_PAUSE = 1.5

local ShopService = {}

-- Whether Roblox allows this player paid random items. Until that is known the answer is no.
local policy: { [Player]: boolean } = {}
local emoted: { [Player]: number } = {}
local random = Random.new()

local function dress(player: Player)
	local data = DataService.get(player)
	local character = player.Character
	if data and character then
		Cosmetics.outfit(character, data.shop.outfit)
	end
end

local function give(player: Player, data: any, product: Shop.Product)
	local gives, state = product.gives, data.shop
	if gives.rubles then
		EconomyService.change(player, gives.rubles, "IAP", product.name)
	end
	if gives.insurance then
		state.policies += gives.insurance
	end
	if gives.season then
		SeasonLogic.roll(data.season, os.time())
		-- Bought for a season that already has it (two windows at once): the money is not simply gone.
		if data.season.premium then
			EconomyService.change(player, 8000, "IAP", product.name)
		end
		data.season.premium = true
	end
	if gives.crate then
		local key = ShopLogic.roll(gives.crate, random:NextNumber())
		local rubles = ShopLogic.receive(state, key)
		if rubles > 0 then
			EconomyService.change(player, rubles, "IAP", key)
		end
		NetService.send(player, "CrateResult", { crate = gives.crate, key = key, rubles = rubles })
	end
	if gives.starter then
		local stash = Inventory.copy(DataService.stash(data))
		local nextUid = DataService.uids(data)
		for _, item in Shop.StarterItems do
			Inventory.add(stash, nextUid, item.id, item.n)
		end
		DataService.setStash(data, stash) -- may overflow: nothing bought is ever lost
		state.starter = true
		state.owned.CharmFirstOut = true
	end
end

local function productOf(id: number): Shop.Product?
	for _, product in Shop.Products do
		if product.id == id and id ~= 0 then
			return product
		end
	end
	return nil
end

-- Roblox asks again until the answer is PurchaseGranted, so that is only said once the grant is saved.
local function receipt(info: any): Enum.ProductPurchaseDecision
	local later = Enum.ProductPurchaseDecision.NotProcessedYet
	local player = Players:GetPlayerByUserId(info.PlayerId)
	local product = productOf(info.ProductId)
	if not player or not product or DataService.isTravelling(player) then
		return later
	end
	local data = DataService.get(player)
	if not data then
		return later
	end
	local id = info.PurchaseId
	if not data.receipts[id] then
		data.receipts[id] = true
		give(player, data, product)
		DataService.sync(player)
	end
	local waited = 0
	while not DataService.isSaved(player, id) do
		if waited % 4 == 0 then
			DataService.saveNow(player)
		end
		waited += task.wait(0.5)
		if waited >= SAVE_WAIT or player.Parent ~= Players then
			return later
		end
	end
	return Enum.ProductPurchaseDecision.PurchaseGranted
end

local function setPass(player: Player, key: string, owned: boolean)
	local data = DataService.get(player)
	if data then
		data.shop.passes[key] = owned or nil
		DataService.sync(player)
	end
end

-- After the save is loaded: passes, the player's policy, the outfit.
function ShopService.join(player: Player)
	player.CharacterAdded:Connect(function()
		task.defer(dress, player)
	end)
	task.spawn(function()
		local ok, info: any = pcall(function()
			return PolicyService:GetPolicyInfoForPlayerAsync(player)
		end)
		if ok and player.Parent == Players then
			policy[player] = info.ArePaidRandomItemsRestricted == false
			DataService.setCrates(player, policy[player])
			DataService.sync(player)
		end
	end)
	for key, pass in Shop.Passes do
		if pass.id ~= 0 then
			task.spawn(function()
				local ok, owned = pcall(function()
					return MarketplaceService:UserOwnsGamePassAsync(player.UserId, pass.id)
				end)
				if ok and player.Parent == Players then
					setPass(player, key, owned)
				end
			end)
		end
	end
end

function ShopService.start(isInRun: (Player) -> boolean)
	MarketplaceService.ProcessReceipt = receipt
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player: Player, passId: number, bought: boolean)
		for key, pass in Shop.Passes do
			if bought and pass.id == passId and passId ~= 0 then
				setPass(player, key, true)
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		policy[player] = nil
		emoted[player] = nil
	end)

	-- Like HideoutService: only between runs, and the change is sent back.
	local function on(name: string, handler: (player: Player, data: any, ...any) -> (boolean, string?))
		NetService.on(name, function(player, ...)
			local data = DataService.get(player)
			if not data then
				return false, "NotReady"
			elseif isInRun(player) then
				return false, "InRun"
			elseif DataService.isTravelling(player) then
				return false, "Busy"
			end
			local ok, code = handler(player, data, ...)
			if ok then
				DataService.sync(player)
			end
			return ok, code
		end)
	end

	-- Opens Roblox's own purchase window. `key` is a product, or a pass as "pass:Stash".
	on("ShopBuy", function(player, data, key: string)
		local passKey = key:match("^pass:(.+)$")
		if passKey then
			local pass = Shop.Passes[passKey]
			if not pass then
				return false, "NotAllowed"
			elseif data.shop.passes[passKey] then
				return false, "Owned"
			elseif pass.id == 0 then
				return false, "NotForSale"
			end
			MarketplaceService:PromptGamePassPurchase(player, pass.id)
			return true
		end
		local product = Shop.Products[key]
		if not product then
			return false, "NotAllowed"
		end
		local gives = product.gives
		if gives.crate and not policy[player] then
			return false, "Restricted"
		end
		if gives.starter and data.shop.starter then
			return false, "Owned"
		elseif gives.insurance and data.shop.policies + gives.insurance > Shop.InsuranceHeld then
			return false, "TooMany"
		elseif gives.season then
			SeasonLogic.roll(data.season, os.time())
			if data.season.premium then
				return false, "Owned"
			elseif not SeasonLogic.running(os.time()) then
				return false, "NotForSale"
			end
		end
		if product.id == 0 then
			return false, "NotForSale"
		end
		MarketplaceService:PromptProductPurchase(player, product.id)
		return true
	end)

	on("BuyCosmetic", function(player, data, key: string)
		local thing = Shop.Cosmetics[key]
		if not thing or thing.only then
			return false, "NotAllowed"
		elseif data.shop.owned[key] then
			return false, "Owned"
		elseif not EconomyService.change(player, -Shop.CosmeticPrice[thing.rarity], "Shop", key) then
			return false, "NoMoney"
		end
		data.shop.owned[key] = true
		return true
	end)

	-- `slot`: "outfit", "effect", "charm:<weapon id>" or "skin:<weapon id>". An empty key takes it off.
	on("EquipCosmetic", function(player, data, slot: string, key: string)
		local thing = Shop.Cosmetics[key]
		if key ~= "" and (not thing or not data.shop.owned[key]) then
			return false, "NotOwned"
		end
		local kind, weapon = slot, ""
		local first, second = slot:match("^(%a+):(%a+%w*)$")
		if first then
			kind, weapon = first, second :: string
		end
		if thing and thing.kind ~= kind then
			return false, "NotAllowed"
		end
		if kind == "outfit" and weapon == "" then
			data.shop.outfit = key
			dress(player)
		elseif kind == "effect" and weapon == "" then
			data.shop.effect = key
		elseif (kind == "charm" or kind == "skin") and Weapons.Types[weapon] then
			local skin = Skins[key]
			if skin and skin.weapon and skin.weapon ~= weapon then
				return false, "DoesNotFit"
			end
			local worn = if kind == "skin" then data.shop.skins else data.shop.charms
			worn[weapon] = if key == "" then nil else key
		else
			return false, "NotAllowed"
		end
		return true
	end)

	on("ArmInsurance", function(_, data, armed: boolean)
		if armed and data.shop.policies < 1 then
			return false, "NotOwned"
		elseif armed and ShopLogic.insuredLeft(data.shop, os.time()) < 1 then
			return false, "DailyLimit"
		end
		data.shop.armed = armed
		return true
	end)

	on("ClaimSeason", function(player, data, tier: number, premium: boolean)
		SeasonLogic.roll(data.season, os.time())
		local reward, code = SeasonLogic.claim(data.season, tier, premium)
		if not reward then
			return false, code
		end
		if reward.cosmetic then
			data.shop.owned[reward.cosmetic] = true
		end
		if reward.rubles then
			EconomyService.change(player, reward.rubles, "Gameplay", Season.Id)
		end
		return true
	end)

	-- Others see it on the character; the player's own camera steps back to watch.
	on("PlayEmote", function(player, data, key: string)
		local thing = Shop.Cosmetics[key]
		if not thing or thing.kind ~= "emote" or not data.shop.owned[key] then
			return false, "NotOwned"
		end
		local now = workspace:GetServerTimeNow()
		if now - (emoted[player] or 0) < EMOTE_PAUSE then
			return false, "Cooldown"
		end
		emoted[player] = now
		local character = player.Character
		if character then
			character:SetAttribute("Emote", `{key}:{HttpService:GenerateGUID(false)}`)
		end
		return true
	end)
end

return ShopService
