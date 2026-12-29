--!strict
-- Timings and global rules of a run. Distances from the design doc are in metres; the world is in studs.
local STUDS_PER_METER = 3.57

return table.freeze({
	StudsPerMeter = STUDS_PER_METER,
	MaxPlayers = 12,

	Tick = 0.25, -- seconds between simulation steps (radiation, anomalies, extraction)
	RunLength = 15 * 60, -- the clock starts with the first deployment, not when the block loads
	MinTimeToDeploy = 6 * 60, -- no late deployments once less than this is left
	ResetPause = 5,

	WalkSpeed = 14,
	SprintSpeed = 20,
	CrouchSpeed = 7,
	CrouchDrop = 1.2, -- studs the root part sinks while crouched
	OverweightSpeed = 0.8,
	-- MovementGuard: horizontal speed above SprintSpeed * this is pulled back.
	SpeedTolerance = 1.8,

	BaseCarryKg = 30,
	HardCapFactor = 1.5, -- above capacity you are slow; above capacity * this you cannot pick up more

	InteractDistance = 8,
	StashSlotsPerTab = 20,
	Bolts = 5,
	BoltRange = 60,

	RookieKit = { weapon = "BoltRifle", backpack = "BackpackSmall", radAway = 2, ammo = 20 },
	StartingRubles = 250,
})
