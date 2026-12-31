--!strict
-- Everything that is sold, and every cosmetic. Nothing here makes anybody stronger in a fight.
-- `id` is the game pass or developer product id from Creator Hub. An id of 0 shows as "not for sale yet".
-- `robux` is only shown until the real price of the id can be read.
local Skins = require("./Skins")

export type Rarity = "Common" | "Rare" | "Legendary"
export type Kind = "skin" | "charm" | "outfit" | "emote" | "effect"
export type Cosmetic = {
	name: string,
	kind: Kind,
	rarity: Rarity,
	text: string,
	only: ("season" | "starter")?, -- not in crates and not sold for dust
}
export type Sale = { id: number, robux: number, name: string, text: string }
export type Product = Sale & { gives: { rubles: number?, insurance: number?, starter: boolean?, season: boolean?, crate: string? } }
export type Crate = { name: string, text: string, product: string, odds: { [string]: number } }

local Cosmetics: { [string]: Cosmetic } = {
	-- charms
	CharmBolt = { name = "Lucky Bolt", kind = "charm", rarity = "Common", text = "The bolt you never threw." },
	CharmTags = { name = "Dog Tags", kind = "charm", rarity = "Common", text = "Two stamped tags on a chain." },
	CharmDosimeter = { name = "Pocket Dosimeter", kind = "charm", rarity = "Rare", text = "A small yellow dosimeter." },
	CharmTooth = { name = "Mutant Tooth", kind = "charm", rarity = "Rare", text = "Proof you got close." },
	CharmCore = { name = "Reactor Core", kind = "charm", rarity = "Legendary", text = "A tiny caged core that glows green." },
	CharmIce = { name = "Frozen Vial", kind = "charm", rarity = "Rare", only = "season", text = "Season 1: a frozen Rad-Away vial." },
	CharmFirstOut = { name = "First-Out Tag", kind = "charm", rarity = "Rare", only = "starter", text = "Only in the Starter Pack." },
	-- squad outfits
	OutfitMedic = { name = "Field Medic", kind = "outfit", rarity = "Common", text = "White armbands and a red cross patch." },
	OutfitNight = { name = "Night Shift", kind = "outfit", rarity = "Rare", text = "Dark helmet cover and pack with blue reflective bands." },
	OutfitHazmat = { name = "Yellow Hazmat", kind = "outfit", rarity = "Rare", text = "Bright hazmat helmet cover, collar and tape." },
	OutfitLiquidator = { name = "Liquidator", kind = "outfit", rarity = "Legendary", text = "Lead apron and helmet of the clean-up crews." },
	OutfitWinter = { name = "Winter Stalker", kind = "outfit", rarity = "Legendary", only = "season", text = "Season 1: fur collar, white wraps and helmet cover." },
	-- emotes
	EmoteWave = { name = "Wave", kind = "emote", rarity = "Common", text = "A plain wave." },
	EmoteSalute = { name = "Salute", kind = "emote", rarity = "Common", text = "A sharp salute." },
	EmoteCounter = { name = "Check the Counter", kind = "emote", rarity = "Rare", text = "Tap the Geiger counter and listen." },
	EmoteMadeIt = { name = "Made It Out", kind = "emote", rarity = "Rare", text = "Both fists up." },
	EmoteWarm = { name = "Warm Hands", kind = "emote", rarity = "Common", only = "season", text = "Season 1: rub your hands against the cold." },
	-- extraction effects
	FxFlare = { name = "Signal Flare", kind = "effect", rarity = "Common", text = "A red flare and smoke where you leave." },
	FxDust = { name = "Rotor Wash", kind = "effect", rarity = "Rare", text = "A ring of dust and paper blown outwards." },
	FxGlow = { name = "Green Glow", kind = "effect", rarity = "Rare", text = "Glowing particles rise as you leave." },
	FxAnomaly = { name = "Anomaly Jump", kind = "effect", rarity = "Legendary", text = "You vanish in an electric burst." },
	FxWhiteout = { name = "Whiteout", kind = "effect", rarity = "Legendary", only = "season", text = "Season 1: a burst of snow." },
}

-- Weapon skins are listed in Config/Skins.
for key, skin in Skins do
	Cosmetics[key] = { name = skin.name, kind = "skin", rarity = skin.rarity, text = skin.text, only = skin.only }
