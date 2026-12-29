--!strict
-- How dangerous a map is, 1 to 4, matching the four gates of the lobby. Blocks.luau says which map has which level.
-- Level 1 is the plain loot table from Zones; every level above it finds better things.
export type Danger = {
	name: string,
	luck: number, -- odds: Uncommon x luck, Rare x luck^2, Legendary x luck^3, before they are put back to 100 %
	valueBias: number, -- 0 = every item of a kind is equally likely; higher favours the ones that sell for more
	extraItem: number, -- chance that a container holds one item more
	artifact: number, -- chance that an anomaly holds an artifact
	mutants: number, -- times as many mutants as on the easiest maps
}

local Levels: { Danger } = {
	{ name = "Low to medium", luck = 1, valueBias = 0, extraItem = 0, artifact = 0.6, mutants = 1 },
	{ name = "Medium", luck = 1.12, valueBias = 0.4, extraItem = 0.05, artifact = 0.7, mutants = 1.15 },
	{ name = "High", luck = 1.45, valueBias = 1, extraItem = 0.65, artifact = 0.8, mutants = 1.3 },
	{ name = "High to very high", luck = 1.6, valueBias = 1.5, extraItem = 0.9, artifact = 0.9, mutants = 1.5 },
}

return table.freeze({ Levels = Levels })
