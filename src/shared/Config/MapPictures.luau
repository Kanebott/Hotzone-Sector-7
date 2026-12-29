--!strict
-- The minimap pictures: every block straight from above, north (-Z) up, the middle of the block in the middle.
-- Rendered by assets/source/map/topview.py; ids.py fills in the numbers after the upload. 0 = not uploaded, the minimap stays plain.
-- top, under: in colour. gray, underGray: the same pictures in grey. full: the angled picture of the full map.
-- A grey or full picture that is 0 is not uploaded yet: the game falls back to the colour picture seen from above.
export type Pictures = { top: number, under: number, gray: number, underGray: number, full: number }

local Blocks: { [string]: Pictures } = {
	ResidentialNorth = { top = 75837723832802, under = 85854183041732, gray = 0, underGray = 0, full = 0 },
	Hospital = { top = 89727645047299, under = 130103689440727, gray = 0, underGray = 0, full = 0 },
	Factory = { top = 132640253640390, under = 76567153927781, gray = 0, underGray = 0, full = 0 },
	School = { top = 129158149164804, under = 114861143431570, gray = 0, underGray = 0, full = 0 },
	Station = { top = 88299493930348, under = 135305014972509, gray = 0, underGray = 0, full = 0 },
	Market = { top = 71061895231324, under = 109196077825013, gray = 0, underGray = 0, full = 0 },
	Military = { top = 100295543408307, under = 129384267524036, gray = 0, underGray = 0, full = 0 },
	Sewers = { top = 136621320787370, under = 88499189977167, gray = 0, underGray = 0, full = 0 },
}

return table.freeze({
	Blocks = Blocks,
	Side = 1550, -- studs from one edge of a picture to the other, SIDE in topview.py
	-- The camera of the full-map pictures, mapshot.py. Pixels are those of a 1672 x 941 picture.
	Camera = {
		tilt = 34,
		distance = 2380,
		target = Vector3.new(0, 0, 60),
		focal = 58 / 36 * 1672,
		width = 1672,
		height = 941,
	},
	-- One picture with the five map icons side by side, white. 0: the map uses plain characters instead.
	Icons = 0,
	UnderBelow = -8, -- a body below this height is in the tunnels (floor -19); the swimming pool (-8) is not
})
