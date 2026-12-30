--!strict
-- The quests of the depot (rules in Logic/Quests). Daily quests pay rubles and change every day at 00:00 UTC.
-- Contracts are done once and pay guns and attachments. Rewards are real items: they can be sold, and lost in the Sector.
export type Goal = "search" | "kill" | "extract" | "haul"
export type Difficulty = "Easy" | "Medium" | "Hard" | "Elite"
export type Quest = {
	id: string,
	title: string,
	difficulty: Difficulty,
	goal: Goal, -- search containers, kill mutants, extract, carry loot out (rubles of value)
	mutant: string?, -- kill: only this kind
	target: number,
	rubles: number?,
	items: { { id: string, n: number } }?,
}

-- One of each list is offered per day, the same one for everybody.
local Daily: { { Quest } } = {
	{
		{ id = "d_search", title = "Rummage", difficulty = "Easy", goal = "search", target = 10, rubles = 100 },
		{ id = "d_kill", title = "Pest Control", difficulty = "Easy", goal = "kill", target = 5, rubles = 100 },
		{ id = "d_out", title = "In and Out", difficulty = "Easy", goal = "extract", target = 1, rubles = 100 },
	},
	{
		{ id = "d_haul", title = "Payload", difficulty = "Medium", goal = "haul", target = 500, rubles = 200 },
		{ id = "d_search2", title = "Turn It Over", difficulty = "Medium", goal = "search", target = 25, rubles = 200 },
		{ id = "d_kill2", title = "Thin the Herd", difficulty = "Medium", goal = "kill", target = 15, rubles = 200 },
	},
	{
		{ id = "d_ripper", title = "Ripper Hunt", difficulty = "Hard", goal = "kill", mutant = "Ripper", target = 5, rubles = 400 },
		{ id = "d_out3", title = "Three Trips", difficulty = "Hard", goal = "extract", target = 3, rubles = 400 },
		{ id = "d_haul2", title = "Heavy Bag", difficulty = "Hard", goal = "haul", target = 2000, rubles = 400 },
	},
}

local Contracts: { Quest } = {
	{ id = "c_first", title = "First Way Out", difficulty = "Easy", goal = "extract", target = 1, rubles = 200 },
	{ id = "c_search", title = "Scavenger", difficulty = "Easy", goal = "search", target = 10, items = { { id = "Flashlight", n = 1 } } },
	{ id = "c_kill", title = "Clear the Halls", difficulty = "Easy", goal = "kill", target = 10, items = { { id = "ServicePistol", n = 1 }, { id = "AmmoServicePistol", n = 24 } } },
	{ id = "c_blind", title = "Quiet Work", difficulty = "Medium", goal = "kill", mutant = "BlindOne", target = 20, items = { { id = "Brake", n = 1 } } },
	{ id = "c_search2", title = "Deep Pockets", difficulty = "Medium", goal = "search", target = 100, items = { { id = "VerticalGrip", n = 1 } } },
	{ id = "c_out", title = "Regular", difficulty = "Medium", goal = "extract", target = 5, items = { { id = "Revolver", n = 1 }, { id = "AmmoRevolver", n = 9 } } },
	{ id = "c_burrow", title = "Dig Them Out", difficulty = "Hard", goal = "kill", mutant = "Burrower", target = 10, items = { { id = "LongMagazine", n = 1 } } },
	{ id = "c_haul", title = "Big Haul", difficulty = "Hard", goal = "haul", target = 5000, items = { { id = "RedDot", n = 1 } } },
	{ id = "c_pack", title = "Pack Breaker", difficulty = "Hard", goal = "kill", mutant = "PackHunter", target = 40, items = { { id = "Carbine", n = 1 }, { id = "AmmoCarbine", n = 15 } } },
	{ id = "c_ripper", title = "Exterminator", difficulty = "Elite", goal = "kill", mutant = "Ripper", target = 30, items = { { id = "AssaultRifle", n = 1 }, { id = "AmmoAssaultRifle", n = 30 } } },
	{ id = "c_out2", title = "Veteran", difficulty = "Elite", goal = "extract", target = 30, items = { { id = "Shotgun", n = 1 }, { id = "AmmoShotgun", n = 18 } } },
	{ id = "c_haul2", title = "Sector Legend", difficulty = "Elite", goal = "haul", target = 30000, items = { { id = "LightMachineGun", n = 1 }, { id = "AmmoLightMachineGun", n = 60 } } },
}

return table.freeze({
	Daily = Daily,
	Contracts = Contracts,
	-- An extraction only counts if at least this many containers were searched in that run.
	SearchesForExtract = 3,
})
