--!strict
-- How each weapon fights. Weight, price and rarity are in Items. Distances and noise are in metres.
export type Weapon = {
	class: "Melee" | "Pistol" | "Rifle" | "Heavy",
	damage: number, -- per hit or pellet
	interval: number, -- seconds between attacks
	range: number,
	noise: number,
	wear: number, -- % durability per attack
	auto: boolean?, -- keeps attacking while the button is held
	magazine: number?,
	ammo: string?, -- the item this gun fires
	reload: number?,
	swaps: boolean?, -- a box magazine changed whole, however few rounds it holds (else 6 or fewer go in one by one)
	pellets: number?,
	spread: number?, -- degrees
	hip: number?, -- extra degrees when not aiming down the sights
	-- Only set by attachments, 1 without them:
	aimSpread: number?, -- on the spread that is left while aiming
	kick: number?, -- on the climb of the view with every shot
}

local Weapons: { [string]: Weapon } = {
	Knife = { class = "Melee", damage = 20, interval = 0.5, range = 2, noise = 3, wear = 0.3 },
	Crowbar = { class = "Melee", damage = 30, interval = 0.8, range = 2.3, noise = 6, wear = 0.2 },
	Axe = { class = "Melee", damage = 42, interval = 1.1, range = 2.4, noise = 6, wear = 0.4 },

	ServicePistol = { class = "Pistol", damage = 22, interval = 0.28, range = 60, noise = 45, wear = 0.4, magazine = 8, ammo = "AmmoLight", reload = 1.8, spread = 0.8 },
	Revolver = { class = "Pistol", damage = 40, interval = 0.6, range = 70, noise = 55, wear = 0.4, magazine = 6, ammo = "AmmoLight", reload = 3, spread = 0.5 },
	MachinePistol = { class = "Pistol", damage = 14, interval = 0.09, range = 45, noise = 45, wear = 0.3, auto = true, magazine = 20, ammo = "AmmoLight", reload = 2.2, spread = 2.5 },

	Submachine = { class = "Pistol", damage = 17, interval = 0.075, range = 50, noise = 45, wear = 0.25, auto = true, magazine = 30, ammo = "AmmoLight", reload = 2.3, spread = 2 },

	BoltRifle = { class = "Rifle", damage = 58, interval = 1.4, range = 200, noise = 80, wear = 0.6, magazine = 5, ammo = "AmmoMedium", reload = 3, spread = 0.1 },
	Carbine = { class = "Rifle", damage = 32, interval = 0.25, range = 150, noise = 75, wear = 0.4, magazine = 10, ammo = "AmmoMedium", reload = 2.6, spread = 0.5 },
	AssaultRifle = { class = "Rifle", damage = 26, interval = 0.11, range = 140, noise = 80, wear = 0.3, auto = true, magazine = 30, ammo = "AmmoMedium", reload = 2.6, spread = 1.4 },

	Whisper = { class = "Rifle", damage = 23, interval = 0.11, range = 90, noise = 20, wear = 0.35, auto = true, magazine = 30, ammo = "AmmoLight", reload = 2.5, spread = 1.2 }, -- silenced from the factory
	MarksmanRifle = { class = "Rifle", damage = 62, interval = 0.42, range = 180, noise = 85, wear = 0.4, magazine = 10, ammo = "AmmoMedium", reload = 2.8, spread = 0.25, hip = 2 },
	RangerRifle = { class = "Rifle", damage = 70, interval = 0.45, range = 300, noise = 85, wear = 0.5, magazine = 10, ammo = "AmmoMedium", reload = 2.8, spread = 0.15, hip = 2 },
	SniperRifle = { class = "Rifle", damage = 125, interval = 1.7, range = 400, noise = 100, wear = 0.7, magazine = 5, ammo = "AmmoHeavy", reload = 3.5, swaps = true, spread = 0.05, hip = 4 },

	Shotgun = { class = "Heavy", damage = 11, interval = 1, range = 30, noise = 90, wear = 0.8, magazine = 6, ammo = "AmmoHeavy", reload = 4, pellets = 8, spread = 5 },
	DoubleBarrel = { class = "Heavy", damage = 15, interval = 0.35, range = 22, noise = 95, wear = 1, magazine = 2, ammo = "AmmoHeavy", reload = 2.8, pellets = 8, spread = 7 },
	LightMachineGun = { class = "Heavy", damage = 28, interval = 0.1, range = 150, noise = 95, wear = 0.25, auto = true, magazine = 75, ammo = "AmmoMedium", reload = 6, spread = 2.2 },
	DrumShotgun = { class = "Heavy", damage = 10, interval = 0.45, range = 28, noise = 95, wear = 0.7, magazine = 12, ammo = "AmmoHeavy", reload = 5.5, pellets = 8, spread = 6.5 },
	HeavySniper = { class = "Heavy", damage = 150, interval = 2.0, range = 360, noise = 120, wear = 0.9, magazine = 5, ammo = "AmmoHeavy", reload = 4.2, swaps = true, spread = 0.05, hip = 5 },
	FiftyCal = { class = "Rifle", damage = 170, interval = 2.4, range = 450, noise = 130, wear = 0.9, magazine = 5, ammo = "AmmoHeavy", reload = 4.5, swaps = true, spread = 0.03, hip = 5 },
}

return table.freeze({
	Types = Weapons,
	JamChance = 0.5, -- at 0 % durability
	BrokenDamage = 0.6,
	AimSpread = 0.4, -- share of the spread that is left while aiming down the sights
	SickSpread = 3, -- extra degrees while radiation makes the hands shake
	SpawnProtection = 60, -- seconds without PvP after spawning, both ways
	TruceRange = 10, -- metres around active extraction points without PvP
})
