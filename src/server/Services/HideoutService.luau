--!strict
-- What a player can do between runs: sell, buy, pack, customise and craft at the workbench, cure radiation sickness.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Items = require(Shared.Config.Items)
local Attachments = require(Shared.Logic.Attachments)
local AttachmentConfig = require(Shared.Config.Attachments)
local Inventory = require(Shared.Logic.Inventory)
local Quests = require(Shared.Logic.Quests)
local Limits = require(Shared.Config.Game).PackLimits
local Types = require(Shared.Types)
local DataService = require(script.Parent.DataService)
local EconomyService = require(script.Parent.EconomyService)
local NetService = require(script.Parent.NetService)

local MAX_BUY = 60
local MAX_PACKED = 40

local HideoutService = {}

function HideoutService.start(isInRun: (Player) -> boolean)
	local function on(name: string, handler: (player: Player, data: any, ...any) -> (boolean, string?))
		NetService.on(name, function(player, ...)
			local data = DataService.get(player)
			if not data then
				return false, "NotReady"
			end
			if isInRun(player) then
				return false, "InRun"
			end
			if DataService.isTravelling(player) then
				return false, "Busy"
			end
			local ok, code = handler(player, data, ...)
			if ok then
				DataService.sync(player)
			end
			return ok, code
		end)
	end

	-- Magpie buys only what the player carries. Either everything on the tray is sold or nothing.
	on("SellItems", function(player, data, tray: { { uid: number, n: number } })
		if #tray == 0 then
			return false, "NotAllowed"
		end
		local stash = Inventory.copy(DataService.stash(data))
		local sold: { Types.Stack } = {}
		for _, entry in tray do
			if not table.find(data.loadout, entry.uid) then
				return false, "NotPacked"
			end
			local stack = Inventory.take(stash, entry.uid, entry.n)
			if not stack then
				return false, "NotOwned"
			end
			table.insert(sold, stack)
		end
		DataService.setStash(data, stash)
		for _, stack in sold do
			EconomyService.change(player, Inventory.worth(stack) * stack.n, "Shop", stack.id)
		end
		return true
	end)

	-- Anvil sells equipment, the workbench sells weapon parts. Everything goes into the stash.
	on("BuyItems", function(player, data, order: { { id: string, n: number } })
		if #order == 0 then
			return false, "NotAllowed"
		end
		local stash = Inventory.copy(DataService.stash(data))
		local nextUid = DataService.uids(data)
		local total = 0
		for _, entry in order do
			local price = Items[entry.id].price
			if not price or entry.n > MAX_BUY then
				return false, "NotAllowed"
			end
			total += price * entry.n
			Inventory.add(stash, nextUid, entry.id, entry.n)
		end
		if data.currencies.rubles < total then
			return false, "NoMoney"
		elseif #stash > DataService.stashSlots(data) then
			return false, "StashFull"
		end
		for _, entry in order do
			EconomyService.change(player, -(Items[entry.id].price :: number) * entry.n, "Shop", entry.id)
		end
		DataService.setStash(data, stash)
		return true
	end)

	-- The reward of a finished quest: rubles to the account, items into the stash, all or nothing.
	on("ClaimQuest", function(player, data, id: string)
		local quest = Quests.find(id)
		local stash = Inventory.copy(DataService.stash(data))
		if quest and quest.items then
			local nextUid = DataService.uids(data)
			for _, item in quest.items do
				Inventory.add(stash, nextUid, item.id, item.n)
			end
			if #stash > DataService.stashSlots(data) then
				return false, "StashFull"
			end
		end
		local paid, code = Quests.claim(data.quests, os.time(), id)
		if not paid then
			return false, code
		end
		DataService.setStash(data, stash)
		if paid.rubles then
			EconomyService.change(player, paid.rubles, "Gameplay", paid.id)
		end
		return true
	end)

	-- Packs something for the next run. It stays in the stash until the departure, so nothing can get lost.
	on("SetLoadout", function(_, data, uid: number, packed: boolean)
		local at = table.find(data.loadout, uid)
		if not packed then
			if at then
				table.remove(data.loadout, at)
			end
			return true
		end
		local stash = DataService.stash(data)
		local stack = Inventory.find(stash, uid)
		if not stack then
			return false, "NotOwned"
		elseif at then
			return true
		elseif #data.loadout >= MAX_PACKED then
			return false, "TooMany"
		end
		local category = Items[stack.id].category
		local limit = Limits[category]
		if limit then
			local count = 0
			for _, other in data.loadout do
				local found = Inventory.find(stash, other)
				count += if found and Items[found.id].category == category then 1 else 0
			end
			if count >= limit then
				return false, "TooMany"
			end
		end
		table.insert(data.loadout, uid)
		return true
	end)

	-- Makes two stacks of one. A packed stack stays packed, both halves of it.
	on("SplitStash", function(_, data, uid: number, n: number)
		local stash = Inventory.copy(DataService.stash(data))
		if not Inventory.find(stash, uid) then
			return false, "NotOwned"
		end
		local packed = table.find(data.loadout, uid) ~= nil
		local part = Inventory.split(stash, DataService.uids(data), uid, n)
		if not part then
			return false, "NotAllowed"
		end
		if #stash > DataService.stashSlots(data) then
			return false, "StashFull"
		elseif packed and #data.loadout >= MAX_PACKED then
			return false, "TooMany"
		end
		DataService.setStash(data, stash)
		if packed then
			table.insert(data.loadout, part.uid)
		end
		return true
	end)

	-- Throws a whole stack out of the stash. The client asks twice before sending this.
	on("DiscardStash", function(_, data, uid: number)
		local stash = DataService.stash(data)
		local stack = Inventory.find(stash, uid)
		if not stack then
			return false, "NotOwned"
		end
		Inventory.take(stash, uid, stack.n)
		local at = table.find(data.loadout, uid)
		if at then
			table.remove(data.loadout, at)
		end
		DataService.setStash(data, stash)
		return true
	end)

	-- The workbench only works on guns the player has packed.
	local function bench(data: any, gun: number, change: (stash: { Types.Stack }) -> (boolean, string?)): (boolean, string?)
		if not table.find(data.loadout, gun) then
			return false, "NotPacked"
		end
		local stash = Inventory.copy(DataService.stash(data))
		local before = #stash
		local ok, code = change(stash)
		if not ok then
			return false, code
		end
		if #stash > before and #stash > DataService.stashSlots(data) then
			return false, "StashFull"
		end
		DataService.setStash(data, stash)
		return true
	end

	on("FitPart", function(_, data, gun: number, part: number)
		return bench(data, gun, function(stash)
			return Attachments.fit(stash, gun, part, DataService.uids(data))
		end)
	end)

	on("RemovePart", function(_, data, gun: number, slot: string)
		return bench(data, gun, function(stash)
			return Attachments.remove(stash, gun, if slot == "All" then nil else slot, DataService.uids(data))
		end)
	end)

	on("CraftPart", function(_, data, id: string)
		local part = AttachmentConfig.Types[id]
		if part.blueprint and not data.progression.blueprints[id] then
			return false, "NoBlueprint"
		end
		if #data.crafting >= Attachments.queueOpen(data.progression.hideoutLevel) then
			return false, "QueueFull"
		end
		local stash = Inventory.copy(DataService.stash(data))
		if not Attachments.pay(stash, id) then
			return false, "NoMaterials"
		end
		DataService.setStash(data, stash)
		local last = data.crafting[#data.crafting]
		local start = if last then math.max(os.time(), last.doneAt) else os.time()
		table.insert(data.crafting, { id = id, doneAt = start + part.seconds })
		return true
	end)

	on("ClaimParts", function(_, data)
		local stash = Inventory.copy(DataService.stash(data))
		local slots = DataService.stashSlots(data)
		local claimed, full = 0, false
		while data.crafting[1] and data.crafting[1].doneAt <= os.time() do
			local try = Inventory.copy(stash)
			Inventory.add(try, DataService.uids(data), data.crafting[1].id, 1)
			if #try > #stash and #try > slots then
				full = true
				break
			end
			stash = try
			claimed += 1
			table.remove(data.crafting, 1)
		end
		if claimed == 0 then
			return false, if full then "StashFull" else "NotReady"
		end
		DataService.setStash(data, stash)
		return true
	end)

	on("TreatSickness", function(_, data)
		if not data.radSickness then
			return false, "NotNeeded"
		end
		local stash = DataService.stash(data)
		for _, stack in stash do
			local use = Items[stack.id].use
			if use and use.cureSickness then
				Inventory.take(stash, stack.uid, 1)
				DataService.setStash(data, stash)
				data.radSickness = false
				return true
			end
		end
		return false, "NotOwned"
	end)
end

return HideoutService
