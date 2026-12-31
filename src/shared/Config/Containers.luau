--!strict
-- Container types a block can place. `weights` = how likely each item category is.
export type Container = {
	name: string,
	seconds: number,
	rolls: { min: number, max: number },
	weights: { [string]: number },
	furniture: boolean?, -- everyday things: often empty, little XP, left out of the loot points on the map
}

local Containers: { [string]: Container } = {
	Wardrobe = { name = "Wardrobe", seconds = 2, rolls = { min = 1, max = 3 }, weights = { valuable = 4, medicine = 1, armor = 1, backpack = 1, mask = 1, radaway = 1 } },
	Crate = { name = "Crate", seconds = 3, rolls = { min = 2, max = 3 }, weights = { tool = 4, filter = 2, ammo = 2, valuable = 1, backpack = 1, blueprint = 0.5, attachment = 0.7 } },
	Corpse = { name = "Corpse", seconds = 2, rolls = { min = 1, max = 3 }, weights = { ammo = 3, radaway = 2, filter = 2, weapon = 1, mask = 1, valuable = 2 } },
	Safe = { name = "Safe", seconds = 5, rolls = { min = 2, max = 3 }, weights = { valuable = 6, blueprint = 2, artifact = 0.3 } },
	Toolbox = { name = "Toolbox", seconds = 2, rolls = { min = 1, max = 3 }, weights = { tool = 6, filter = 2, blueprint = 0.5, attachment = 0.7 } },
	MedCabinet = { name = "Medicine Cabinet", seconds = 3, rolls = { min = 1, max = 3 }, weights = { medicine = 5, radaway = 4, mask = 0.5 } },
	AmmoBox = { name = "Ammo Box", seconds = 4, rolls = { min = 2, max = 3 }, weights = { ammo = 5, weapon = 2, armor = 1, headgear = 0.5, attachment = 1 } },

	-- Furniture and vehicles. assets/source/map/furniture.py puts these around what already stands in the blocks.
	Locker = { name = "Locker", seconds = 2, rolls = { min = 0, max = 2 }, weights = { valuable = 2, armor = 1, headgear = 0.5, mask = 1, backpack = 1, ammo = 1, tool = 1 }, furniture = true },
	Toilet = { name = "Toilet", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 2, medicine = 1, radaway = 1, ammo = 0.5 }, furniture = true },
	Desk = { name = "Desk", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 4, tool = 1, blueprint = 0.5, medicine = 0.5 }, furniture = true },
	LabTable = { name = "Lab Table", seconds = 2, rolls = { min = 0, max = 1 }, weights = { radaway = 3, medicine = 2, filter = 2, blueprint = 0.5 }, furniture = true },
	Files = { name = "Filing Cabinet", seconds = 3, rolls = { min = 0, max = 1 }, weights = { valuable = 4, blueprint = 1 }, furniture = true },
	Bookcase = { name = "Bookcase", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 4, blueprint = 0.5 }, furniture = true },
	Cabinet = { name = "TV Stand", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 3, tool = 1, attachment = 0.3 }, furniture = true },
	Fridge = { name = "Fridge", seconds = 2, rolls = { min = 0, max = 1 }, weights = { medicine = 3, radaway = 2, valuable = 0.5 }, furniture = true },
	Stove = { name = "Stove", seconds = 2, rolls = { min = 0, max = 1 }, weights = { tool = 3, valuable = 1 }, furniture = true },
	Cupboard = { name = "Kitchen Cupboard", seconds = 2, rolls = { min = 0, max = 1 }, weights = { medicine = 2, tool = 2, weapon = 0.5, valuable = 1 }, furniture = true },
	Sofa = { name = "Sofa", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 4, ammo = 1 }, furniture = true },
	MedShelf = { name = "Medicine Shelf", seconds = 3, rolls = { min = 0, max = 2 }, weights = { medicine = 5, radaway = 4, mask = 0.5 }, furniture = true },
	Shelf = { name = "Storage Shelf", seconds = 3, rolls = { min = 0, max = 2 }, weights = { tool = 4, filter = 2, backpack = 0.5, attachment = 0.5 }, furniture = true },
	Workbench = { name = "Workbench", seconds = 3, rolls = { min = 0, max = 2 }, weights = { tool = 6, attachment = 1, blueprint = 0.5 }, furniture = true },
	Counter = { name = "Counter", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 4, medicine = 1, tool = 1 }, furniture = true },
	Suitcase = { name = "Suitcase", seconds = 2, rolls = { min = 0, max = 2 }, weights = { valuable = 4, medicine = 1, mask = 0.5, backpack = 1 }, furniture = true },
	Pram = { name = "Pram", seconds = 2, rolls = { min = 0, max = 1 }, weights = { medicine = 2, valuable = 1, filter = 1 }, furniture = true },
	Trash = { name = "Trash", seconds = 2, rolls = { min = 0, max = 1 }, weights = { tool = 3, filter = 1, medicine = 0.5, valuable = 0.5 }, furniture = true },
	Car = { name = "Car Trunk", seconds = 3, rolls = { min = 0, max = 2 }, weights = { tool = 4, filter = 1, valuable = 1, backpack = 0.5, weapon = 0.5 }, furniture = true },
	Ambulance = { name = "Ambulance", seconds = 4, rolls = { min = 1, max = 3 }, weights = { medicine = 5, radaway = 3, mask = 1 }, furniture = true },
	ArmyTruck = { name = "Army Truck", seconds = 4, rolls = { min = 1, max = 3 }, weights = { ammo = 4, armor = 1, headgear = 0.5, weapon = 1, filter = 2, mask = 1 }, furniture = true },
	Cargo = { name = "Cargo Container", seconds = 4, rolls = { min = 1, max = 2 }, weights = { tool = 4, filter = 2, valuable = 1, backpack = 1, attachment = 0.7 }, furniture = true },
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
	XpPerFurniture = 2,
	FurnitureExtra = 0.3, -- share of the extra-item chance of dangerous maps that furniture gets
})
