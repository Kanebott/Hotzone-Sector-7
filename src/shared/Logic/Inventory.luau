--!strict
-- Pure functions on lists of item stacks. Used for the stash, the run inventory and containers.
local Items = require("../Config/Items")
local Game = require("../Config/Game")
local Types = require("../Types")

type Stack = Types.Stack
type NextUid = () -> number

local Inventory = {}

-- What was deployed with (`packed`) weighs less, with the attachments it had on then. Whatever is picked up or
-- fitted during the raid weighs in full.
function Inventory.weight(stacks: { Stack }): number
	local total = 0
	for _, stack in stacks do
		local packed = stack.packed
		total += Items[stack.id].weight * stack.n * (if packed then Game.LoadoutWeight else 1)
		for slot, part in (stack.mods or {}) :: { [string]: string } do
			total += Items[part].weight * (if packed and packed[slot] == part then Game.LoadoutWeight else 1)
		end
	end
	return total
end

-- The weight of gear that is still packed for a raid, all of which will count as loadout.
function Inventory.loadoutWeight(stacks: { Stack }): number
	return Inventory.weight(stacks) * Game.LoadoutWeight
end

-- What the trader pays for one of a stack, with the attachments on it.
function Inventory.worth(stack: Stack): number
	local worth = Items[stack.id].value
	for _, part in (stack.mods or {}) :: { [string]: string } do
		worth += Items[part].value
	end
	return worth
end

function Inventory.value(stacks: { Stack }): number
	local total = 0
	for _, stack in stacks do
		if not stack.bound then
			total += Inventory.worth(stack) * stack.n
		end
	end
	return total
end

-- The stacks on the stash shelves: everything that is not packed in the backpack.
function Inventory.stored(stacks: { Stack }, loadout: { number }): number
	local count = 0
	for _, stack in stacks do
		if not table.find(loadout, stack.uid) then
			count += 1
		end
	end
	return count
end

function Inventory.find(stacks: { Stack }, uid: number): (Stack?, number?)
	for index, stack in stacks do
		if stack.uid == uid then
			return stack, index
		end
	end
	return nil, nil
end

function Inventory.ofCategory(stacks: { Stack }, category: string): Stack?
	for _, stack in stacks do
		if Items[stack.id].category == category then
			return stack
		end
	end
	return nil
end

-- Adds n of an item, filling matching stacks first. Items with durability never merge.
function Inventory.add(
	stacks: { Stack },
	nextUid: NextUid,
	id: string,
	n: number,
	dur: number?,
	bound: boolean?,
	mods: { [string]: string }?,
	packed: { [string]: string }?
)
	local item = Items[id]
	if item.stack > 1 then
		for _, stack in stacks do
			if n <= 0 then
				return
			end
			if stack.id == id and stack.bound == bound and (stack.packed == nil) == (packed == nil) and stack.n < item.stack then
				local moved = math.min(n, item.stack - stack.n)
				stack.n += moved
				n -= moved
			end
		end
	end
	while n > 0 do
		local moved = math.min(n, item.stack)
		table.insert(stacks, { uid = nextUid(), id = id, n = moved, dur = dur or item.durability, bound = bound, mods = mods, packed = packed })
		n -= moved
	end
end

-- Removes up to n from a stack and returns what was removed, or nil if there is not enough.
function Inventory.take(stacks: { Stack }, uid: number, n: number): Stack?
	local stack, index = Inventory.find(stacks, uid)
	if not stack or n < 1 or stack.n < n then
		return nil
	end
	stack.n -= n
	if stack.n == 0 then
		table.remove(stacks, index :: number)
	end
	return { uid = uid, id = stack.id, n = n, dur = stack.dur, bound = stack.bound, mods = stack.mods }
end

-- Splits n off a stack into a stack of its own, right behind it. Returns it, or nil if n is not a part of the stack.
function Inventory.split(stacks: { Stack }, nextUid: NextUid, uid: number, n: number): Stack?
	local stack, index = Inventory.find(stacks, uid)
	if not stack or n < 1 or n >= stack.n then
		return nil
	end
	local part = table.clone(stack)
	part.uid, part.n = nextUid(), n
	stack.n -= n
	table.insert(stacks, (index :: number) + 1, part)
	return part
end

function Inventory.capacity(stacks: { Stack }, baseKg: number): number
	local pack = Inventory.ofCategory(stacks, "backpack")
	return baseKg + (if pack then Items[pack.id].carryKg or 0 else 0)
end

-- How many of a stack fit below the hard cap.
function Inventory.fits(stacks: { Stack }, baseKg: number, stack: Stack): number
	local room = Inventory.capacity(stacks, baseKg) * Game.HardCapFactor - Inventory.weight(stacks)
	return math.clamp(math.floor(room / (Inventory.weight({ stack }) / stack.n) + 1e-6), 0, stack.n)
end

function Inventory.copy(stacks: { Stack }): { Stack }
	local result = {}
	for index, stack in stacks do
		result[index] = table.clone(stack)
	end
	return result
end

return Inventory
