--!strict
-- What fits where, how a gun fights with what is on it, and moving parts between a gun and the stash. Pure functions.
-- The `mods` of a stack are never changed in place: copies of a stack may share them.
local Config = require("../Config/Attachments")
local Weapons = require("../Config/Weapons")
local Inventory = require("./Inventory")
local Types = require("../Types")

type Stack = Types.Stack
type Weapon = Weapons.Weapon
type Mods = { [string]: string }

local Attachments = {}

function Attachments.fits(gun: string, part: string): boolean
	local list = Config.Guns[gun]
	return list ~= nil and table.find(list, part) ~= nil
end

-- The slots of a gun, in the order of the menu.
function Attachments.slots(gun: string): { Config.Slot }
	local slots: { Config.Slot } = {}
	for _, slot in Config.Slots do
		for _, part in (Config.Guns[gun] or {}) :: { string } do
			if Config.Types[part].slot == slot then
				table.insert(slots, slot)
				break
			end
		end
	end
	return slots
end

function Attachments.count(mods: Mods?): number
	local count = 0
	for _ in (mods or {}) :: Mods do
		count += 1
	end
	return count
end

-- Only what still exists and fits; nil if nothing is left. For saves from older versions of the game.
function Attachments.clean(gun: string, mods: Mods?): Mods?
	local kept: Mods = {}
	for slot, part in (mods or {}) :: Mods do
		local config = Config.Types[part]
		if config and config.slot == slot and Attachments.fits(gun, part) then
			kept[slot] = part
		end
	end
	return if next(kept) then kept else nil
end

local function tidy(value: number, step: number): number
	return math.round(value / step) * step
end

-- How a gun fights with these parts on it.
function Attachments.compute(gun: string, mods: Mods?): Weapon
	local base = Weapons.Types[gun]
	if not mods or not next(mods) then
		return base
	end
	local weapon = table.clone(base) :: any
	for _, part in mods do
		for key, factor in Config.Types[part].effects :: any do
			weapon[key] = (weapon[key] or 1) * factor
		end
	end
	if base.magazine then
		weapon.magazine = math.floor(weapon.magazine + 0.5)
	end
	weapon.damage = tidy(weapon.damage, 0.1)
	weapon.noise = math.round(weapon.noise)
	return table.freeze(weapon)
end

local cache: { [Mods]: { gun: string, weapon: Weapon } } = setmetatable({}, { __mode = "k" }) :: any

-- The same for a stack, remembered as long as its parts stay the same. Nil for anything that is not a weapon.
function Attachments.weapon(stack: Stack): Weapon?
	local mods = stack.mods
	if not mods or not Weapons.Types[stack.id] then
		return Weapons.Types[stack.id]
	end
	local known = cache[mods]
	if known and known.gun == stack.id then
		return known.weapon
	end
	local weapon = Attachments.compute(stack.id, mods)
	cache[mods] = { gun = stack.id, weapon = weapon }
	return weapon
end

-- The parts of a gun after `part` went on; the second value is what had to come off for it.
function Attachments.with(gun: string, mods: Mods?, part: string): (Mods?, string?)
	if not Attachments.fits(gun, part) then
		return nil, nil
	end
	local slot = Config.Types[part].slot
	local new: Mods = table.clone((mods or {}) :: Mods)
	local old = new[slot]
	new[slot] = part
	return new, old
end

-- Fits the attachment `partUid` on the gun `gunUid`, both from the same list. What was there goes back into the list.
-- Changes nothing unless it returns true.
function Attachments.fit(stacks: { Stack }, gunUid: number, partUid: number, nextUid: () -> number): (boolean, string?)
	local gun = Inventory.find(stacks, gunUid)
	local part = Inventory.find(stacks, partUid)
	if not gun or not part then
		return false, "NotOwned"
	end
	local mods, old = Attachments.with(gun.id, gun.mods, part.id)
	if not mods then
		return false, "DoesNotFit"
	elseif old == part.id then
		return false, "NotNeeded"
	end
	-- A part and a gun that both came in with the loadout stay loadout weight together.
	local packed = gun.packed
	local slot = Config.Types[part.id].slot
	local was = packed ~= nil and old ~= nil and packed[slot] == old
	if packed then
		local now = table.clone(packed)
		now[slot] = if part.packed then part.id else now[slot]
		gun.packed = now
	end
	Inventory.take(stacks, partUid, 1)
	gun.mods = mods
	if old then
		Inventory.add(stacks, nextUid, old, 1, nil, gun.bound, nil, if was then {} else nil)
	end
	return true, nil
end

-- Takes the attachment out of one slot, or out of all of them.
function Attachments.remove(stacks: { Stack }, gunUid: number, slot: string?, nextUid: () -> number): (boolean, string?)
	local gun = Inventory.find(stacks, gunUid)
	if not gun then
		return false, "NotOwned"
	end
	local left: Mods = {}
	local off: { string } = {}
	local came: { boolean } = {} -- whether each of `off` was part of the loadout
	for _, name in Config.Slots do
		local part = if gun.mods then gun.mods[name] else nil
		if part and (not slot or slot == name) then
			table.insert(off, part)
			table.insert(came, gun.packed ~= nil and gun.packed[name] == part)
		elseif part then
			left[name] = part
		end
	end
	if #off == 0 then
		return false, "NotNeeded"
	end
	gun.mods = if next(left) then left else nil
	for index, part in off do
		Inventory.add(stacks, nextUid, part, 1, nil, nil, nil, if came[index] then {} else nil)
	end
	return true, nil
end

-- Crafting ----------------------------------------------------------------------------------------------------

function Attachments.queueOpen(hideoutLevel: number): number
	local open = Config.QueueOpen
	return open[math.clamp(hideoutLevel, 1, #open)]
end

function Attachments.owned(stacks: { Stack }, id: string): number
	local n = 0
	for _, stack in stacks do
		n += if stack.id == id and not stack.bound then stack.n else 0
	end
	return n
end

-- Takes the materials for one attachment out of the list. Changes nothing if something is missing.
function Attachments.pay(stacks: { Stack }, part: string): boolean
	local needs = Config.Types[part].needs
	for _, need in needs do
		if Attachments.owned(stacks, need.id) < need.n then
			return false
		end
	end
	for _, need in needs do
		local left = if need.kept then 0 else need.n
		for _, stack in table.clone(stacks) do
			local n = math.min(left, stack.n)
			if n > 0 and stack.id == need.id and not stack.bound then
				Inventory.take(stacks, stack.uid, n)
				left -= n
			end
		end
	end
	return true
end

return Attachments
