--!strict
return table.freeze({
	MaxLevel = 50,
	BaseXp = 100, -- level 1 -> 2
	XpGrowth = 40, -- extra per level
	ExtractionXp = 100,
	XpPerLootValue = 0.1,
	SecurePouchLevel = 5,
	CarryBonus = { level = 20, kg = 10 },
	PouchCategories = { valuable = true, artifact = true, blueprint = true },
})
