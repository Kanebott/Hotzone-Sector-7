--!strict
return table.freeze({
	HoldSeconds = 30,
	ActivePerRun = { min = 4, max = 4 }, -- every way out of a map is open; an unused helipad looks just like a used one
	-- Studs added to each side of the marker, so that everything that looks like the exit counts:
	-- the parked truck and its sign, the whole landing pad, the ladder and its board.
	Reach = { Truck = 24, Helipad = 8, Sewer = 10, Metro = 6 } :: { [string]: number },
	Kinds = {
		Truck = "Truck",
		Sewer = "Sewer Exit",
		Helipad = "Helipad",
		Metro = "Metro Shaft",
	},
})
