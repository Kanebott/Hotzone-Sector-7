--!strict
-- What a right click on an item offers. USE is only there when using it would do something; DROP is always there.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local AttachmentConfig = require(ReplicatedStorage.Shared.Config.Attachments)
local Attachments = require(ReplicatedStorage.Shared.Logic.Attachments)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Repair = require(ReplicatedStorage.Shared.Logic.Repair)
local Types = require(ReplicatedStorage.Shared.Types)
local Sfx = require("../Controllers/Sfx")
local State = require("../Controllers/State")
local Components = require("./Components")
local ContextMenu = require("./ContextMenu")
local Theme = require("./TacticalTheme")

local GEAR = { weapon = true, headgear = true, mask = true, armor = true, backpack = true }

local ItemActions = {}

local function option(name: string, text: string, color: Color3?, pick: () -> ()): ContextMenu.Option
	return { name = name, text = text, color = color, pick = pick }
end

local function takesPart(gun: Types.Stack, part: string): boolean
	if gun.bound or not Attachments.fits(gun.id, part) then
		return false
	end
	local slot = AttachmentConfig.Types[part].slot
	return not gun.mods or gun.mods[slot] ~= part
end

-- The gun in hand, if this attachment would go on it.
local function heldFor(part: string): Types.Stack?
	local run = State.run
	local held = if run and run.weapon then (Stacks.find(run.items, run.weapon)) else nil
	return if held and takesPart(held, part) then held else nil
end

local function usableInRun(stack: Types.Stack): boolean
	local item = Items[stack.id]
	return item.use ~= nil or item.category == "weapon" or item.category == "attachment" and heldFor(stack.id) ~= nil
end

local function useInRun(stack: Types.Stack): boolean
	local item = Items[stack.id]
	local request = if item.use then "UseConsumable" elseif item.category == "weapon" then "EquipWeapon" else "QuickFit"
	return Components.request(request, stack.uid)
end

-- What repairing from this item would use, out of a run: a kit on a worn gun, picked from either side.
function ItemActions.repairOf(stack: Types.Stack): (() -> boolean)?
	local profile = State.profile
	if not profile then
		return nil
	end
	local use = Items[stack.id].use
	local kit: Types.Stack?, gun: Types.Stack? = nil, nil
	if use and use.repair then
		kit, gun = stack, Repair.mostWorn(profile.stash, profile.loadout)
	elseif Repair.needed(stack) then
		kit, gun = Repair.kit(profile.stash), stack
	end
	if not kit or not gun then
		return nil
	end
	local kitUid, gunUid = (kit :: Types.Stack).uid, (gun :: Types.Stack).uid
	return function()
		local done = Components.request("RepairGun", kitUid, gunUid)
		if done then
			Sfx.play("Rack")
		end
		return done
	end
end

-- An item the player carries during a run. `done` closes the window after it was used.
function ItemActions.carried(stack: Types.Stack, done: () -> (), split: () -> ())
	local run = State.run
	if not run then
		return
	end
	local options = {}
	if usableInRun(stack) and run.weapon ~= stack.uid then
		table.insert(options, option("Use", "USE", Theme.Green, function()
			if useInRun(stack) then
				done()
			end
		end))
	end
	if stack.n > 1 then
		table.insert(options, option("Split", "SPLIT STACK", nil, split))
	end
	table.insert(options, option("Drop", "DROP", Theme.Red, function()
		Components.request("DropItem", stack.uid)
	end))
	ContextMenu.open(options)
end

-- An item in an open container: USE takes it and uses it, DROP throws it on the ground.
function ItemActions.loot(container: number, stack: Types.Stack)
	local options = {}
	if State.run and usableInRun(stack) then
		table.insert(options, option("Use", "USE", Theme.Green, function()
			local before: { [number]: boolean } = {}
			local now = State.run
			local nowItems: { Types.Stack } = if now then now.items else {}
			for _, carried in nowItems do
				before[carried.uid] = true
			end
			if not Components.request("TakeLoot", container, stack.uid) then
				return
			end
			-- It has a new number in the bag: the new stack, or the one it was added to.
			local found: Types.Stack?
			local after = State.run
			local afterItems: { Types.Stack } = if after then after.items else {}
			for _, carried in afterItems do
				if carried.id == stack.id and (not found or not before[carried.uid]) then
					found = carried
				end
			end
			if found then
				useInRun(found)
			end
		end))
	end
	table.insert(options, option("Drop", "DROP", Theme.Red, function()
		Components.request("DropLoot", container, stack.uid)
	end))
	ContextMenu.open(options)
end

-- An item in the depot, in the stash or packed in the backpack.
function ItemActions.stored(stack: Types.Stack, done: () -> (), split: () -> ())
	local profile = State.profile
	if not profile then
		return
	end
	local item = Items[stack.id]
	local packed = table.find(profile.loadout, stack.uid) ~= nil
	local use: (() -> boolean)?
	if item.category == "attachment" then
		for _, uid in profile.loadout do
			local gun = Stacks.find(profile.stash, uid)
			if gun and takesPart(gun, stack.id) then
				use = function()
					return Components.request("FitPart", gun.uid, stack.uid)
				end
				break
			end
		end
	elseif item.use and item.use.cureSickness and profile.radSickness then
		use = function()
			return Components.request("TreatSickness")
		end
	elseif GEAR[item.category] and not packed then
		use = function()
			return Components.request("SetLoadout", stack.uid, true)
		end
	end

	local options = {}
	local repair = ItemActions.repairOf(stack)
	if repair then
		local mend = repair
		table.insert(options, option("Repair", if item.use then "REPAIR WORN GUN" else "REPAIR", Theme.Green, function()
			if mend() then
				done()
			end
		end))
	end
	if use then
		local run = use
		table.insert(options, option("Use", "USE", Theme.Green, function()
			if run() then
				done()
			end
		end))
	end
	if stack.n > 1 then
		table.insert(options, option("Split", "SPLIT STACK", nil, split))
	end
	table.insert(options, option("Drop", "DROP", Theme.Red, function()
		if packed then
			-- Out of the backpack and back onto the shelf. Nothing is lost.
			if Components.request("SetLoadout", stack.uid, false) then
				done()
			end
			return
		end
		-- Out of the stash is for good, so it asks once more.
		ContextMenu.open({
			option("Discard", `THROW AWAY ({Stacks.worth(stack) * stack.n} ₽)`, Theme.Red, function()
				if Components.request("DiscardStash", stack.uid) then
					done()
				end
			end),
			option("Keep", "KEEP IT", nil, function() end),
		})
	end))
	ContextMenu.open(options)
end

return ItemActions
