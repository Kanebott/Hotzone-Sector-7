--!strict
-- The minimap pictures: every block straight from above, north (-Z) up, the middle of the block in the middle.
-- Rendered by assets/source/map/topview.py; ids.py fills in the numbers after the upload. 0 = not uploaded, the minimap stays plain.
export type Pictures = { top: number, under: number }

local Blocks: { [string]: Pictures } = {
	ResidentialNorth = { top = 0, under = 0 },
	Hospital = { top = 0, under = 0 },
	Factory = { top = 0, under = 0 },
	School = { top = 0, under = 0 },
	Station = { top = 0, under = 0 },
	Market = { top = 0, under = 0 },
	Military = { top = 0, under = 0 },
	Sewers = { top = 0, under = 0 },
}

return table.freeze({
	Blocks = Blocks,
	Side = 1550, -- studs from one edge of a picture to the other, SIDE in topview.py
	UnderBelow = -8, -- a body below this height is in the tunnels (floor -19); the swimming pool (-8) is not
})
