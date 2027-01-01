--!strict
-- Moves the chosen gear out of the stash into a run inventory. Changes nothing unless everything is valid.
local Items = require("../Config/Items")
local Game = require("../Config/Game")
local Weapons = require("../Config/Weapons").Types
local Inventory = require("./Inventory")
local Types = require("../Types")

type Stack = Types.Stack
export type Request = { rookie: boolean, items: { { uid: number, n: number } } }

local LIMITS = Game.PackLimits

return function(stash: { Stack }, request: Request, baseKg: number, nextUid: () -> number): ({ Stack }?, { Stack }?, string?)
	local left = Inventory.copy(stash)
	local gear: { Stack } = {}
	local perCategory: { [string]: number } = {}

	for _, entry in request.items do
		local taken = Inventory.take(left, entry.uid, entry.n)
		if not taken then
			return nil, nil, "NotOwned"
		end
		local category = Items[taken.id].category
		perCategory[category] = (perCategory[category] or 0) + taken.n
		if perCategory[category] > (LIMITS[category] or math.huge) then
			return nil, nil, "TooMany"
		end
		-- Each packed stack stays its own, so a split stack is still split in the run.
		local own = table.clone(taken)
		own.uid, own.bound = nextUid(), nil
		own.dur = own.dur or Items[own.id].durability
		table.insert(gear, own)
	end

	if request.rookie then
		local kit = Game.RookieKit
		if not perCategory.weapon then
			Inventory.add(gear, nextUid, kit.weapon, 1, nil, true)
		end
		if not perCategory.backpack then
			Inventory.add(gear, nextUid, kit.backpack, 1, nil, true)
		end
		if not perCategory.radaway then
			Inventory.add(gear, nextUid, "RadAway", kit.radAway, nil, true)
		end
		-- Free rounds for the guns that come along, unless rounds for one of them were packed.
		local kinds: { string } = {}
		local supplied = false
		for _, stack in gear do
			local weapon = Weapons[stack.id]
			local ammo = weapon and weapon.ammo
			if ammo and not table.find(kinds, ammo) then
				table.insert(kinds, ammo)
				for _, other in gear do
					supplied = supplied or other.id == ammo
				end
			end
		end
		if not supplied then
			for _, ammo in kinds do
				Inventory.add(gear, nextUid, ammo, math.floor(kit.ammo / #kinds), nil, true)
			end
		end
	end

	for _, stack in gear do
		stack.packed = table.clone((stack.mods or {}) :: { [string]: string })
	end

	if Inventory.weight(gear) > Inventory.capacity(gear, baseKg) then
		return nil, nil, "TooHeavy"
	end
	return gear, left, nil
end
