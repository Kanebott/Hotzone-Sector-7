--!strict
-- The season: seven weeks of quests with a free and a premium reward track. Rewards are fixed, never random,
-- and only looks or rubles. For the next season: new id, new start, new rewards.
export type Stat = "runs" | "extractions" | "kills" | "containers" | "loot" | "hotExtracts"
export type Quest = { key: string, stat: Stat, goal: number, text: string }
export type Reward = { cosmetic: string?, rubles: number? }

local Daily: { Quest } = {
	{ key = "d_run", stat = "runs", goal = 2, text = "Deploy 2 times" },
	{ key = "d_extract", stat = "extractions", goal = 1, text = "Extract once" },
	{ key = "d_kill", stat = "kills", goal = 4, text = "Kill 4 mutants" },
	{ key = "d_open", stat = "containers", goal = 8, text = "Open 8 containers" },
	{ key = "d_loot", stat = "loot", goal = 600, text = "Bring out loot worth 600 ₽" },
	{ key = "d_hot", stat = "hotExtracts", goal = 1, text = "Extract with 50 radiation or more" },
}
local Weekly: { Quest } = {
	{ key = "w_extract", stat = "extractions", goal = 6, text = "Extract 6 times" },
	{ key = "w_kill", stat = "kills", goal = 25, text = "Kill 25 mutants" },
	{ key = "w_open", stat = "containers", goal = 50, text = "Open 50 containers" },
	{ key = "w_loot", stat = "loot", goal = 5000, text = "Bring out loot worth 5,000 ₽" },
}

local Free: { [number]: Reward } = {
	[2] = { rubles = 100 },
	[5] = { rubles = 150 },
	[8] = { cosmetic = "EmoteWarm" },
	[11] = { rubles = 200 },
	[15] = { rubles = 300 },
}
local Premium: { [number]: Reward } = {
	[1] = { cosmetic = "CharmIce" },
	[3] = { rubles = 300 },
	[6] = { cosmetic = "FxWhiteout" },
	[9] = { rubles = 500 },
	[12] = { rubles = 600 },
	[15] = { cosmetic = "OutfitWinter" },
}

return table.freeze({
	Id = "S1",
	Name = "Cold Start",
	Starts = 1798416000, -- 28 December 2026, 00:00 UTC
	Weeks = 7,
	Tiers = 15,
	PointsPerTier = 300,
	ResetHours = 12, -- every quest that gives points starts over this often
	DailyCount = 3,
	DailyPoints = 40,
	WeeklyCount = 2,
	WeeklyPoints = 100,
	Daily = Daily,
	Weekly = Weekly,
	Free = Free,
	Premium = Premium,
})
