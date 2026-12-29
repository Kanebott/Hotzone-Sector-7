--!strict
-- Radiation zones, body effects and the Geiger counter.
export type Level = "Green" | "Yellow" | "Red"
export type Zone = { rate: number, filterDrain: number, heat: number, clicks: { rate: number, volume: number }, loot: { [string]: number } }

local Zones: { [Level]: Zone } = {
	Green = {
		rate = 0.1, -- % radiation per second
		filterDrain = 1, -- filter seconds used per second
		heat = 0, -- how strongly the needle of the Geiger counter reacts
		clicks = { rate = 0.3, volume = 0.05 }, -- per second
		loot = { Common = 70, Uncommon = 25, Rare = 5, Legendary = 0 },
	},
	Yellow = {
		rate = 0.5,
		filterDrain = 1,
		heat = 0.5,
		clicks = { rate = 4, volume = 0.12 },
		loot = { Common = 40, Uncommon = 40, Rare = 18, Legendary = 2 },
	},
	Red = {
		rate = 1.5,
		filterDrain = 3,
		heat = 1,
		clicks = { rate = 14, volume = 0.22 },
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

	GeigerRange = 40, -- metres, needle
	PingRange = 60, -- metres
	PingCooldown = 2,
	PingShowSeconds = 5,
})