end

-- Game passes: bought once.
local Passes: { [string]: Sale } = {
	Stash = { id = 2135333610, robux = 399, name = "Stash Expansion", text = "+2 stash tabs (40 more slots), for good." },
	Pouch = { id = 2135549115, robux = 249, name = "Secure Pouch +1", text = "One more secure pouch slot: a small item of up to 1 kg survives death. Works from level 1." },
}

-- Developer products. Their ids are all different.
local Products: { [string]: Product } = {
	Starter = { id = 3756460940, robux = 79, name = "Starter Pack", text = "Once only: Service Pistol, 60 rounds, 3 Rad-Away, Field Pack and the First-Out Tag charm.", gives = { starter = true } },
	Rubles1 = { id = 3756461138, robux = 49, name = "Small Ruble Pouch", text = "1,000 rubles.", gives = { rubles = 1000 } },
	Rubles2 = { id = 3756461247, robux = 129, name = "Ruble Pouch", text = "3,000 rubles.", gives = { rubles = 3000 } },
	Rubles3 = { id = 3756461387, robux = 299, name = "Big Ruble Pouch", text = "8,000 rubles.", gives = { rubles = 8000 } },
	Rubles4 = { id = 3756461541, robux = 699, name = "Ruble Sack", text = "20,000 rubles.", gives = { rubles = 20000 } },
	Insurance1 = { id = 3756461932, robux = 49, name = "Gear Insurance", text = "1 policy. Insures your best packed gun for one run.", gives = { insurance = 1 } },
	Insurance5 = { id = 3756462223, robux = 199, name = "Gear Insurance x5", text = "5 policies. At most 3 insured runs a day.", gives = { insurance = 5 } },
	CrateSupply = { id = 3756462799, robux = 49, name = "Supply Crate", text = "One look. Mostly common.", gives = { crate = "Supply" } },
	CrateMilitary = { id = 3756463250, robux = 99, name = "Military Crate", text = "One look. Better chances of rare.", gives = { crate = "Military" } },
	CrateBlackSite = { id = 3756463493, robux = 199, name = "Black Site Crate", text = "One look. Best chances of legendary.", gives = { crate = "BlackSite" } },
	SeasonPass = { id = 3756462600, robux = 499, name = "Season 1 Pass: Cold Start", text = "Unlocks the premium rewards of Season 1.", gives = { season = true } },
}

-- Crates are bought with Robux and only hold looks. `odds` is percent per rarity, together 100; inside a rarity every
-- look is equally likely. Every chance is shown before buying.
local Crates: { [string]: Crate } = {
	Supply = { name = "Supply Crate", text = "A dented green supply box.", product = "CrateSupply", odds = { Common = 80, Rare = 18, Legendary = 2 } },
	Military = { name = "Military Crate", text = "Steel, stencilled and latched.", product = "CrateMilitary", odds = { Common = 50, Rare = 40, Legendary = 10 } },
	BlackSite = { name = "Black Site Crate", text = "Sealed. Somebody did not want this opened.", product = "CrateBlackSite", odds = { Common = 20, Rare = 50, Legendary = 30 } },
}

return table.freeze({
	Cosmetics = Cosmetics,
	Passes = Passes,
	Products = Products,
	Crates = Crates,
	CrateOrder = { "Supply", "Military", "BlackSite" },
	Rarities = { "Common", "Rare", "Legendary" },
	-- Paid out in rubles when a crate holds a look the player already has.
	DuplicateRubles = { Common = 150, Rare = 500, Legendary = 1500 } :: { [string]: number },
	-- Looks are bought with rubles, at a price by rarity.
	CosmeticPrice = { Common = 800, Rare = 2000, Legendary = 5000 } :: { [string]: number },
	StashPassTabs = 2,
	PouchMaxKg = 1,
	InsurancePerDay = 3,
	InsuranceHeld = 20, -- a pack cannot be bought above this
	StarterItems = { { id = "ServicePistol", n = 1 }, { id = "AmmoServicePistol", n = 60 }, { id = "RadAway", n = 3 }, { id = "BackpackT1", n = 1 } },
	PrivateServerRobux = 100, -- per month, set in Creator Hub
})
