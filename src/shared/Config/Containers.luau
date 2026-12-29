--!strict
-- Container types a block can place. `weights` = how likely each item category is.
export type Container = {
	name: string,
	seconds: number,
	rolls: { min: number, max: number },
	weights: { [string]: number },
}

local Containers: { [string]: Container } = {
	Wardrobe = { name = "Wardrobe", seconds = 2, rolls = { min = 1, max = 3 }, weights = { valuable = 4, medicine = 1, armor = 1, backpack = 1, mask = 1, radaway = 1 } },
	Crate = { name = "Crate", seconds = 3, rolls = { min = 2, max = 3 }, weights = { tool = 4, filter = 2, ammo = 2, valuable = 1, backpack = 1, blueprint = 0.5, attachment = 0.7 } },
	Corpse = { name = "Corpse", seconds = 2, rolls = { min = 1, max = 3 }, weights = { ammo = 3, radaway = 2, filter = 2, weapon = 1, mask = 1, valuable = 2 } },
	Safe = { name = "Safe", seconds = 5, rolls = { min = 2, max = 3 }, weights = { valuable = 6, blueprint = 2, artifact = 0.3 } },
	Toolbox = { name = "Toolbox", seconds = 2, rolls = { min = 1, max = 3 }, weights = { tool = 6, filter = 2, blueprint = 0.5, attachment = 0.7 } },
	MedCabinet = { name = "Medicine Cabinet", seconds = 3, rolls = { min = 1, max = 3 }, weights = { medicine = 5, radaway = 4, mask = 0.5 } },
	AmmoBox = { name = "Ammo Box", seconds = 4, rolls = { min = 2, max = 3 }, weights = { ammo = 5, weapon = 2, armor = 1, attachment = 1 } },
}

return table.freeze({
	Types = Containers,
	-- Containers the game itself creates: dropped bags, dead players, artifacts inside anomalies.
	Special = {
		Bag = { name = "Dropped Bag", seconds = 1 },
		Remains = { name = "Stalker Remains", seconds = 2 },
		Artifact = { name = "Artifact", seconds = 1 },
	},
	XpPerContainer = 10,
})
