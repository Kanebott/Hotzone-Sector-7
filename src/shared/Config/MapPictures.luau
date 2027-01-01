--!strict
-- The minimap pictures: every block straight from above, north (-Z) up, the middle of the block in the middle.
-- Rendered by assets/source/map/topview.py; ids.py fills in the numbers after the upload. 0 = not uploaded, the minimap stays plain.
-- top, under: in colour. gray, underGray: the same pictures in grey. full: the angled picture of the full map.
-- A grey or full picture that is 0 is not uploaded yet: the game falls back to the colour picture seen from above.
export type Pictures = { top: number, under: number, gray: number, underGray: number, full: number }

local Blocks: { [string]: Pictures } = {
	ResidentialNorth = { top = 76462329016397, under = 113836654602264, gray = 115276534068805, underGray = 79139689430468, full = 78707619279707 },
	Hospital = { top = 73028849770693, under = 86529417557944, gray = 82130995999486, underGray = 72140806243516, full = 71210323501600 },
	Factory = { top = 75276278303337, under = 76938344008438, gray = 133161257951607, underGray = 131692062868924, full = 126138701502856 },
	School = { top = 130131953330810, under = 135676875978689, gray = 74905402530023, underGray = 82073038191756, full = 118377824619701 },
	Station = { top = 96358284130604, under = 127550813884363, gray = 93536785462802, underGray = 78937747702545, full = 118960959041479 },
	Market = { top = 93575571024876, under = 79614908659689, gray = 105576702497485, underGray = 95338260016951, full = 90588828239272 },
	Military = { top = 91519041140986, under = 93434444725219, gray = 98057055779795, underGray = 84471237356872, full = 118273741920585 },
	Sewers = { top = 95075493191121, under = 116227329271893, gray = 75998653046561, underGray = 108262759869251, full = 113100859330421 },
}

Blocks.Training = Blocks.School -- the tutorial takes place there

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
	Icons = 134129653836899,
	UnderBelow = -8, -- a body below this height is in the tunnels (floor -19); the swimming pool (-8) is not
})
