--!strict
-- The swap itself, as a pure function on two stashes.
local Items = require("../Config/Items")
local Inventory = require("./Inventory")
local Types = require("../Types")

type Stack = Types.Stack

export type Side = {
	stash: { Stack },
	packed: { number }, -- uids in the backpack
	offer: { number },
	slots: number,
	nextUid: () -> number,
}

local Trade = {}

-- What a stack looks like. An offer that no longer looks the same is taken off the table.
function Trade.signature(stack: Stack): string
	local mods = {}
	for slot, part in (stack.mods or {}) :: { [string]: string } do
		table.insert(mods, `{slot}={part}`)
	end
	table.sort(mods)
	return `{stack.id}:{stack.n}:{stack.dur or ""}:{table.concat(mods, ",")}`
end

-- Both stashes after the swap, or nil and why not. Nothing that goes in is changed.
function Trade.swap(a: Side, b: Side): ({ Stack }?, { Stack }?, string?)
	local function split(side: Side): ({ Stack }, { Stack }, { Stack }, string?)
		local rest = Inventory.copy(side.stash)
		local given = {}
		for _, uid in side.offer do
			local stack = Inventory.find(rest, uid)
			if not stack or stack.bound or not Items[stack.id] then
				return {}, {}, {}, "NotOwned"
			end
			table.insert(given, Inventory.take(rest, uid, stack.n) :: Stack)
		end
		local packed, loose = {}, {}
		for _, stack in rest do
			table.insert(if table.find(side.packed, stack.uid) then packed else loose, stack)
		end
		return packed, loose, given, nil
	end
	local aPacked, aLoose, aGiven, aWhy = split(a)
	local bPacked, bLoose, bGiven, bWhy = split(b)
	if aWhy or bWhy then
		return nil, nil, aWhy or bWhy
	end
	-- What arrives goes into the stash, never straight into the backpack.
	local function receive(side: Side, packed: { Stack }, loose: { Stack }, got: { Stack }): { Stack }?
		local before = Inventory.stored(side.stash, side.packed)
		for _, stack in got do
			Inventory.add(loose, side.nextUid, stack.id, stack.n, stack.dur, nil, stack.mods and table.clone(stack.mods))
		end
		if #loose > before and #loose > side.slots then
			return nil
		end
		table.move(loose, 1, #loose, #packed + 1, packed)
		return packed
	end
	local aAfter = receive(a, aPacked, aLoose, bGiven)
	local bAfter = receive(b, bPacked, bLoose, aGiven)
	if not aAfter or not bAfter then
		return nil, nil, "StashFull"
	end
	return aAfter, bAfter, nil
end

return Trade
