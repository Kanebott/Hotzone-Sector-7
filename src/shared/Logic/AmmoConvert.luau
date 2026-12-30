--!strict
-- Saves from before every gun had its own ammunition hold `Ammo` stacks (worth 1 a round). Each becomes rounds for a gun
-- the player owns, worth the same: what does not make a whole round is handed back in rubles. No stack is added, so a full
-- stash stays as full as it was. Changes the stacks in place.
local Items = require("../Config/Items")
local Weapons = require("../Config/Weapons").Types
local Types = require("../Types")

type Stack = Types.Stack

local OLD_ID = "Ammo"
local OLD_VALUE = 1
local FALLBACK = "AmmoServicePistol" -- for who owns no gun: the cheapest round, one for one

local AmmoConvert = {}

-- The kinds of ammunition for the guns in `stacks`: packed guns first (`packed` = uids), then the dearest.
function AmmoConvert.kinds(stacks: { Stack }, packed: { number }): ({ string }, { string })
	local guns: { Stack } = {}
	for _, stack in stacks do
		local weapon = Weapons[stack.id]
		if weapon and weapon.ammo and not stack.bound then
			table.insert(guns, stack)
		end
	end
	table.sort(guns, function(a, b)
		local left, right = table.find(packed, a.uid) or math.huge, table.find(packed, b.uid) or math.huge
		if left ~= right then
			return left < right
		end
		local first, second = Items[a.id].value, Items[b.id].value
		return if first == second then a.uid < b.uid else first > second
	end)
	local all, carried = {}, {}
	for _, gun in guns do
		local ammo = Weapons[gun.id].ammo :: string
		if not table.find(all, ammo) then
			table.insert(all, ammo)
		end
		if table.find(packed, gun.uid) and not table.find(carried, ammo) then
			table.insert(carried, ammo)
		end
	end
	return all, carried
end

-- Returns the rubles owed for what did not make a whole round.
function AmmoConvert.apply(stacks: { Stack }, packed: { number }): number
	local all, carried = AmmoConvert.kinds(stacks, packed)
	local turns: { [string]: number } = { packed = 0, stored = 0 }
	local rubles = 0
	for _, stack in stacks do
		if stack.id ~= OLD_ID then
			continue
		end
		local inBag = table.find(packed, stack.uid) ~= nil
		local kinds = if inBag and #carried > 0 then carried else all
		local side = if inBag then "packed" else "stored"
		local id = kinds[turns[side] % math.max(#kinds, 1) + 1] or FALLBACK
		turns[side] += 1
		local worth = stack.n * OLD_VALUE
		local n = math.floor(worth / Items[id].value)
		if not stack.bound then -- free rookie rounds are worth nothing to anybody
			rubles += worth - n * Items[id].value
		end
		stack.id, stack.n = id, n
	end
	for index = #stacks, 1, -1 do
		if stacks[index].n <= 0 then
			table.remove(stacks, index)
		end
	end
	return rubles
end

return AmmoConvert
