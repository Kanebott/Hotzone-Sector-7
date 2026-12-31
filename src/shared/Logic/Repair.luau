--!strict
-- Which guns a repair kit would help. No engine calls.
local Items = require("../Config/Items")
local Types = require("../Types")

local Repair = {}

Repair.FULL = 100

-- A gun that has lost some condition. Rookie gear is left alone.
function Repair.needed(stack: Types.Stack): boolean
	return Items[stack.id].category == "weapon" and not stack.bound and (stack.dur or Repair.FULL) < Repair.FULL
end

-- The gun to work on when none is picked: a packed one before one on the shelf, then the most worn.
function Repair.mostWorn(stacks: { Types.Stack }, loadout: { number }): Types.Stack?
	local best: Types.Stack?, bestPacked = nil, false
	for _, stack in stacks do
		if Repair.needed(stack) then
			local packed = table.find(loadout, stack.uid) ~= nil
			if not best or packed and not bestPacked or packed == bestPacked and (stack.dur :: number) < (best.dur :: number) then
				best, bestPacked = stack, packed
			end
		end
	end
	return best
end

-- A kit among the stacks, if there is one.
function Repair.kit(stacks: { Types.Stack }): Types.Stack?
	for _, stack in stacks do
		local use = Items[stack.id].use
		if use and use.repair then
			return stack
		end
	end
	return nil
end

return Repair
