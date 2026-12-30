--!strict
-- Asset ids of the files in "UPLOAD TO ROBLOX/Sounds" (HZ_SFX_<name>.ogg). 0 = not uploaded yet: guns and Geiger use
-- Roblox's built-in sounds, the rest stays silent. What is inside each file is in SfxRegions.
local Ids: { [string]: number } = {
	Steps = 79176034451950,
	Body = 103335083069936,
	Doors = 81181922250068,
	Guns = 81687076343055,
	Monsters = 100372591668452,
	World = 96176194601634,
	Wind = 113693990748682,
	Fresh = 0, -- breath and searching without a mask; until it is uploaded the masked sounds are played brighter
}

return table.freeze({
	Ids = Ids, -- not frozen: the tests fill in numbers
	LoudestMetres = 24, -- a noise that carries this far plays at full volume
	HeardFactor = 1.25, -- players hear each other a little farther than mutants do

	-- Studs between two footfalls, and the speeds that separate the gaits of other players.
	Stride = { Crouch = 3.2, Walk = 5.2, Sprint = 6.6 },
	CrouchBelow = 9.5,
	SprintAbove = 16.1,

	BreathFrom = 0.45, -- share of the stamina that is gone when breathing becomes audible
	HeartbeatBelow = 0.35, -- share of health
})
