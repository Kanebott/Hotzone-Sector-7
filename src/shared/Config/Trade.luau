--!strict
-- Player to player trading at the two booths in the depot.
return table.freeze({
	MaxOffer = 8, -- stacks one side can put on the table
	Countdown = 5, -- seconds between both accepting and the swap
	Settle = 3, -- after an offer changed, seconds before anyone can accept
	Range = 7, -- studs from the own spot; further away leaves the trade
	-- Booths, from the middle of the hall's floor. Side A stands on the -Z side of the counter, side B on +Z.
	Booths = { Vector3.new(-55, 0, 36), Vector3.new(-37, 0, 36) },
	Side = 4.5, -- studs from the counter to a spot
})
