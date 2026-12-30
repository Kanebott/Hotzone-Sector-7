--!strict
-- How far things can be heard, in metres. Weapons have their own noise in Weapons.
-- The sounds a player hears should follow the same numbers.
return table.freeze({
	Sneak = 2,
	Walk = 9,
	Sprint = 20,
	StepEvery = 0.5,

	-- Searching: standing is fast and loud, crouched is slow and quiet.
	SearchLoud = 40,
	SearchQuiet = 4,
	SearchEvery = 1, -- seconds between two noises of one search
	QuietSearchTime = 1.6, -- a quiet search takes this much longer

	Stash = 12, -- the chest in the lobby
	DoorFast = 22,
	DoorSlow = 4,
	Ping = 20,
	Bolt = 25,
	Extraction = 45,
	ExtractionEvery = 4,

	-- The alert meter of a player, 0 to 1. A noise adds ((metres - AlertFrom) / AlertSpan) ^ 1.5. Full = a rush.
	AlertFrom = 10,
	AlertSpan = 70,
	AlertDecay = 0.05, -- per second
	RushCooldown = 35, -- seconds before the same player can be rushed again
	RushGrace = 15, -- seconds after deploying without a rush
	Nearby = 10, -- studs: a noise this close to a player counts as theirs
	Fade = 1, -- seconds a noise stays on the meter
})
