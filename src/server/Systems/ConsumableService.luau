--!strict
-- Using items during a run, and choosing what goes into the secure pouch.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Items = require(Shared.Config.Items)
local Shop = require(game:GetService("ReplicatedStorage").Shared.Config.Shop)
local Progression = require(Shared.Config.Progression)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local DataService = require(script.Parent.Parent.Services.DataService)
local Runs = require(script.Parent.Runs)

local FULL_HEALTH = 100
local FULL_DURABILITY = 100

local ConsumableService = {}

-- The weapon in hand, if a repair would help.
local function damaged(run: Runs.Run): Types.Stack?
	local held = Runs.held(run)
	return if held and (held.dur or FULL_DURABILITY) < FULL_DURABILITY then held else nil
end

function ConsumableService.start()
	NetService.on("UseConsumable", function(player, uid: number)
		local found = Runs.get(player)
		local data = DataService.get(player)
		if not found or not data then
			return false, "NotReady"
		end
		local run: Runs.Run = found
		local stack = Inventory.find(run.items, uid)
		if not stack then
			return false, "NotOwned"
		end
		local id = stack.id
		local item = Items[id]
		local use = item.use
		if not use then
			return false, "NotAllowed"
		end
		if run.channel then
			return false, "Busy"
		end
		if os.clock() < (run.cooldowns[id] or 0) then
			return false, "Cooldown"
		end
		local humanoid = run.humanoid
		local mask = Inventory.ofCategory(run.items, "mask")
		if use.refillFilter and not mask then
			return false, "NoMask"
		end
		local needed = use.refillFilter
			or (use.rad and run.rad > 0)
			or (use.heal and humanoid.Health < humanoid.MaxHealth)
			or (use.cureSickness and data.radSickness)
			or (use.repair and damaged(run) ~= nil)
		if not needed then
			return false, "NotNeeded"
		end

		Runs.startChannel(run, "use", item.name, use.seconds, function()
			return Inventory.find(run.items, uid) ~= nil
		end, function()
			Inventory.take(run.items, uid, 1)
			run.cooldowns[id] = os.clock() + (use.cooldown or 0)
			run.rad = math.clamp(run.rad + (use.rad or 0), 0, 100)
			if use.cureSickness then
				data.radSickness = false
				humanoid.MaxHealth = FULL_HEALTH
			end
			if use.heal then
				humanoid.Health = math.min(humanoid.MaxHealth, humanoid.Health + use.heal)
			end
			local broken = damaged(run)
			if use.repair and broken then
				broken.dur = math.min(FULL_DURABILITY, (broken.dur or 0) + use.repair)
			end
			local worn = Inventory.ofCategory(run.items, "mask")
			if use.refillFilter and worn then
				worn.dur = Items[worn.id].durability
			end
			Runs.sync(run)
		end)
		return true
	end)

	NetService.on("SetPouch", function(player, uid: number)
		local run = Runs.get(player)
		local data = DataService.get(player)
		if not run or not data then
			return false, "NotReady"
		end
		local places = DataService.pouchSlots(data)
		if places == 0 then
			return false, "Locked"
		end
		if uid == 0 then
			table.clear(run.pouch)
		elseif table.find(run.pouch, uid) then
			Runs.unpouch(run, uid)
		else
			local stack = Inventory.find(run.items, uid)
			if not stack then
				return false, "NotOwned"
			end
			local item = Items[stack.id]
			if not (Progression.PouchCategories :: any)[item.category] then
				return false, "NotAllowed"
			end
			-- Full: the thing that was in longest comes out.
			if #run.pouch >= places then
				table.remove(run.pouch, 1)
			end
			-- Only the free slot takes something heavy.
			local heavy = if item.weight > Shop.PouchMaxKg then 1 else 0
			for _, other in run.pouch do
				local found = Inventory.find(run.items, other)
				heavy += if found and Items[found.id].weight > Shop.PouchMaxKg then 1 else 0
			end
			if heavy > (if data.progression.level >= Progression.SecurePouchLevel then 1 else 0) then
				return false, "TooBig"
			end
			table.insert(run.pouch, uid)
		end
		Runs.sync(run)
		return true
	end)
end

return ConsumableService
