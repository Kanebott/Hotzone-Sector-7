--!strict
-- The shop tab: crates of looks with their odds, ruble pouches, upgrades, looks and weapon skins. Robux prices come from Roblox.
local MarketplaceService = game:GetService("MarketplaceService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Shop = require(ReplicatedStorage.Shared.Config.Shop)
local Skins = require(ReplicatedStorage.Shared.Config.Skins)
local ShopLogic = require(ReplicatedStorage.Shared.Logic.Shop)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../../Controllers/State")
local Components = require("../Components")
local SkinViewer = require("../SkinViewer")
local Colors = require("../Theme")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")

export type Host = { redraw: () -> (), close: () -> () }

local CATEGORIES = { "CRATES", "RUBLES", "UPGRADES", "LOOKS", "WEAPON SKINS" }
local KINDS = { { "charm", "CHARMS" }, { "outfit", "SQUAD OUTFITS" }, { "effect", "EFFECTS" }, { "emote", "EMOTES" } }
local RARITY_ORDER: { [string]: number } = { Common = 1, Rare = 2, Legendary = 3 }

local Page = {}

local category = 1
local kind = 1
local scrolled = Vector2.zero
local skinsScrolled = Vector2.zero

local prices: { [number]: number } = {}
local asked: { [number]: boolean } = {}

-- The Robux price of an id as Roblox gives it (regional); the one in the config until it is known.
local function price(sale: Shop.Sale, pass: boolean, redraw: () -> ()): string
	local id = sale.id
	if id ~= 0 and not asked[id] then
		asked[id] = true
		task.spawn(function()
			local ok, info: any = pcall(function()
				return MarketplaceService:GetProductInfoAsync(id, if pass then Enum.InfoType.GamePass else Enum.InfoType.Product)
			end)
			if ok and info and info.PriceInRobux then
				prices[id] = info.PriceInRobux
				redraw()
			else
				asked[id] = nil
			end
		end)
	end
	return `R$ {Kit.money(prices[id] or sale.robux)}`
end

local function buy(key: string)
	Components.request("ShopBuy", key)
end

local function scroller(parent: Instance, name: string, x: number, y: number, w: number, h: number, height: number): ScrollingFrame
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = name
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.Position = UDim2.fromOffset(x, y)
	scroll.Size = UDim2.fromOffset(w, h)
	scroll.CanvasSize = UDim2.fromOffset(0, height)
	scroll.ScrollBarThickness = 6
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.Selectable = false
	scroll.Parent = parent
	return scroll
end

local function percent(value: number): string
	return (string.format("%.3f", value):gsub("0+$", ""):gsub("%.$", "")) .. "%"
end

local function crates(canvas: Instance, profile: Types.ProfileView, host: Host)
	if not profile.crates then
		local panel = Kit.panel(canvas, 316, 91, 1322, 824, "CRATES")
		Kit.text(panel, 661, 360, "Crates are not available in your region.", 34, Theme.Muted, "Center", 900)
		return
	end
	for index, key in Shop.CrateOrder do
		local crate = Shop.Crates[key]
		local panel = Kit.panel(canvas, 316 + (index - 1) * 444, 91, 434, 824, string.upper(crate.name))
		panel.Name = `Crate{key}`
		Kit.text(panel, 18, 52, crate.text, 21, Theme.Muted, "Left", 398)
		local shares = {}
		for _, rarity in Shop.Rarities do
			local share = Kit.rect(panel, 18 + #shares * 134, 98, 130, 28, Theme.Slot, Colors.Rarity[rarity])
			Kit.text(share, 65, 4, `{string.upper(rarity)} {crate.odds[rarity]}%`, 16, Colors.Rarity[rarity], "Center", 130).TextWrapped = false
			table.insert(shares, share)
		end
		Kit.text(panel, 18, 132, "LOOKS ONLY", 22)
		Kit.text(panel, 416, 132, "CHANCE", 22, Theme.Text, "Right", 140)
		-- Every possible outcome with its chance, before anything is paid.
		local outcomes = ShopLogic.odds(key)
		local list = scroller(panel, "Odds", 8, 164, 418, 512, #outcomes * 46)
		for row, outcome in outcomes do
			local thing = Shop.Cosmetics[outcome.key]
			local line = Kit.rect(list, 4, (row - 1) * 46, 402, 42, Theme.Slot, Theme.Line)
			Kit.rect(line, 0, 0, 5, 42, Colors.Rarity[thing.rarity])
			local label = Kit.text(line, 18, 10, thing.name, 20)
			label.TextWrapped = false
			Kit.text(line, 280, 12, string.upper(thing.kind), 16, Theme.Muted, "Right", 90)
			Kit.text(line, 392, 10, percent(outcome.percent), 20, Colors.Rarity[thing.rarity], "Right", 90)
		end
		local refunds = Shop.DuplicateRubles
		Kit.text(panel, 217, 682, `Already yours? You get {refunds.Common} / {refunds.Rare} / {Kit.money(refunds.Legendary)} ₽.`, 17, Theme.Muted, "Center", 420).TextWrapped = false
		local product = Shop.Products[crate.product]
		Kit.button(panel, `Open{key}`, 18, 750, 398, 58, `OPEN · {price(product, false, host.redraw)}`, "green", function()
			buy(crate.product)
		end)
		Kit.text(panel, 217, 712, "Chances are rounded.", 16, Theme.Muted, "Center", 398).TextWrapped = false
	end
end

local function rubles(canvas: Instance, host: Host)
	local panel = Kit.panel(canvas, 316, 91, 1322, 824, "RUBLE POUCHES")
	for index, key in { "Rubles1", "Rubles2", "Rubles3", "Rubles4" } do
		local product = Shop.Products[key]
		local card = Kit.panel(panel, 20 + (index - 1) * 325, 70, 307, 430)
		Kit.text(card, 153, 24, string.upper(product.name), 25, Theme.Text, "Center", 290)
		Kit.text(card, 153, 150, `{Kit.money(product.gives.rubles :: number)} ₽`, 58, Theme.Orange, "Center", 300)
		Kit.button(card, `Buy{key}`, 24, 340, 259, 62, price(product, false, host.redraw), "green", function()
			buy(key)
		end)
	end
	Kit.text(panel, 20, 530, "Rubles buy gear at Anvil, parts at the workbench and looks here.", 24, Theme.Muted, "Left", 1200)
end

local function offer(parent: Instance, x: number, y: number, name: string, text: string, label: string, enabled: boolean, onClick: () -> ()): Frame
	local card = Kit.panel(parent, x, y, 634, 176)
	Kit.text(card, 20, 16, name, 28)
	Kit.text(card, 20, 56, text, 21, Theme.Muted, "Left", 380)
	local button = Kit.button(card, `Buy{name}`, 420, 100, 196, 56, label, if enabled then "green" else "plain", onClick)
	button.setEnabled(enabled)
	return card
end

local function upgrades(canvas: Instance, profile: Types.ProfileView, host: Host)
	local panel = Kit.panel(canvas, 316, 91, 1322, 824, "UPGRADES")
	local state = profile.shop
	local starter = Shop.Products.Starter
	offer(panel, 20, 62, starter.name, starter.text, if state.starter then "OWNED" else price(starter, false, host.redraw), not state.starter, function()
		buy("Starter")
	end)
	for index, key in { "Stash", "Pouch" } do
		local pass = Shop.Passes[key]
		local owned = state.passes[key] == true
		offer(panel, if index == 1 then 668 else 20, if index == 1 then 62 else 252, pass.name, pass.text, if owned then "OWNED" else price(pass, true, host.redraw), not owned, function()
			buy(`pass:{key}`)
		end)
	end
	for index, key in { "Insurance1", "Insurance5" } do
		local product = Shop.Products[key]
		offer(panel, if index == 1 then 668 else 20, if index == 1 then 252 else 442, product.name, product.text, price(product, false, host.redraw), true, function()
			buy(key)
		end)
	end
	local left = ShopLogic.insuredLeft(state, profile.time)
	local card = Kit.panel(panel, 668, 442, 634, 176)
	Kit.text(card, 20, 16, "Insure the next run", 28)
	Kit.text(card, 20, 56, `Policies: {state.policies} · insured runs left today: {left}\nIf you die, your best packed gun comes back.`, 21, Theme.Muted, "Left", 380)
	local arm = Kit.button(card, "ArmInsurance", 420, 100, 196, 56, if state.armed then "INSURED ✓" else "INSURE", if state.armed then "on" else "plain", function()
		Components.request("ArmInsurance", not state.armed)
	end)
	arm.setEnabled(state.armed or state.policies > 0 and left > 0)
	Kit.text(panel, 20, 650, "PRIVATE SERVERS", 26)
	Kit.text(panel, 20, 688, "Play with friends only: open the game's page on Roblox, Servers, then Private Servers.", 22, Theme.Muted, "Left", 1200)
end

local function looks(canvas: Instance, profile: Types.ProfileView, host: Host)
	local panel = Kit.panel(canvas, 316, 91, 1322, 824, "LOOKS")
	for index, entry in KINDS do
		Kit.button(panel, `Kind{entry[1]}`, 12 + (index - 1) * 325, 54, 317, 48, entry[2], if index == kind then "on" else "plain", function()
			kind = index
			scrolled = Vector2.zero
			host.redraw()
		end)
	end
	local shown = KINDS[kind][1]
	local state = profile.shop
	local list = {}
	for key, thing in Shop.Cosmetics do
		-- What only a season or the starter pack gives shows once it is owned.
		if thing.kind == shown and (not thing.only or state.owned[key]) then
			table.insert(list, key)
		end
	end
	table.sort(list, function(a, b)
		local left, right = RARITY_ORDER[Shop.Cosmetics[a].rarity], RARITY_ORDER[Shop.Cosmetics[b].rarity]
		return if left == right then a < b else left < right
	end)
	local grid = scroller(panel, "Looks", 12, 116, 1302, 650, math.ceil(#list / 4) * 220)
	grid.CanvasPosition = scrolled
	grid:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		scrolled = grid.CanvasPosition
	end)
	for index, key in list do
		local thing = Shop.Cosmetics[key]
		local card = Kit.panel(grid, (index - 1) % 4 * 324, (index - 1) // 4 * 220, 314, 210)
		card.Name = key
		Kit.rect(card, 0, 0, 314, 5, Colors.Rarity[if thing.rarity == "Common" then "Common" else thing.rarity])
		Kit.text(card, 16, 16, thing.name, 26)
		Kit.text(card, 16, 50, string.upper(thing.rarity), 18, Colors.Rarity[thing.rarity])
		Kit.text(card, 16, 78, thing.text, 19, Theme.Muted, "Left", 282)
		local owned = state.owned[key] == true
		if not owned then
			local cost = Shop.CosmeticPrice[thing.rarity]
			local get = Kit.button(card, `Get{key}`, 16, 150, 282, 46, `BUY · {Kit.money(cost)} ₽`, if profile.rubles >= cost then "green" else "plain", function()
				Components.request("BuyCosmetic", key)
			end)
			get.setEnabled(profile.rubles >= cost)
		elseif shown == "emote" then
			Kit.button(card, `Play{key}`, 16, 150, 282, 46, "PLAY", "plain", function()
				host.close() -- the camera steps back to watch
				Components.request("PlayEmote", key)
			end)
		elseif shown == "charm" then
			Kit.text(card, 157, 162, "OWNED · put it on at the arsenal table", 17, Theme.Green, "Center", 300)
		else
			local on = state.outfit == key or state.effect == key
			Kit.button(card, `Wear{key}`, 16, 150, 282, 46, if on then "EQUIPPED ✓" else "EQUIP", if on then "on" else "plain", function()
				Components.request("EquipCosmetic", shown, if on then "" else key)
			end)
		end
	end
end

-- An eye on a button, drawn from frames: the lids, the iris and a glint.
local function eye(face: GuiObject, w: number, h: number)
	local function oval(x: number, y: number, across: number, high: number, fill: Color3?, line: Color3?)
		local shape = Kit.rect(face, x - across / 2, y - high / 2, across, high, fill, line)
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0.5, 0)
		corner.Parent = shape
	end
	oval(w / 2, h / 2, 34, 20, nil, Theme.Text)
	oval(w / 2, h / 2, 14, 14, Theme.Text)
	oval(w / 2 + 2, h / 2 - 2, 5, 5, Theme.Panel)
end

-- One row for each weapon, its skins from common to legendary.
local function skins(canvas: Instance, profile: Types.ProfileView, host: Host)
	local panel = Kit.panel(canvas, 316, 91, 1322, 824, "WEAPON SKINS")
	Kit.text(panel, 18, 52, "Press the eye to look at a skin. Equip the ones you own here or at the arsenal table.", 20, Theme.Muted, "Left", 1280)
	local state = profile.shop
	local byWeapon: { [string]: { string } } = {}
	local weapons = {}
	for key, skin in Skins do
		-- What only a season or the starter pack gives shows once it is owned.
		if skin.weapon and (not skin.only or state.owned[key]) then
			if not byWeapon[skin.weapon] then
				byWeapon[skin.weapon] = {}
				table.insert(weapons, skin.weapon)
			end
			table.insert(byWeapon[skin.weapon], key)
		end
	end
	if #weapons == 0 then
		Kit.text(panel, 661, 360, "Weapon skins are coming soon.", 30, Theme.Muted, "Center", 900)
		return
	end
	table.sort(weapons, function(a, b)
		return Items[a].name < Items[b].name
	end)
	local ROW = 258
	local grid = scroller(panel, "Skins", 12, 88, 1302, 724, #weapons * ROW)
	grid.CanvasPosition = skinsScrolled
	grid:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		skinsScrolled = grid.CanvasPosition
	end)
	for row, weapon in weapons do
		local top = (row - 1) * ROW
		Kit.text(grid, 4, top + 2, string.upper(Items[weapon].name), 24)
		local list = byWeapon[weapon]
		table.sort(list, function(a, b)
			local left, right = RARITY_ORDER[Skins[a].rarity], RARITY_ORDER[Skins[b].rarity]
			return if left == right then a < b else left < right
		end)
		for column, key in list do
			local skin = Skins[key]
			local card = Kit.panel(grid, (column - 1) * 259, top + 36, 251, 212)
			card.Name = key
			Kit.rect(card, 0, 0, 251, 5, Colors.Rarity[skin.rarity])
			Kit.text(card, 12, 16, skin.name, 23)
			Kit.text(card, 12, 46, string.upper(skin.rarity), 17, Colors.Rarity[skin.rarity])
			Kit.text(card, 12, 72, skin.text, 17, Theme.Muted, "Left", 228)
			if state.owned[key] == true then
				local on = state.skins[weapon] == key
				local wear = Kit.button(card, `Wear{key}`, 12, 158, 165, 44, if on then "UNEQUIP" else "EQUIP", if on then "on" else "green", function()
					Components.request("EquipCosmetic", `skin:{weapon}`, if on then "" else key)
				end)
				wear.face.TextSize = 18
				if on then
					Kit.text(card, 239, 46, "ON ✓", 17, Theme.Green, "Right", 70)
				end
			else
				local cost = Shop.CosmeticPrice[skin.rarity]
				local get = Kit.button(card, `Get{key}`, 12, 158, 165, 44, `BUY · {Kit.money(cost)} ₽`, if profile.rubles >= cost then "green" else "plain", function()
					Components.request("BuyCosmetic", key)
				end)
				get.face.TextSize = 18
				get.setEnabled(profile.rubles >= cost)
			end
			local view = Kit.button(card, `View{key}`, 185, 158, 54, 44, "", "plain", function()
				SkinViewer.open(key)
			end)
			eye(view.face, 54, 44)
		end
	end
end

function Page.draw(canvas: Instance, host: Host): () -> ()
	local profile = State.profile
	if not profile then
		Kit.text(canvas, Kit.WIDTH / 2, 440, "Loading...", 34, Theme.Muted, "Center")
		return function() end
	end
	local side = Kit.panel(canvas, 35, 91, 266, 824)
	for index, name in CATEGORIES do
		Kit.button(side, `Shop{(string.gsub(name, " ", ""))}`, 8, 8 + (index - 1) * 60, 250, 52, name, if index == category then "on" else "plain", function()
			category = index
			host.redraw()
		end)
	end
	Kit.text(side, 133, 748, "YOUR RUBLES", 20, Theme.Muted, "Center", 250)
	Kit.text(side, 133, 776, `{Kit.money(profile.rubles)} ₽`, 34, Theme.Orange, "Center", 250)
	if category == 1 then
		crates(canvas, profile, host)
	elseif category == 2 then
		rubles(canvas, host)
	elseif category == 3 then
		upgrades(canvas, profile, host)
	elseif category == 4 then
		looks(canvas, profile, host)
	else
		skins(canvas, profile, host)
	end
	return function() end
end

return Page
