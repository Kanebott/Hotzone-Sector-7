--!strict
return table.freeze({
	HoldSeconds = 30,
	ActivePerRun = { min = 2, max = 3 },
	Kinds = {
		Truck = "Truck",
		Sewer = "Sewer Exit",
		Helipad = "Helipad",
		Metro = "Metro Shaft",
	},
})
