--!strict
-- The special crates: which map holds which. At the start of a run they take the place of some of its plain crates (Systems/MapCrates),
-- so a map needs no work for them. A map can also place one itself: a marker in Containers whose Type is one of these names.
-- What is in them stands in Containers, their shape in CrateRigs.
local TALL = 7 -- studs a crate with a high door needs above the floor

return table.freeze({
	Share = 0.55, -- of a map's plain crates
	Least = 2, -- of every kind on every map, whatever Maps says
	Most = { AirDrop = 2, GunSafe = 3, CryoCase = 4 } :: { [string]: number }, -- in one map
	Headroom = { GunSafe = TALL, ServerRack = TALL, DepositBoxes = 5.5, AirDrop = 60 } :: { [string]: number }, -- an air drop needs open sky
	-- How likely each one is on a map once the least of every kind stands, by the name of the block in Blocks. Maps that are not listed use Default.
	Maps = {
		Default = { WeaponCase = 1, GunSafe = 1, TraumaCase = 1, ServerRack = 1, DepositBoxes = 1, CashCart = 1, AirDrop = 1, CryoCase = 1, SmugglerTrunk = 1, ToolChest = 1 },
		ResidentialNorth = { SmugglerTrunk = 4, ToolChest = 3, TraumaCase = 2, CashCart = 1, GunSafe = 1, AirDrop = 1 },
		School = { ServerRack = 3, TraumaCase = 3, ToolChest = 2, SmugglerTrunk = 2, AirDrop = 1 },
		Station = { SmugglerTrunk = 4, CashCart = 3, DepositBoxes = 2, ToolChest = 2, ServerRack = 1, AirDrop = 1 },
		Market = { CashCart = 4, DepositBoxes = 2, SmugglerTrunk = 3, ToolChest = 2, WeaponCase = 1, AirDrop = 1 },
		Factory = { ToolChest = 4, ServerRack = 2, WeaponCase = 2, SmugglerTrunk = 1, CryoCase = 1, AirDrop = 1 },
		Sewers = { SmugglerTrunk = 4, WeaponCase = 2, CryoCase = 2, ToolChest = 2, TraumaCase = 1 },
		Hospital = { TraumaCase = 4, CryoCase = 4, ServerRack = 2, GunSafe = 1, CashCart = 1, AirDrop = 1 },
		Military = { WeaponCase = 4, GunSafe = 3, AirDrop = 2, TraumaCase = 2, ServerRack = 2, ToolChest = 1 },
	} :: { [string]: { [string]: number } },
})
