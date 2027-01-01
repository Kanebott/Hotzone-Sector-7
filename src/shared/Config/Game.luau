--!strict
-- Timings and global rules of a run. Distances from the design doc are in metres; the world is in studs.
local STUDS_PER_METER = 3.57

return table.freeze({
	StudsPerMeter = STUDS_PER_METER,
	MaxPlayers = 8, -- per raid; set the same as Server Size of the run place in Studio

	Tick = 0.25, -- seconds between simulation steps (radiation, anomalies, extraction)
	RunLength = 15 * 60, -- the clock starts with the first deployment, not when the block loads
	MinTimeToDeploy = 6 * 60, -- no late deployments once less than this is left
	ResetPause = 5,

	WalkSpeed = 14,
	SprintSpeed = 20,
	CrouchSpeed = 7,
	CrouchDrop = 1.2, -- studs the root part sinks while crouched
	OverweightSpeed = 0.8,
	AimSpeed = 0.65, -- share of the speed while aiming down the sights
	-- Hit by a player or a monster: slower for a moment, longer for a harder hit.
	Hurt = table.freeze({ Speed = 0.55, Least = 0.8, Most = 2.5, DamagePerSecond = 30 }),
	Stamina = table.freeze({
		SprintSeconds = 8, -- a full bar lasts this long
		RecoverSeconds = 10, -- from empty to full while standing
		WalkingShare = 0.6, -- how much of that while moving
		Pause = 0.8, -- seconds after a sprint before breath comes back
		ExhaustedPause = 2,
		BackAt = 0.3, -- exhausted until this much is back
	}),
	-- MovementGuard: horizontal speed above SprintSpeed * this is pulled back.
	SpeedTolerance = 1.8,

	BaseCarryKg = 30,
	LoadoutWeight = 0.5, -- share of its weight that gear taken into the raid counts for; pickups count in full
	HardCapFactor = 1.5, -- above capacity you are slow; above capacity * this you cannot pick up more

	PackLimits = { weapon = 2, armor = 1, mask = 1, headgear = 1, backpack = 1 } :: { [string]: number }, -- per run and category

	InteractDistance = 8,
	StashSlotsPerTab = 20,
	StashBonusSlots = 25, -- on top of the tabs: 65 slots for everybody (2 tabs + this)
	Bolts = 5,
	BoltRange = 60,

	RookieKit = { weapon = "BoltRifle", backpack = "BackpackSmall", radAway = 2, ammo = 20 },
	StartingRubles = 250,
})
