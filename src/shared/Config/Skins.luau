--!strict
-- Weapon skins. To add one, add an entry here: it then shows in the shop, can fall out of crates and can be put on at
-- the arsenal table, with nothing else to change. A skin only changes looks. Give it one or more of:
--   paint    colours for the plain stand-in parts, by the colour they have ("metal", "dark", "wood", "accent")
--   texture  a TextureID for the uploaded weapon meshes
--   surface  true: ReplicatedStorage.Skins.<key> is a SurfaceAppearance that is copied onto every weapon mesh
--            It stays out of the game until its pictures are uploaded (SkinArt, written by assets/source/skins/export.py),
--            so nobody can win a skin that shows nothing.
--   apply    a function that changes the parts in any other way (Models/WeaponParts.Placed)
local SkinArt = require("./SkinArt")

export type Skin = {
	name: string,
	rarity: "Common" | "Rare" | "Legendary",
	text: string,
	weapon: string?, -- the item id of the only gun it fits; nil: every weapon
	only: ("season" | "starter")?, -- not in crates and not sold
	paint: { metal: Color3?, dark: Color3?, wood: Color3?, accent: Color3? }?,
	texture: string?,
	surface: boolean?,
	apply: ((placed: { any }) -> ())?,
}

local Skins: { [string]: Skin } = {
	-- e.g. SkinWoodland = { name = "Woodland", rarity = "Common", text = "...", weapon = "AssaultRifle", texture = "rbxassetid://0" },
	-- AssaultRifle
	AR_Heirloom = { name = "Heirloom", rarity = "Legendary", text = "White porcelain, blue flowers and a gold rail. Grandmother would be furious.", weapon = "AssaultRifle", surface = true },
	AR_Ronin = { name = "Crimson Ronin", rarity = "Legendary", text = "Red lacquer, gold and a cord wrapped grip.", weapon = "AssaultRifle", surface = true },
	AR_Overdrive = { name = "Overdrive", rarity = "Rare", text = "Every colour at once, and all of them loud.", weapon = "AssaultRifle", surface = true },
	AR_Cherenkov = { name = "Cherenkov", rarity = "Rare", text = "The blue you only see under the water of a reactor.", weapon = "AssaultRifle", surface = true },
	AR_Unit07 = { name = "Unit 07", rarity = "Common", text = "Factory panels, factory numbers, no factory left.", weapon = "AssaultRifle", surface = true },
	-- LightMachineGun
	LMG_Leviathan = { name = "Leviathan", rarity = "Rare", text = "Something with too many arms has hold of it.", weapon = "LightMachineGun", surface = true },
	LMG_Warbird = { name = "Warbird", rarity = "Common", text = "Shark teeth and rivets off a plane that never came home.", weapon = "LightMachineGun", surface = true },
	LMG_Magma = { name = "Magma", rarity = "Legendary", text = "Black crust, and the heat still under it.", weapon = "LightMachineGun", surface = true },
	LMG_BigTop = { name = "Big Top", rarity = "Rare", text = "Step right up. Everybody gets a turn.", weapon = "LightMachineGun", surface = true },
	LMG_GoldenHoard = { name = "Golden Hoard", rarity = "Legendary", text = "Gold scrollwork from muzzle to stock.", weapon = "LightMachineGun", surface = true },
	-- BoltRifle
	BR_KoiPond = { name = "Koi Pond", rarity = "Legendary", text = "Two koi circling under quiet water.", weapon = "BoltRifle", surface = true },
	BR_Aurora = { name = "Aurora", rarity = "Rare", text = "Northern lights over a frozen treeline.", weapon = "BoltRifle", surface = true },
	BR_Wyrmgold = { name = "Wyrmgold", rarity = "Legendary", text = "Dragon scales, laid one at a time.", weapon = "BoltRifle", surface = true },
	BR_Frostbite = { name = "Frostbite", rarity = "Common", text = "Ice that does not melt in the hand.", weapon = "BoltRifle", surface = true },
	BR_Tsunami = { name = "Tsunami", rarity = "Rare", text = "The wave is already higher than you.", weapon = "BoltRifle", surface = true },
	-- Carbine
	CB_HuntersMoon = { name = "Hunter's Moon", rarity = "Rare", text = "A wolf, a pine ridge and a very bright night.", weapon = "Carbine", surface = true },
	CB_ProofSheet = { name = "Proof Sheet", rarity = "Common", text = "The printer's test copy. Final, final, version seven.", weapon = "Carbine", surface = true },
	CB_Viper = { name = "Viper", rarity = "Rare", text = "Green scales and a warning.", weapon = "Carbine", surface = true },
	CB_Tropic = { name = "Tropic", rarity = "Common", text = "Holiday colours for a place without holidays.", weapon = "Carbine", surface = true },
	CB_RoseWindow = { name = "Rose Window", rarity = "Legendary", text = "Stained glass saved from the church.", weapon = "Carbine", surface = true },
	-- Shotgun
	SG_HazardPay = { name = "Hazard Pay", rarity = "Common", text = "Yellow paint, black stripes, triple wages.", weapon = "Shotgun", surface = true },
	SG_Loudmouth = { name = "Loudmouth", rarity = "Rare", text = "Comic book bangs for a gun that needs none.", weapon = "Shotgun", surface = true },
	SG_Widowmaker = { name = "Widowmaker", rarity = "Rare", text = "Red lacquer under a black web.", weapon = "Shotgun", surface = true },
	SG_TigerEye = { name = "Tiger Eye", rarity = "Legendary", text = "Polished stone that looks back.", weapon = "Shotgun", surface = true },
	SG_DeepDive = { name = "Deep Dive", rarity = "Common", text = "Down where the fish bring their own light.", weapon = "Shotgun", surface = true },
	-- DoubleBarrel
	DB_RoyalHunt = { name = "Royal Hunt", rarity = "Legendary", text = "Engraved for a tsar, carried by a scavenger.", weapon = "DoubleBarrel", surface = true },
	DB_Marigold = { name = "Marigold", rarity = "Common", text = "Painted flowers and a cheerful skull.", weapon = "DoubleBarrel", surface = true },
	DB_Peacock = { name = "Peacock", rarity = "Rare", text = "Feathers fanned out along the stock.", weapon = "DoubleBarrel", surface = true },
	DB_HighNoon = { name = "High Noon", rarity = "Rare", text = "One rider, one sunset, two barrels.", weapon = "DoubleBarrel", surface = true },
	DB_BlueGem = { name = "Blue Gem", rarity = "Legendary", text = "Case hardened, and almost all of it came out blue.", weapon = "DoubleBarrel", surface = true },
	-- ServicePistol
	SP_Afterglow = { name = "Afterglow", rarity = "Rare", text = "Anodised from dusk blue to sunrise gold.", weapon = "ServicePistol", surface = true },
	SP_Motherboard = { name = "Motherboard", rarity = "Common", text = "Live traces. Do not get it wet.", weapon = "ServicePistol", surface = true },
	SP_RoyalFlush = { name = "Royal Flush", rarity = "Rare", text = "The best hand you will ever hold.", weapon = "ServicePistol", surface = true },
	SP_NineLives = { name = "Nine Lives", rarity = "Common", text = "Cats. Eight lives left, maybe.", weapon = "ServicePistol", surface = true },
	SP_DamascusRose = { name = "Damascus Rose", rarity = "Legendary", text = "Folded steel with roses climbing over it.", weapon = "ServicePistol", surface = true },
	-- Revolver
	RV_GoldRush = { name = "Gold Rush", rarity = "Legendary", text = "Nugget gold and a bone grip, stamped 1849.", weapon = "Revolver", surface = true },
	RV_Voodoo = { name = "Voodoo", rarity = "Rare", text = "Pins, bones and a grudge.", weapon = "Revolver", surface = true },
	RV_Turquoise = { name = "Turquoise", rarity = "Rare", text = "Desert stone set in silver.", weapon = "Revolver", surface = true },
	RV_LastBet = { name = "Last Bet", rarity = "Common", text = "Everything on red.", weapon = "Revolver", surface = true },
	RV_Midnight = { name = "Midnight Express", rarity = "Rare", text = "Navy lacquer and brass fans from a better age.", weapon = "Revolver", surface = true },
	-- MachinePistol
	MP_Vaporgrid = { name = "Vaporgrid", rarity = "Rare", text = "The sun never quite sets on the grid.", weapon = "MachinePistol", surface = true },
	MP_CandyPaint = { name = "Candy Paint", rarity = "Common", text = "Icing, sprinkles, and a sugar crash.", weapon = "MachinePistol", surface = true },
	MP_Honeycomb = { name = "Honeycomb", rarity = "Common", text = "Small, fast and full of stings.", weapon = "MachinePistol", surface = true },
	MP_Glitch = { name = "Glitch", rarity = "Rare", text = "No signal. It fires anyway.", weapon = "MachinePistol", surface = true },
	MP_ArcadeCarpet = { name = "Arcade Carpet", rarity = "Legendary", text = "It glows under the blacklight, like 1992.", weapon = "MachinePistol", surface = true },
	-- Knife
	KN_Nebula = { name = "Nebula", rarity = "Legendary", text = "A cold little piece of deep space.", weapon = "Knife", surface = true },
	KN_Watersteel = { name = "Watersteel", rarity = "Rare", text = "Folded a thousand times, wrapped in blue cord.", weapon = "Knife", surface = true },
	KN_MarbleBlaze = { name = "Marble Blaze", rarity = "Legendary", text = "Fire at the guard, ice at the tip.", weapon = "Knife", surface = true },
	KN_Goldfang = { name = "Goldfang", rarity = "Rare", text = "Tiger stripes in solid gold.", weapon = "Knife", surface = true },
	KN_UraniumGlass = { name = "Uranium Glass", rarity = "Common", text = "Pretty. Do not lick it.", weapon = "Knife", surface = true },
	-- Crowbar
	CR_CandyCane = { name = "Candy Cane", rarity = "Common", text = "Sweet, festive and one metre of steel.", weapon = "Crowbar", surface = true },
	CR_RuneIron = { name = "Rune Iron", rarity = "Legendary", text = "Old words that still burn blue.", weapon = "Crowbar", surface = true },
	CR_Rattlesnake = { name = "Rattlesnake", rarity = "Rare", text = "It has a rattle at the end. Listen for it.", weapon = "Crowbar", surface = true },
	CR_HeatBlue = { name = "Heat Blue", rarity = "Rare", text = "Steel taken through every colour of the fire.", weapon = "Crowbar", surface = true },
	CR_PixelQuest = { name = "Pixel Quest", rarity = "Common", text = "Hearts, coins, potions and one short sword.", weapon = "Crowbar", surface = true },
	-- Axe
	AX_HotRod = { name = "Hot Rod", rarity = "Rare", text = "Flames make it chop faster. Everybody knows that.", weapon = "Axe", surface = true },
	AX_Raven = { name = "Raven", rarity = "Legendary", text = "Black iron, silver knots, and the name of the owner's bird.", weapon = "Axe", surface = true },
	AX_Lumberjack = { name = "Lumberjack", rarity = "Common", text = "It is wearing its own flannel shirt.", weapon = "Axe", surface = true },
	AX_Geode = { name = "Geode", rarity = "Legendary", text = "Split the stone and there it was.", weapon = "Axe", surface = true },
	AX_Slime = { name = "Slime", rarity = "Rare", text = "It dripped. Then it looked at you.", weapon = "Axe", surface = true },
	-- MarksmanRifle
	MR_Firebird = { name = "Firebird", rarity = "Legendary", text = "Black lacquer, gold leaf and a bird that will not stay dead.", weapon = "MarksmanRifle", surface = true },
	MR_StarChart = { name = "Star Chart", rarity = "Legendary", text = "Every star it ever aimed past.", weapon = "MarksmanRifle", surface = true },
	MR_NightOwl = { name = "Night Owl", rarity = "Rare", text = "It heard you first.", weapon = "MarksmanRifle", surface = true },
	MR_Foxfire = { name = "Foxfire", rarity = "Rare", text = "Follow the blue lights. The foxes insist.", weapon = "MarksmanRifle", surface = true },
	MR_Bamboo = { name = "Bamboo", rarity = "Common", text = "Quiet grove, busy pandas.", weapon = "MarksmanRifle", surface = true },
	-- SniperRifle
	SR_Oni = { name = "Oni", rarity = "Legendary", text = "Red lacquer, gold clouds and a very bad temper.", weapon = "SniperRifle", surface = true },
	SR_Prism = { name = "Prism", rarity = "Legendary", text = "White light goes in. Everything else comes out.", weapon = "SniperRifle", surface = true },
	SR_NeonDistrict = { name = "Neon District", rarity = "Rare", text = "The ramen is still warm. The district is not.", weapon = "SniperRifle", surface = true },
	SR_Thermal = { name = "Thermal", rarity = "Rare", text = "Everyone glows if you know how to look.", weapon = "SniperRifle", surface = true },
	SR_Blueprint = { name = "Blueprint", rarity = "Common", text = "Revision C. Do not ask about A and B.", weapon = "SniperRifle", surface = true },
	-- HeavySniper
	HS_Pharaoh = { name = "Pharaoh", rarity = "Legendary", text = "Lapis, gold and a four thousand year old grudge.", weapon = "HeavySniper", surface = true },
	HS_EventHorizon = { name = "Event Horizon", rarity = "Legendary", text = "Nothing that crosses the line comes back.", weapon = "HeavySniper", surface = true },
	HS_FirstHunt = { name = "First Hunt", rarity = "Rare", text = "Same idea, bigger spear.", weapon = "HeavySniper", surface = true },
	HS_Thunderhead = { name = "Thunderhead", rarity = "Rare", text = "Count the seconds between the flash and the bang.", weapon = "HeavySniper", surface = true },
	HS_OldHull = { name = "Old Hull", rarity = "Common", text = "Cut from a ship that never left the harbour.", weapon = "HeavySniper", surface = true },
}

for key, skin in Skins do
	if skin.surface and not SkinArt[key] then
		Skins[key] = nil
	end
end

return table.freeze(Skins)
