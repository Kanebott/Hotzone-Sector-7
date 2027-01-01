--!strict
-- Container types a block can place. What is in one has to fit its name.
-- `weights`: how likely each item category is. An item id in there counts on its own, apart from its category; 0 keeps it out.
export type Container = {
	name: string,
	seconds: number,
	rolls: { min: number, max: number },
	weights: { [string]: number },
	sure: string?, -- the first item is always one of this category, or this item
	amounts: { [string]: number }?, -- ammo: times as much of it; items: up to so many at once
	luck: number?, -- on top of the danger of the map, for the special crates
	furniture: boolean?, -- everyday things: often empty, little XP, left out of the loot points on the map
}

local Containers: { [string]: Container } = {
	Wardrobe = { name = "Wardrobe", seconds = 2, rolls = { min = 2, max = 3 }, weights = { armor = 3, backpack = 3, mask = 2, valuable = 2 } },
	Crate = { name = "Crate", seconds = 3, rolls = { min = 3, max = 4 }, weights = { filter = 2, medicine = 2, radaway = 1, ammo = 2, tool = 2, backpack = 1, armor = 1, attachment = 1 }, amounts = { RadAway = 2, Bandage = 2, Filter = 2 } },
	Corpse = { name = "Corpse", seconds = 2, rolls = { min = 2, max = 3 }, weights = { weapon = 3, ammo = 3, armor = 1, mask = 1, filter = 1, radaway = 1, valuable = 1 } },
	Safe = { name = "Safe", seconds = 5, rolls = { min = 3, max = 4 }, weights = { valuable = 6, blueprint = 2, artifact = 0.3 }, sure = "valuable", amounts = { OldBanknotes = 4 } },
	Toolbox = { name = "Toolbox", seconds = 2, rolls = { min = 3, max = 4 }, weights = { tool = 6, OilCan = 0.7, Wrap = 0.5, Flashlight = 0.7, BlueprintRepairKit = 0.7 }, sure = "tool", amounts = { ScrapMetal = 2 } },
	MedCabinet = { name = "Medicine Cabinet", seconds = 3, rolls = { min = 2, max = 4 }, weights = { medicine = 6, radaway = 3, BlueprintRadAway = 0.5 }, sure = "medicine", amounts = { Bandage = 3, RadAway = 2 } },
	AmmoBox = { name = "Ammo Box", seconds = 4, rolls = { min = 2, max = 4 }, weights = { headgear = 0.5, ammo = 5, LongMagazine = 1.5, DrumMagazine = 1.5 }, sure = "ammo", amounts = { ammo = 5 } },

	-- Special crates: SpecialCrates says where, `luck` makes them hold rarer things than the plain ones around them.
	WeaponCase = { name = "Weapon Case", seconds = 4, rolls = { min = 2, max = 3 }, luck = 1.2, weights = { weapon = 6, attachment = 3, ammo = 1, Knife = 0, Crowbar = 0, Axe = 0 }, sure = "weapon", amounts = { ammo = 1.5 } },
	GunSafe = { name = "Gun Safe", seconds = 6, rolls = { min = 3, max = 4 }, luck = 1.5, weights = { weapon = 8, attachment = 1, ammo = 2, Knife = 0, Crowbar = 0, Axe = 0 }, sure = "weapon", amounts = { ammo = 1.5 } },
	TraumaCase = { name = "Trauma Case", seconds = 3, rolls = { min = 3, max = 5 }, luck = 1.4, weights = { medicine = 7, radaway = 2, BlueprintRadAway = 0.3 }, sure = "medicine", amounts = { Bandage = 4, RadAway = 3, Medkit = 2 } },
	ServerRack = { name = "Server Rack", seconds = 5, rolls = { min = 2, max = 3 }, luck = 1.3, weights = { blueprint = 4, SealedDossier = 4, ScrapMetal = 1, Toolset = 1, GoldIcon = 0 }, sure = "blueprint" },
	DepositBoxes = { name = "Deposit Boxes", seconds = 6, rolls = { min = 3, max = 4 }, luck = 1.3, weights = { valuable = 9, artifact = 0.3 }, sure = "valuable", amounts = { OldBanknotes = 4, SilverWatch = 2 } },
	CashCart = { name = "Cash Cart", seconds = 3, rolls = { min = 3, max = 5 }, luck = 1.1, weights = { valuable = 1 }, sure = "OldBanknotes", amounts = { OldBanknotes = 6, SilverWatch = 2 } },
	AirDrop = { name = "Air Drop", seconds = 7, rolls = { min = 4, max = 5 }, luck = 1.6, weights = { weapon = 4, armor = 3, attachment = 2, ammo = 2, mask = 1, backpack = 1, medicine = 1, Knife = 0, Crowbar = 0, Axe = 0 }, sure = "weapon", amounts = { ammo = 2 } },
	CryoCase = { name = "Cryo Case", seconds = 5, rolls = { min = 2, max = 3 }, luck = 1.4, weights = { medicine = 4, radaway = 2, artifact = 2 }, sure = "medicine", amounts = { RadAway = 3, Medkit = 2 } },
	SmugglerTrunk = { name = "Smuggler's Trunk", seconds = 4, rolls = { min = 3, max = 4 }, luck = 1.2, weights = { valuable = 5, weapon = 2, attachment = 2, Knife = 0, Crowbar = 0, Axe = 0 }, sure = "valuable", amounts = { OldBanknotes = 3 } },
	ToolChest = { name = "Tool Chest", seconds = 3, rolls = { min = 3, max = 5 }, luck = 1.3, weights = { tool = 7, OilCan = 0.7, Wrap = 0.5, Flashlight = 0.7, BlueprintRepairKit = 0.7 }, sure = "tool", amounts = { ScrapMetal = 2, RepairKit = 2 } },

	-- Furniture and vehicles. assets/source/map/furniture.py puts these around what already stands in the blocks.
	Locker = { name = "Locker", seconds = 2, rolls = { min = 0, max = 2 }, weights = { headgear = 0.5, backpack = 2, armor = 2, mask = 1, valuable = 1 }, furniture = true },
	Toilet = { name = "Toilet", seconds = 2, rolls = { min = 0, max = 1 }, weights = { medicine = 1, radaway = 1, valuable = 1 }, furniture = true },
	Desk = { name = "Desk", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 4, blueprint = 0.5 }, furniture = true },
	LabTable = { name = "Lab Table", seconds = 2, rolls = { min = 0, max = 1 }, weights = { radaway = 3, medicine = 2, filter = 1, BlueprintRadAway = 0.5 }, furniture = true },
	Files = { name = "Filing Cabinet", seconds = 3, rolls = { min = 0, max = 1 }, weights = { SealedDossier = 3, blueprint = 2, OldBanknotes = 1 }, furniture = true },
	Bookcase = { name = "Bookcase", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 4, blueprint = 0.5 }, furniture = true },
	Cabinet = { name = "TV Stand", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 3, tool = 1, Flashlight = 0.5 }, furniture = true },
	Fridge = { name = "Fridge", seconds = 2, rolls = { min = 0, max = 1 }, weights = { medicine = 3, radaway = 2 }, furniture = true },
	Stove = { name = "Stove", seconds = 2, rolls = { min = 0, max = 1 }, weights = { tool = 3, Knife = 1 }, furniture = true },
	Cupboard = { name = "Kitchen Cupboard", seconds = 2, rolls = { min = 0, max = 1 }, weights = { Knife = 2, tool = 1, medicine = 1, SilverWatch = 0.5 }, furniture = true },
	Sofa = { name = "Sofa", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 1 }, furniture = true },
	MedShelf = { name = "Medicine Shelf", seconds = 3, rolls = { min = 0, max = 2 }, weights = { medicine = 5, radaway = 3 }, furniture = true },
	Shelf = { name = "Storage Shelf", seconds = 3, rolls = { min = 0, max = 2 }, weights = { tool = 4, filter = 2, backpack = 0.5 }, furniture = true },
	Workbench = { name = "Workbench", seconds = 3, rolls = { min = 0, max = 2 }, weights = { tool = 6, attachment = 2, blueprint = 0.5 }, furniture = true },
	Counter = { name = "Counter", seconds = 2, rolls = { min = 0, max = 1 }, weights = { valuable = 1 }, furniture = true },
	Suitcase = { name = "Suitcase", seconds = 2, rolls = { min = 0, max = 2 }, weights = { valuable = 4, backpack = 1, armor = 1, medicine = 1 }, furniture = true },
	Pram = { name = "Pram", seconds = 2, rolls = { min = 0, max = 1 }, weights = { medicine = 3, valuable = 1 }, furniture = true },
	Trash = { name = "Trash", seconds = 2, rolls = { min = 0, max = 1 }, weights = { tool = 4, filter = 0.5, valuable = 0.5 }, furniture = true },
	Car = { name = "Car Trunk", seconds = 3, rolls = { min = 0, max = 2 }, weights = { tool = 5, Crowbar = 1, Axe = 0.5, backpack = 0.5, Medkit = 1 }, furniture = true },
	Ambulance = { name = "Ambulance", seconds = 4, rolls = { min = 1, max = 3 }, weights = { medicine = 5, radaway = 3 }, furniture = true },
	ArmyTruck = { name = "Army Truck", seconds = 4, rolls = { min = 1, max = 3 }, weights = { headgear = 0.5, ammo = 4, weapon = 2, armor = 2, attachment = 1, mask = 1, Knife = 0, Crowbar = 0, Axe = 0 }, amounts = { ammo = 1.5 }, furniture = true },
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
