--!strict
-- The minimap pictures: every block straight from above, north (-Z) up, the middle of the block in the middle.
-- Rendered by assets/source/map/topview.py; ids.py fills in the numbers after the upload. 0 = not uploaded, the minimap stays plain.
export type Pictures = { top: number, under: number }

local Blocks: { [string]: Pictures } = {
	ResidentialNorth = { top = 75837723832802, under = 85854183041732 },
	Hospital = { top = 89727645047299, under = 130103689440727 },
	Factory = { top = 132640253640390, under = 76567153927781 },
	School = { top = 129158149164804, under = 114861143431570 },
	Station = { top = 88299493930348, under = 135305014972509 },
	Market = { top = 71061895231324, under = 109196077825013 },
	Military = { top = 100295543408307, under = 129384267524036 },
	Sewers = { top = 136621320787370, under = 88499189977167 },
}

return table.freeze({
	Blocks = Blocks,
	Side = 1550, -- studs from one edge of a picture to the other, SIDE in topview.py
	UnderBelow = -8, -- a body below this height is in the tunnels (floor -19); the swimming pool (-8) is not
})
