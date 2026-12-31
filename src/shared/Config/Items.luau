--!strict
-- Every item in the game. `price` = the trader (or the workbench) sells it; `value` = what selling it pays.
export type Category =
	"weapon" | "armor" | "mask" | "backpack" | "ammo" | "medicine" | "radaway" | "filter" | "tool" | "valuable" | "blueprint" | "artifact" | "attachment"
export type Rarity = "Common" | "Uncommon" | "Rare" | "Legendary"
export type Use = {
	seconds: number,
	cooldown: number?,
	rad: number?, -- added to the radiation meter
	heal: number?,
	cureSickness: boolean?,
	refillFilter: boolean?,
	repair: number?, -- % durability for the weapon in hand
}
export type Item = {
	name: string,
	category: Category,
	rarity: Rarity,
	weight: number,
	value: number,
	price: number?,
	stack: number,
	durability: number?, -- weapons and armor in %, masks in filter seconds
	protection: number?, -- mask: share of radiation blocked; armor: share of damage blocked
	carryKg: number?,
	use: Use?,
	unlocks: string?, -- blueprint: recipe id
	noLoot: boolean?,
}

local FILTER_SECONDS = 30 * 60

local Items: { [string]: Item } = {
	-- weapons (how they fight is in Weapons)
	Knife = { name = "Knife", category = "weapon", rarity = "Common", weight = 0.5, value = 30, price = 80, stack = 1, durability = 100 },
	Crowbar = { name = "Crowbar", category = "weapon", rarity = "Common", weight = 2.5, value = 40, price = 100, stack = 1, durability = 100 },
	Axe = { name = "Fire Axe", category = "weapon", rarity = "Uncommon", weight = 3.5, value = 95, price = 240, stack = 1, durability = 100 },
	ServicePistol = { name = "Service Pistol", category = "weapon", rarity = "Uncommon", weight = 1.2, value = 120, price = 300, stack = 1, durability = 100 },
	Revolver = { name = "Revolver", category = "weapon", rarity = "Uncommon", weight = 1.4, value = 150, price = 380, stack = 1, durability = 100 },
	MachinePistol = { name = "Machine Pistol", category = "weapon", rarity = "Rare", weight = 2.2, value = 340, stack = 1, durability = 100 },
	BoltRifle = { name = "Bolt-Action Rifle", category = "weapon", rarity = "Uncommon", weight = 4.5, value = 180, price = 450, stack = 1, durability = 100 },
	Carbine = { name = "Carbine", category = "weapon", rarity = "Rare", weight = 3.8, value = 400, stack = 1, durability = 100 },
	AssaultRifle = { name = "Assault Rifle", category = "weapon", rarity = "Rare", weight = 4, value = 520, stack = 1, durability = 100 },
	DoubleBarrel = { name = "Double-Barrel Shotgun", category = "weapon", rarity = "Uncommon", weight = 4, value = 170, price = 420, stack = 1, durability = 100 },
	Shotgun = { name = "Pump Shotgun", category = "weapon", rarity = "Rare", weight = 4.5, value = 430, stack = 1, durability = 100 },
	LightMachineGun = { name = "Light Machine Gun", category = "weapon", rarity = "Legendary", weight = 10, value = 1300, stack = 1, durability = 100 },
	Submachine = { name = "Submachine Gun", category = "weapon", rarity = "Rare", weight = 2.8, value = 460, price = 1150, stack = 1, durability = 100 },
	Whisper = { name = "Silenced Carbine", category = "weapon", rarity = "Rare", weight = 3.4, value = 680, price = 1700, stack = 1, durability = 100 },
	MarksmanRifle = { name = "Marksman Rifle", category = "weapon", rarity = "Rare", weight = 4.8, value = 620, price = 1550, stack = 1, durability = 100 },
	DrumShotgun = { name = "Drum Shotgun", category = "weapon", rarity = "Legendary", weight = 5.5, value = 1250, stack = 1, durability = 100 },
	HeavySniper = { name = "Anti-Materiel Rifle", category = "weapon", rarity = "Legendary", weight = 12, value = 1800, stack = 1, durability = 100 },

	-- ammunition: every gun has its own (`ammo` in Weapons). Priced by gun: change `value` and `price` here.
	AmmoServicePistol = { name = "Pistol Ammo", category = "ammo", rarity = "Common", weight = 0.02, value = 1, price = 3, stack = 60 },
	AmmoRevolver = { name = "Revolver Ammo", category = "ammo", rarity = "Common", weight = 0.02, value = 2, price = 6, stack = 60 },
	AmmoMachinePistol = { name = "Machine Pistol Ammo", category = "ammo", rarity = "Common", weight = 0.02, value = 1, price = 3, stack = 60 },
	AmmoBoltRifle = { name = "Bolt Rifle Ammo", category = "ammo", rarity = "Common", weight = 0.02, value = 3, price = 9, stack = 60 },
	AmmoCarbine = { name = "Carbine Ammo", category = "ammo", rarity = "Common", weight = 0.02, value = 2, price = 6, stack = 60 },
	AmmoAssaultRifle = { name = "Assault Rifle Ammo", category = "ammo", rarity = "Common", weight = 0.02, value = 2, price = 6, stack = 60 },
	AmmoDoubleBarrel = { name = "Double-Barrel Shells", category = "ammo", rarity = "Common", weight = 0.02, value = 2, price = 6, stack = 60 },
	AmmoShotgun = { name = "Pump Shells", category = "ammo", rarity = "Common", weight = 0.02, value = 2, price = 6, stack = 60 },
	AmmoLightMachineGun = { name = "Machine Gun Ammo", category = "ammo", rarity = "Common", weight = 0.02, value = 2, price = 6, stack = 60 },
	AmmoSubmachine = { name = "9 mm SMG Rounds", category = "ammo", rarity = "Common", weight = 0.02, value = 1, price = 3, stack = 60 },
	AmmoWhisper = { name = "Subsonic Rounds", category = "ammo", rarity = "Common", weight = 0.02, value = 2, price = 6, stack = 60 },
	AmmoMarksmanRifle = { name = "Match Rifle Rounds", category = "ammo", rarity = "Common", weight = 0.02, value = 3, price = 9, stack = 60 },
	AmmoDrumShotgun = { name = "Drum Buckshot", category = "ammo", rarity = "Common", weight = 0.02, value = 2, price = 6, stack = 60 },
	AmmoHeavySniper = { name = "Anti-Materiel Rounds", category = "ammo", rarity = "Common", weight = 0.02, value = 3, price = 9, stack = 60 },

	VestLight = { name = "Padded Vest", category = "armor", rarity = "Uncommon", weight = 4, value = 160, price = 400, stack = 1, durability = 100, protection = 0.15 },
	VestHeavy = { name = "Plate Vest", category = "armor", rarity = "Rare", weight = 9, value = 480, stack = 1, durability = 100, protection = 0.3 },

	MaskT1 = { name = "Dust Mask", category = "mask", rarity = "Uncommon", weight = 0.6, value = 90, price = 220, stack = 1, durability = FILTER_SECONDS, protection = 0.3 },
	MaskT2 = { name = "Gas Mask", category = "mask", rarity = "Rare", weight = 1.2, value = 340, stack = 1, durability = FILTER_SECONDS, protection = 0.6 },
	MaskT3 = { name = "Sealed Respirator", category = "mask", rarity = "Legendary", weight = 1.8, value = 1100, stack = 1, durability = FILTER_SECONDS, protection = 0.9 },

	BackpackSmall = { name = "Small Backpack", category = "backpack", rarity = "Common", weight = 1, value = 0, stack = 1, carryKg = 0, noLoot = true },
	BackpackT1 = { name = "Field Pack", category = "backpack", rarity = "Uncommon", weight = 1.5, value = 140, price = 350, stack = 1, carryKg = 10 },
	BackpackT2 = { name = "Expedition Pack", category = "backpack", rarity = "Rare", weight = 2, value = 420, stack = 1, carryKg = 20 },
	BackpackT3 = { name = "Salvager Frame", category = "backpack", rarity = "Legendary", weight = 3, value = 1200, stack = 1, carryKg = 30 },

	RadAway = { name = "Rad-Away", category = "radaway", rarity = "Common", weight = 0.1, value = 25, price = 60, stack = 5, use = { seconds = 3, cooldown = 10, rad = -25 } },
	Filter = { name = "Mask Filter", category = "filter", rarity = "Common", weight = 0.4, value = 30, price = 75, stack = 3, use = { seconds = 5, refillFilter = true } },
	Bandage = { name = "Bandage", category = "medicine", rarity = "Common", weight = 0.1, value = 12, price = 30, stack = 5, use = { seconds = 3, heal = 25 } },
	Medkit = { name = "Medkit", category = "medicine", rarity = "Uncommon", weight = 0.8, value = 70, price = 170, stack = 2, use = { seconds = 5, heal = 75 } },
	DoctorsKit = { name = "Doctor's Kit", category = "medicine", rarity = "Rare", weight = 2, value = 380, price = 950, stack = 1, use = { seconds = 8, rad = -100, heal = 50, cureSickness = true } },

	ScrapMetal = { name = "Scrap Metal", category = "tool", rarity = "Common", weight = 2, value = 18, stack = 10 },
	Toolset = { name = "Toolset", category = "tool", rarity = "Uncommon", weight = 3, value = 95, stack = 1 },
	RepairKit = { name = "Repair Kit", category = "tool", rarity = "Rare", weight = 1.5, value = 210, stack = 2, use = { seconds = 5, repair = 50 } },

	OldBanknotes = { name = "Old Banknotes", category = "valuable", rarity = "Common", weight = 0.1, value = 35, stack = 10 },
	SilverWatch = { name = "Silver Watch", category = "valuable", rarity = "Uncommon", weight = 0.2, value = 130, stack = 3 },
	SealedDossier = { name = "Sealed Dossier", category = "valuable", rarity = "Rare", weight = 0.5, value = 420, stack = 1 },
	GoldIcon = { name = "Gold Icon", category = "valuable", rarity = "Legendary", weight = 1.5, value = 1500, stack = 1 },

	BlueprintRadAway = { name = "Blueprint: Rad-Away", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "RadAway" },
	BlueprintRepairKit = { name = "Blueprint: Repair Kit", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "RepairKit" },
	BlueprintAngledGrip = { name = "Blueprint: Angled Grip", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "AngledGrip" },
	BlueprintLaser = { name = "Blueprint: Laser Pointer", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "Laser" },
	BlueprintLongMagazine = { name = "Blueprint: Extended Magazine", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "LongMagazine" },
	BlueprintRedDot = { name = "Blueprint: Red Dot Sight", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "RedDot" },
	BlueprintSuppressor = { name = "Blueprint: Suppressor", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "Suppressor" },
	BlueprintScope = { name = "Blueprint: Marksman Scope 4x", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "Scope" },
	BlueprintHoloSight = { name = "Blueprint: Holographic Sight", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "HoloSight" },
	BlueprintDrumMagazine = { name = "Blueprint: Drum Magazine", category = "blueprint", rarity = "Rare", weight = 0.1, value = 250, stack = 1, unlocks = "DrumMagazine" },

	-- attachments (what they do and how they are made is in Attachments); sold at the workbench only
	OilCan = { name = "Oil-Can Suppressor", category = "attachment", rarity = "Common", weight = 0.8, value = 24, price = 60, stack = 5 },
	StockPad = { name = "Recoil Pad", category = "attachment", rarity = "Common", weight = 0.3, value = 20, price = 50, stack = 5 },
	Wrap = { name = "Cord and Tape Wrap", category = "attachment", rarity = "Common", weight = 0.2, value = 18, price = 45, stack = 5 },
	Flashlight = { name = "Flashlight", category = "attachment", rarity = "Uncommon", weight = 0.2, value = 50, price = 120, stack = 5 },
	Brake = { name = "Muzzle Brake", category = "attachment", rarity = "Uncommon", weight = 0.2, value = 60, price = 150, stack = 5 },
	VerticalGrip = { name = "Vertical Grip", category = "attachment", rarity = "Uncommon", weight = 0.2, value = 65, price = 160, stack = 5 },
	AngledGrip = { name = "Angled Grip", category = "attachment", rarity = "Uncommon", weight = 0.2, value = 75, price = 190, stack = 5 },
	Laser = { name = "Laser Pointer", category = "attachment", rarity = "Rare", weight = 0.2, value = 130, price = 320, stack = 5 },
	LongMagazine = { name = "Extended Magazine", category = "attachment", rarity = "Rare", weight = 0.6, value = 140, price = 340, stack = 5 },
	RedDot = { name = "Red Dot Sight", category = "attachment", rarity = "Rare", weight = 0.3, value = 145, price = 360, stack = 5 },
	Suppressor = { name = "Suppressor", category = "attachment", rarity = "Rare", weight = 0.5, value = 155, price = 380, stack = 5 },
	Scope = { name = "Marksman Scope 4x", category = "attachment", rarity = "Rare", weight = 0.6, value = 190, price = 470, stack = 5 },
	CheekRest = { name = "Cheek Rest", category = "attachment", rarity = "Uncommon", weight = 0.2, value = 45, price = 110, stack = 5 },
	Choke = { name = "Shotgun Choke", category = "attachment", rarity = "Uncommon", weight = 0.2, value = 70, price = 175, stack = 5 },
	Bipod = { name = "Folding Bipod", category = "attachment", rarity = "Uncommon", weight = 0.5, value = 70, price = 175, stack = 5 },
	HoloSight = { name = "Holographic Sight", category = "attachment", rarity = "Rare", weight = 0.4, value = 200, price = 500, stack = 5 },
	DrumMagazine = { name = "Drum Magazine", category = "attachment", rarity = "Rare", weight = 1.4, value = 260, price = 650, stack = 5 },

	-- artifacts (bonuses switch on with the artifact slots)
	EmberCore = { name = "Ember Core", category = "artifact", rarity = "Legendary", weight = 2, value = 1400, stack = 1 },
	SparkShard = { name = "Spark Shard", category = "artifact", rarity = "Legendary", weight = 1, value = 1300, stack = 1 },
	ShadowStone = { name = "Shadow Stone", category = "artifact", rarity = "Legendary", weight = 1.5, value = 1300, stack = 1 },
	LifeVein = { name = "Life Vein", category = "artifact", rarity = "Legendary", weight = 1, value = 1500, stack = 1 },
	IronHeart = { name = "Iron Heart", category = "artifact", rarity = "Legendary", weight = 3, value = 1600, stack = 1 },
	SilentBlade = { name = "Silent Blade", category = "artifact", rarity = "Legendary", weight = 1, value = 1300, stack = 1 },
}

return table.freeze(Items)
