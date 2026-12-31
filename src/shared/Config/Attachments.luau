--!strict
-- Weapon attachments: which slot, which guns, what they change, and how they are made. Weight, value and price are in Items.
export type Slot = "Optic" | "Muzzle" | "Foregrip" | "Tactical" | "Magazine" | "Stock"
-- Factors on the numbers in Weapons, except `aimSpread`, `sway` and `kick`, which are factors on what the player feels.
export type Effects = {
	damage: number?,
	noise: number?,
	spread: number?,
	aimSpread: number?, -- on the spread while aiming, on top of `spread`
	reload: number?,
	range: number?,
	magazine: number?,
	kick: number?, -- how far the view climbs with a shot
}
-- `kept`: a tool that has to be there but is not used up.
export type Need = { id: string, n: number, kept: boolean? }
export type Attachment = {
	slot: Slot,
	text: string,
	fits: string, -- in words, for the menu
	effects: Effects,
	zoom: number?, -- field of view while looking through it
	scope: boolean?, -- has an eyepiece that covers the screen
	zooms: { number }?, -- magnifications to step through; see Logic/Scope
	seconds: number, -- to craft one
	needs: { Need },
	blueprint: boolean?, -- has to be learned before it can be crafted
}

local MINUTE = 60

local Types: { [string]: Attachment } = {
	RedDot = {
		slot = "Optic",
		text = "A clear red dot. Quick to aim with, whatever the light.",
		fits = "Fits every gun with a rail.",
		effects = { aimSpread = 0.7 },
		zoom = 50,
		seconds = 12 * MINUTE,
		needs = { { id = "ScrapMetal", n = 4 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
		blueprint = true,
	},
	Scope = {
		slot = "Optic",
		text = "Four times closer. Slow in a corridor, deadly across a street.",
		fits = "Fits rifles, the machine gun and the sniper rifles.",
		effects = { aimSpread = 0.45, range = 1.25 },
		zoom = 18,
		scope = true,
		seconds = 15 * MINUTE,
		needs = { { id = "ScrapMetal", n = 5 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
		blueprint = true,
	},
	Suppressor = {
		slot = "Muzzle",
		text = "Swallows most of the bang. Blind Ones have to come much closer to hear you.",
		fits = "Fits rifles and pistols.",
		effects = { noise = 0.2, damage = 0.96, spread = 0.93 },
		seconds = 15 * MINUTE,
		needs = { { id = "ScrapMetal", n = 6 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
		blueprint = true,
	},
	OilCan = {
		slot = "Muzzle",
		text = "An old oil filter, a hose clamp and tape. Crude, but it works.",
		fits = "Fits rifles and pistols.",
		effects = { noise = 0.35, damage = 0.96, spread = 1.21 },
		seconds = 2.5 * MINUTE,
		needs = { { id = "ScrapMetal", n = 3 }, { id = "Toolset", n = 1, kept = true } },
	},
	Brake = {
		slot = "Muzzle",
		text = "Vents the gas to the sides. Less climb, more noise.",
		fits = "Fits most long guns.",
		effects = { kick = 0.65, spread = 0.9, noise = 1.12 },
		seconds = 5 * MINUTE,
		needs = { { id = "ScrapMetal", n = 5 }, { id = "Toolset", n = 1, kept = true } },
	},
	VerticalGrip = {
		slot = "Foregrip",
		text = "Something to hold on to. Keeps long bursts together.",
		fits = "Fits automatic guns and the drum shotgun.",
		effects = { spread = 0.85, kick = 0.8 },
		seconds = 5 * MINUTE,
		needs = { { id = "ScrapMetal", n = 5 }, { id = "Toolset", n = 1, kept = true } },
	},
	AngledGrip = {
		slot = "Foregrip",
		text = "Pulls the gun into the shoulder. Best when you take aim.",
		fits = "Fits automatic rifles and the machine gun.",
		effects = { aimSpread = 0.75, kick = 0.85, reload = 0.95 },
		seconds = 6 * MINUTE,
		needs = { { id = "ScrapMetal", n = 6 }, { id = "Toolset", n = 1, kept = true } },
		blueprint = true,
	},
	Flashlight = {
		slot = "Tactical",
		text = "Lights up what the gun points at. Everyone can see where you are.",
		fits = "Fits every gun but the double-barrel and the revolver.",
		effects = {},
		seconds = 4 * MINUTE,
		needs = { { id = "ScrapMetal", n = 4 }, { id = "Toolset", n = 1, kept = true } },
	},
	Laser = {
		slot = "Tactical",
		text = "Shows where a shot from the hip will land.",
		fits = "Fits every gun but the double-barrel and the revolver.",
		effects = { spread = 0.75 },
		seconds = 10 * MINUTE,
		needs = { { id = "ScrapMetal", n = 3 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
		blueprint = true,
	},
	LongMagazine = {
		slot = "Magazine",
		text = "Half as many rounds again. Heavier, and slower to change.",
		fits = "Fits guns with a box magazine.",
		effects = { magazine = 1.5, reload = 1.15 },
		seconds = 10 * MINUTE,
		needs = { { id = "ScrapMetal", n = 4 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
		blueprint = true,
	},
	StockPad = {
		slot = "Stock",
		text = "A rubber pad for the shoulder. Takes the edge off the kick.",
		fits = "Fits every long gun.",
		effects = { kick = 0.8 },
		seconds = 2 * MINUTE,
		needs = { { id = "ScrapMetal", n = 2 }, { id = "Toolset", n = 1, kept = true } },
	},
	Wrap = {
		slot = "Stock",
		text = "Cord and tape round the handguard. A steadier hold for very little.",
		fits = "Fits rifles and the machine gun.",
		effects = { spread = 0.95, reload = 0.95 },
		seconds = 1.5 * MINUTE,
		needs = { { id = "ScrapMetal", n = 2 }, { id = "Toolset", n = 1, kept = true } },
	},
	HoloSight = {
		slot = "Optic",
		text = "A ring of light in a wide window. Steadier and closer than a red dot.",
		fits = "Fits every long gun but the double-barrel and the Anti-Materiel Rifle.",
		effects = { aimSpread = 0.6 },
		zoom = 46,
		seconds = 16 * MINUTE,
		needs = { { id = "ScrapMetal", n = 6 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
		blueprint = true,
	},
	Choke = {
		slot = "Muzzle",
		text = "Squeezes the pellets together. A shotgun that reaches farther.",
		fits = "Fits the pump and drum shotguns.",
		effects = { spread = 0.7, range = 1.2 },
		seconds = 5 * MINUTE,
		needs = { { id = "ScrapMetal", n = 5 }, { id = "Toolset", n = 1, kept = true } },
	},
	Bipod = {
		slot = "Foregrip",
		text = "Two legs under the barrel. The rifle stays where it is put.",
		fits = "Fits rifles.",
		effects = { kick = 0.6, aimSpread = 0.8 },
		seconds = 6 * MINUTE,
		needs = { { id = "ScrapMetal", n = 5 }, { id = "Toolset", n = 1, kept = true } },
	},
	DrumMagazine = {
		slot = "Magazine",
		text = "Twice the rounds in one drum. Heavy, and slow to change.",
		fits = "Fits automatic guns.",
		effects = { magazine = 2, reload = 1.35 },
		seconds = 14 * MINUTE,
		needs = { { id = "ScrapMetal", n = 7 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
		blueprint = true,
	},
	CheekRest = {
		slot = "Stock",
		text = "Somewhere to lay your face. The eye finds the sights the same way every time.",
		fits = "Fits rifles, shotguns and the machine gun.",
		effects = { aimSpread = 0.8, kick = 0.85 },
		seconds = 2.5 * MINUTE,
		needs = { { id = "ScrapMetal", n = 3 }, { id = "Toolset", n = 1, kept = true } },
	},
	ScopeShort = {
		slot = "Optic",
		text = "One to four times, at the turn of a wheel.",
		fits = "Fits sniper rifles.",
		effects = { aimSpread = 0.5, range = 1.15 },
		zoom = 30,
		scope = true,
		zooms = { 1, 2, 4 },
		seconds = 12 * MINUTE,
		needs = { { id = "ScrapMetal", n = 6 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
	},
	ScopeVariable = {
		slot = "Optic",
		text = "Three to nine times. The all-rounder for long sight lines.",
		fits = "Fits sniper rifles.",
		effects = { aimSpread = 0.4, range = 1.25 },
		zoom = 30,
		scope = true,
		zooms = { 3, 6, 9 },
		seconds = 18 * MINUTE,
		needs = { { id = "ScrapMetal", n = 8 }, { id = "RepairKit", n = 2 }, { id = "Toolset", n = 1, kept = true } },
	},
	ScopeLong = {
		slot = "Optic",
		text = "Five to twenty-five times. Reads a face across the whole block.",
		fits = "Fits sniper rifles.",
		effects = { aimSpread = 0.3, range = 1.35 },
		zoom = 30,
		scope = true,
		zooms = { 5, 10, 15, 25 },
		seconds = 25 * MINUTE,
		needs = { { id = "ScrapMetal", n = 10 }, { id = "RepairKit", n = 2 }, { id = "Toolset", n = 1, kept = true } },
	},
	LongSuppressor = {
		slot = "Muzzle",
		text = "A long can. The quietest a sniper rifle gets.",
		fits = "Fits sniper rifles.",
		effects = { noise = 0.15, damage = 0.95, spread = 0.9 },
		seconds = 18 * MINUTE,
		needs = { { id = "ScrapMetal", n = 8 }, { id = "RepairKit", n = 1 }, { id = "Toolset", n = 1, kept = true } },
	},
	HeavyBrake = {
		slot = "Muzzle",
		text = "Tames the worst of the kick. Very loud.",
		fits = "Fits sniper rifles.",
		effects = { kick = 0.45, noise = 1.2 },
		seconds = 8 * MINUTE,
		needs = { { id = "ScrapMetal", n = 7 }, { id = "Toolset", n = 1, kept = true } },
	},
}

-- What each gun takes. A gun that is not listed takes nothing.

local Guns: { [string]: { string } } = {
	AssaultRifle = { "RedDot", "Scope", "Suppressor", "OilCan", "Brake", "VerticalGrip", "AngledGrip", "Flashlight", "Laser", "LongMagazine", "StockPad", "Wrap", "HoloSight", "Bipod", "DrumMagazine", "CheekRest" },
	LightMachineGun = { "RedDot", "Scope", "Suppressor", "OilCan", "Brake", "VerticalGrip", "AngledGrip", "Flashlight", "Laser", "StockPad", "Wrap", "HoloSight", "CheekRest" },
	Carbine = { "RedDot", "Scope", "Suppressor", "OilCan", "Brake", "Flashlight", "Laser", "LongMagazine", "StockPad", "Wrap", "HoloSight", "Bipod", "CheekRest" },
	BoltRifle = { "RedDot", "Scope", "Suppressor", "OilCan", "Brake", "Flashlight", "Laser", "StockPad", "Wrap", "HoloSight", "Bipod", "CheekRest" },
	Shotgun = { "RedDot", "Flashlight", "Laser", "Brake", "StockPad", "HoloSight", "Choke", "CheekRest" },
	DoubleBarrel = { "StockPad", "CheekRest" },
	ServicePistol = { "Suppressor", "OilCan", "Flashlight", "Laser", "LongMagazine" },
	MachinePistol = { "RedDot", "Suppressor", "OilCan", "Flashlight", "Laser", "LongMagazine" },
	Revolver = { "RedDot" },
	Submachine = { "RedDot", "HoloSight", "Suppressor", "OilCan", "VerticalGrip", "Flashlight", "Laser", "LongMagazine", "DrumMagazine", "StockPad" },
	Whisper = { "RedDot", "HoloSight", "Scope", "VerticalGrip", "AngledGrip", "Flashlight", "Laser", "LongMagazine", "DrumMagazine", "StockPad" },
	MarksmanRifle = { "RedDot", "HoloSight", "Scope", "ScopeShort", "ScopeVariable", "ScopeLong", "LongSuppressor", "HeavyBrake", "CheekRest", "Suppressor", "OilCan", "Brake", "Bipod", "Flashlight", "Laser", "LongMagazine", "StockPad", "Wrap" },
	RangerRifle = { "RedDot", "HoloSight", "Scope", "ScopeShort", "ScopeVariable", "ScopeLong", "Suppressor", "LongSuppressor", "Brake", "HeavyBrake", "Bipod", "VerticalGrip", "AngledGrip", "Flashlight", "Laser", "LongMagazine", "StockPad", "Wrap", "CheekRest" },
	SniperRifle = { "RedDot", "HoloSight", "Scope", "ScopeShort", "ScopeVariable", "ScopeLong", "Suppressor", "LongSuppressor", "Brake", "HeavyBrake", "Bipod", "VerticalGrip", "AngledGrip", "Flashlight", "Laser", "LongMagazine", "StockPad", "Wrap", "CheekRest" },
	-- Its brake and bipod are part of the gun.
	FiftyCal = { "RedDot", "HoloSight", "Scope", "ScopeShort", "ScopeVariable", "ScopeLong", "Suppressor", "LongSuppressor", "VerticalGrip", "AngledGrip", "Flashlight", "Laser", "LongMagazine", "StockPad", "Wrap", "CheekRest" },
	DrumShotgun = { "RedDot", "HoloSight", "Choke", "Brake", "VerticalGrip", "Flashlight", "Laser", "StockPad" },
	HeavySniper = { "RedDot", "Scope", "ScopeShort", "ScopeVariable", "ScopeLong", "Flashlight", "Laser", "LongMagazine", "StockPad" },
}

return table.freeze({
	Types = Types,
	Guns = Guns,
	Slots = { "Optic", "Muzzle", "Foregrip", "Tactical", "Magazine", "Stock" } :: { Slot },
	-- In the order of the crafting list: the easy ones first.
	Order = { "OilCan", "StockPad", "Wrap", "CheekRest", "Flashlight", "Brake", "Choke", "Bipod", "VerticalGrip", "AngledGrip", "Laser", "LongMagazine", "DrumMagazine", "RedDot", "Suppressor", "LongSuppressor", "HeavyBrake", "Scope", "HoloSight", "ScopeShort", "ScopeVariable", "ScopeLong" },
	QueueSize = 6, -- places that are shown
	-- Places that can be used at each level of the hideout; the last one counts for every level above.
	QueueOpen = { 4, 5, 6 },
})
