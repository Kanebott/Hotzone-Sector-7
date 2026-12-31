--!strict
-- Old saves hold ammunition that no longer exists: `Ammo` stacks (worth 1 a round) and, later, a kind for every gun.
-- Each becomes light, medium or heavy rounds worth the same (`Ammo` picks them by the guns the player owns): what does not make a whole round is handed back in rubles. No stack is added, so a full
-- stash stays as full as it was. Changes the stacks in place.
local Items = require("../Config/Items")
local Weapons = require("../Config/Weapons").Types
local Types = require("../Types")

type Stack = Types.Stack

local OLD_ID = "Ammo"
local OLD_VALUE = 1
local FALLBACK = "AmmoLight" -- for who owns no gun: the cheapest round, one for one
-- The kinds there were for every gun: what a round was worth, and what it is now.
local PER_GUN: { [string]: { any } } = {
	AmmoServicePistol = { 1, "AmmoLight" },
	AmmoRevolver = { 2, "AmmoLight" },
	AmmoMachinePistol = { 1, "AmmoLight" },
	AmmoSubmachine = { 1, "AmmoLight" },
	AmmoWhisper = { 2, "AmmoLight" },
	AmmoBoltRifle = { 3, "AmmoMedium" },
	AmmoCarbine = { 2, "AmmoMedium" },
	AmmoAssaultRifle = { 2, "AmmoMedium" },
	AmmoLightMachineGun = { 2, "AmmoMedium" },
	AmmoMarksmanRifle = { 3, "AmmoMedium" },
	AmmoShotgun = { 2, "AmmoHeavy" },
	AmmoDoubleBarrel = { 2, "AmmoHeavy" },
	AmmoDrumShotgun = { 2, "AmmoHeavy" },
	AmmoHeavySniper = { 3, "AmmoHeavy" },
}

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

-- A kind for every gun to light, medium and heavy. Returns the rubles owed, as above.
function AmmoConvert.merge(stacks: { Stack }): number
	local rubles = 0
	for _, stack in stacks do
		local old = PER_GUN[stack.id]
		if not old then
			continue
		end
		local worth, id = stack.n * old[1], old[2] :: string
		local n = math.floor(worth / Items[id].value)
		if not stack.bound then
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
