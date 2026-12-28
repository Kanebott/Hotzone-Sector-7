--!strict
-- Radiation zones, body effects and the Geiger counter.
export type Level = "Green" | "Yellow" | "Red"
export type Zone = { rate: number, filterDrain: number, heat: number, loot: { [string]: number } }

local Zones: { [Level]: Zone } = {
	Green = {
		rate = 0.1, -- % radiation per second
		filterDrain = 1, -- filter seconds used per second
		heat = 0, -- how strongly the Geiger counter reacts
		loot = { Common = 70, Uncommon = 25, Rare = 5, Legendary = 0 },
	},
	Yellow = {
		rate = 0.5,
		filterDrain = 1,
		heat = 0.5,
		loot = { Common = 40, Uncommon = 40, Rare = 18, Legendary = 2 },
	},
	Red = {
		rate = 1.5,
		filterDrain = 3,
		heat = 1,
		loot = { Common = 15, Uncommon = 35, Rare = 40, Legendary = 10 },
	},
}

return table.freeze({
	Levels = Zones,
	Order = { "Green", "Yellow", "Red" } :: { Level },

	BlurAt = 50,
	SickAt = 75,
	SickSpeed = 0.9,
	LethalAt = 100,
	LethalDrain = 5, -- HP per second at 100 %

	-- Extracting above this starts the next runs with less max health until a Doctor's Kit is used.
	LastingSicknessAt = 80,
	LastingSicknessHealth = 0.8,

	GeigerRange = 40, -- metres, needle and click rate
	PingRange = 60, -- metres
	PingCooldown = 2,
	PingShowSeconds = 5,
})
