--!strict
-- The day and night of the sector. It runs on the server's clock, so everybody in a raid sees the same sky.
-- To test one of them, set the attribute "TimeOfDay" of Workspace to "Day" or "Night" (on the server, in Studio).
return table.freeze({
	CycleSeconds = 24 * 60, -- longer than a raid, so each raid starts somewhere else and most see it change
	-- { share of the cycle, ClockTime (may run past 24), darkness 0..1 }, in order, from 0 to 1.
	Keys = {
		{ 0.00, 7.5, 0 },
		{ 0.42, 17.4, 0 },
		{ 0.50, 20.0, 1 },
		{ 0.92, 29.0, 1 },
		{ 1.00, 31.5, 0 },
	},
	Forced = { Day = { 14, 0 }, Night = { 0.5, 1 } },
	DarkAt = 0.5, -- from this darkness on it counts as night: the night vision goggles switch on
	-- What Lighting is at full darkness. By day it is what the map set.
	Night = {
		Brightness = 1.1,
		Ambient = Color3.fromRGB(22, 24, 36),
		OutdoorAmbient = Color3.fromRGB(38, 44, 66),
		ColorShift_Top = Color3.fromRGB(110, 130, 190),
		EnvironmentDiffuseScale = 0.2,
		EnvironmentSpecularScale = 0.3,
	},
	Air = { Color = Color3.fromRGB(34, 40, 58), Decay = Color3.fromRGB(14, 17, 28), Glare = 0 },
})
