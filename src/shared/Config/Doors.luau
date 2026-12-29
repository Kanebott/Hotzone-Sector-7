--!strict
-- How doors move. How far they are heard is in Noise (DoorSlow, DoorFast).
return table.freeze({
	SlowSeconds = 2.4, -- as long as the creak in the sound file
	FastSeconds = 0.45,
	Swing = 100, -- degrees, when the door has no Swing of its own
	StartOpen = 0.4, -- share of the doors that already stand open
	BurstReach = 5, -- studs
})
