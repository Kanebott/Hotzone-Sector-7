--!strict
-- Where the tunnels of every block are entered from the street: the head of each stairs, in studs. Taken from the stairs in
-- assets/source/map (canal() in blockkit.py, STAIRS in block_sewers.py). Move them here when the stairs move there.
local function at(x: number, z: number): Vector3
	return Vector3.new(x, 0, z)
end

local WaysDown: { [string]: { Vector3 } } = {
	ResidentialNorth = { at(-88, 136), at(192, 264) },
	Hospital = { at(-60, -264), at(164, -136) },
	Factory = { at(-20, -44), at(512, 84) },
	School = { at(-20, -504), at(288, -376) },
	Station = { at(-250, 276), at(114, 404) },
	Market = { at(-230, 266), at(-6, 394) },
	Military = { at(-150, 336), at(74, 464) },
	Sewers = { at(392, 379), at(-140, 435), at(140, -435), at(-392, -211), at(-252, -407) },
}

return table.freeze(WaysDown)
