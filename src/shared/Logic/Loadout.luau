--!strict
-- Moves the chosen gear out of the stash into a run inventory. Changes nothing unless everything is valid.
local Items = require("../Config/Items")
local Game = require("../Config/Game")
local Inventory = require("./Inventory")
local Types = require("../Types")

type Stack = Types.Stack
export type Request = { rookie: boolean, items: { { uid: number, n: number } } }

local LIMITS: { [string]: number } = { weapon = 2, armor = 1, mask = 1, backpack = 1 }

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
		Inventory.add(gear, nextUid, taken.id, taken.n, taken.dur)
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
		if not perCategory.ammo then
			Inventory.add(gear, nextUid, "Ammo", kit.ammo, nil, true)
		end
	end

	if Inventory.weight(gear) > Inventory.capacity(gear, baseKg) then
		return nil, nil, "TooHeavy"
	end
	return gear, left, nil
end
