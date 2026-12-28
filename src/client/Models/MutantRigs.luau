--!strict
-- Mutant bodies as data: bones with a rest position, and rounded pieces hanging on them.
-- Sizes in studs, Z- is forward, Y 0 is the ground.
local v = Vector3.new
local rgb = Color3.fromRGB

export type Bone = { parent: string?, at: Vector3 }
export type Piece = {
	bone: string,
	size: Vector3,
	at: Vector3, -- from the bone
	color: Color3,
	turn: Vector3?, -- degrees
	shape: "Round" | "Spike"?,
	glow: boolean?,
}
export type Rig = { bones: { { name: string, bone: Bone } }, pieces: { Piece } }

local function bone(name: string, parent: string?, x: number, y: number, z: number)
	return { name = name, bone = { parent = parent, at = v(x, y, z) } }
end

-- Blind One: hunched, starved, arms down to the ground, no eyes, a split mouth and large ears.
local SKIN = rgb(150, 126, 112)
local SKIN_DARK = rgb(104, 82, 74)
local RAW = rgb(122, 48, 44)
local TOOTH = rgb(206, 196, 168)

local blindOne: Rig = {
	bones = {
		bone("hips", nil, 0, 2.7, 0.35),
		bone("chest", "hips", 0, 0.9, -0.45),
		bone("neck", "chest", 0, 0.75, -0.75),
		bone("jaw", "neck", 0, -0.2, -0.45),
		bone("armL", "chest", -0.95, 0.45, -0.35),
		bone("foreL", "armL", -0.15, -1.75, 0),
		bone("armR", "chest", 0.95, 0.45, -0.35),
		bone("foreR", "armR", 0.15, -1.75, 0),
		bone("legL", "hips", -0.42, -0.1, 0),
		bone("shinL", "legL", 0, -1.3, -0.25),
		bone("legR", "hips", 0.42, -0.1, 0),
		bone("shinR", "legR", 0, -1.3, -0.25),
	},
	pieces = {
		{ bone = "hips", size = v(1.15, 1, 0.95), at = v(0, 0, 0), color = SKIN_DARK },
		{ bone = "hips", size = v(0.95, 1.3, 0.8), at = v(0, 0.55, -0.2), color = SKIN, turn = v(-25, 0, 0) },
		{ bone = "chest", size = v(1.9, 1.5, 1.35), at = v(0, 0.2, -0.1), color = SKIN, turn = v(-30, 0, 0) },
		{ bone = "chest", size = v(1.3, 0.8, 1), at = v(0, 0.75, 0.05), color = SKIN_DARK, turn = v(-35, 0, 0) },
		{ bone = "chest", size = v(1.1, 0.14, 0.5), at = v(0, 0.1, -0.68), color = SKIN_DARK },
		{ bone = "chest", size = v(1, 0.14, 0.5), at = v(0, -0.15, -0.62), color = SKIN_DARK },
		{ bone = "chest", size = v(0.22, 0.45, 0.22), at = v(0, 0.95, 0.5), color = SKIN_DARK, shape = "Spike", turn = v(50, 0, 0) },
		{ bone = "chest", size = v(0.22, 0.45, 0.22), at = v(0, 0.55, 0.65), color = SKIN_DARK, shape = "Spike", turn = v(70, 0, 0) },
		{ bone = "neck", size = v(0.55, 0.6, 0.8), at = v(0, -0.05, 0.1), color = SKIN_DARK },
		{ bone = "neck", size = v(0.9, 0.85, 1.25), at = v(0, 0.15, -0.35), color = SKIN },
		{ bone = "neck", size = v(0.75, 0.2, 0.35), at = v(0, 0.3, -0.75), color = SKIN_DARK }, -- skin grown over the eyes
		{ bone = "neck", size = v(0.6, 0.28, 0.6), at = v(0, -0.08, -0.72), color = RAW },
		{ bone = "neck", size = v(0.12, 0.75, 0.5), at = v(-0.55, 0.3, -0.05), color = SKIN_DARK, turn = v(20, 0, 28) },
		{ bone = "neck", size = v(0.12, 0.75, 0.5), at = v(0.55, 0.3, -0.05), color = SKIN_DARK, turn = v(20, 0, -28) },
		{ bone = "jaw", size = v(0.6, 0.24, 0.75), at = v(0, -0.05, -0.2), color = SKIN },
		{ bone = "jaw", size = v(0.08, 0.22, 0.08), at = v(-0.18, 0.12, -0.48), color = TOOTH, shape = "Spike" },
		{ bone = "jaw", size = v(0.08, 0.22, 0.08), at = v(0.18, 0.12, -0.48), color = TOOTH, shape = "Spike" },
		{ bone = "armL", size = v(0.55, 2, 0.55), at = v(-0.05, -0.85, 0), color = SKIN },
		{ bone = "armR", size = v(0.55, 2, 0.55), at = v(0.05, -0.85, 0), color = SKIN },
		{ bone = "foreL", size = v(0.42, 1.8, 0.42), at = v(0, -0.75, -0.05), color = SKIN_DARK },
		{ bone = "foreR", size = v(0.42, 1.8, 0.42), at = v(0, -0.75, -0.05), color = SKIN_DARK },
		{ bone = "foreL", size = v(0.12, 0.6, 0.12), at = v(-0.12, -1.7, -0.15), color = TOOTH, shape = "Spike", turn = v(200, 0, 0) },
		{ bone = "foreL", size = v(0.12, 0.6, 0.12), at = v(0.12, -1.7, -0.15), color = TOOTH, shape = "Spike", turn = v(200, 0, 0) },
		{ bone = "foreR", size = v(0.12, 0.6, 0.12), at = v(-0.12, -1.7, -0.15), color = TOOTH, shape = "Spike", turn = v(200, 0, 0) },
		{ bone = "foreR", size = v(0.12, 0.6, 0.12), at = v(0.12, -1.7, -0.15), color = TOOTH, shape = "Spike", turn = v(200, 0, 0) },
		{ bone = "legL", size = v(0.6, 1.6, 0.65), at = v(0, -0.65, -0.12), color = SKIN, turn = v(10, 0, 0) },
		{ bone = "legR", size = v(0.6, 1.6, 0.65), at = v(0, -0.65, -0.12), color = SKIN, turn = v(10, 0, 0) },
		{ bone = "shinL", size = v(0.4, 1.4, 0.42), at = v(0, -0.6, 0.1), color = SKIN_DARK, turn = v(-10, 0, 0) },
		{ bone = "shinR", size = v(0.4, 1.4, 0.42), at = v(0, -0.6, 0.1), color = SKIN_DARK, turn = v(-10, 0, 0) },
		{ bone = "shinL", size = v(0.42, 0.24, 0.85), at = v(0, -1.18, -0.05), color = SKIN_DARK },
		{ bone = "shinR", size = v(0.42, 0.24, 0.85), at = v(0, -1.18, -0.05), color = SKIN_DARK },
	},
}

-- Burrower: a mole the size of a car, armoured back, digging claws, a ring of feelers around the mouth.
local HIDE = rgb(74, 62, 52)
local PLATE = rgb(98, 88, 74)
local BELLY = rgb(128, 98, 84)
local CLAW = rgb(186, 172, 138)

local burrower: Rig = {
	bones = {
		bone("body", nil, 0, 1.9, 0.4),
		bone("head", "body", 0, 0.1, -2),
		bone("jaw", "head", 0, -0.35, -0.5),
		bone("armL", "body", -1.35, -0.3, -1.3),
		bone("clawL", "armL", -0.75, -0.55, -0.5),
		bone("armR", "body", 1.35, -0.3, -1.3),
		bone("clawR", "armR", 0.75, -0.55, -0.5),
		bone("tail", "body", 0, -0.3, 2),
	},
	pieces = {
		{ bone = "body", size = v(3.2, 2.5, 4.6), at = v(0, 0, 0), color = HIDE },
		{ bone = "body", size = v(2.6, 1.6, 3.6), at = v(0, -0.6, -0.2), color = BELLY },
		{ bone = "body", size = v(3, 1.1, 1.5), at = v(0, 0.85, -1.1), color = PLATE, turn = v(-14, 0, 0) },
		{ bone = "body", size = v(3.1, 1.2, 1.6), at = v(0, 0.98, 0), color = PLATE },
		{ bone = "body", size = v(2.7, 1.1, 1.5), at = v(0, 0.78, 1.1), color = PLATE, turn = v(16, 0, 0) },
		{ bone = "body", size = v(0.4, 0.8, 0.4), at = v(-0.55, 1.6, -0.6), color = CLAW, shape = "Spike", turn = v(25, 0, 10) },
		{ bone = "body", size = v(0.4, 0.8, 0.4), at = v(0.55, 1.6, -0.6), color = CLAW, shape = "Spike", turn = v(25, 0, -10) },
		{ bone = "body", size = v(0.45, 0.9, 0.45), at = v(-0.6, 1.65, 0.4), color = CLAW, shape = "Spike", turn = v(35, 0, 10) },
		{ bone = "body", size = v(0.45, 0.9, 0.45), at = v(0.6, 1.65, 0.4), color = CLAW, shape = "Spike", turn = v(35, 0, -10) },
		{ bone = "head", size = v(1.9, 1.6, 2), at = v(0, 0, -0.1), color = HIDE },
		{ bone = "head", size = v(1.7, 0.8, 1.4), at = v(0, 0.55, 0), color = PLATE, turn = v(-12, 0, 0) },
		{ bone = "head", size = v(1, 0.9, 0.7), at = v(0, -0.05, -1), color = RAW },
		{ bone = "head", size = v(0.2, 0.2, 0.9), at = v(0, 0.4, -1.35), color = BELLY, turn = v(25, 0, 0) },
		{ bone = "head", size = v(0.2, 0.2, 0.9), at = v(-0.42, 0.18, -1.35), color = BELLY, turn = v(10, 25, 0) },
		{ bone = "head", size = v(0.2, 0.2, 0.9), at = v(0.42, 0.18, -1.35), color = BELLY, turn = v(10, -25, 0) },
		{ bone = "head", size = v(0.2, 0.2, 0.9), at = v(-0.32, -0.3, -1.35), color = BELLY, turn = v(-18, 18, 0) },
		{ bone = "head", size = v(0.2, 0.2, 0.9), at = v(0.32, -0.3, -1.35), color = BELLY, turn = v(-18, -18, 0) },
		{ bone = "jaw", size = v(1.2, 0.4, 1), at = v(0, -0.1, -0.15), color = HIDE },
		{ bone = "armL", size = v(1.5, 0.9, 1), at = v(-0.4, -0.25, -0.2), color = HIDE, turn = v(0, 0, 35) },
		{ bone = "armR", size = v(1.5, 0.9, 1), at = v(0.4, -0.25, -0.2), color = HIDE, turn = v(0, 0, -35) },
		{ bone = "clawL", size = v(1, 0.6, 1.2), at = v(0, -0.35, -0.2), color = HIDE },
		{ bone = "clawR", size = v(1, 0.6, 1.2), at = v(0, -0.35, -0.2), color = HIDE },
		{ bone = "clawL", size = v(0.24, 1.2, 0.24), at = v(-0.32, -0.5, -1.1), color = CLAW, shape = "Spike", turn = v(-105, 0, 0) },
		{ bone = "clawL", size = v(0.24, 1.4, 0.24), at = v(0, -0.5, -1.2), color = CLAW, shape = "Spike", turn = v(-105, 0, 0) },
		{ bone = "clawL", size = v(0.24, 1.2, 0.24), at = v(0.32, -0.5, -1.1), color = CLAW, shape = "Spike", turn = v(-105, 0, 0) },
		{ bone = "clawR", size = v(0.24, 1.2, 0.24), at = v(-0.32, -0.5, -1.1), color = CLAW, shape = "Spike", turn = v(-105, 0, 0) },
		{ bone = "clawR", size = v(0.24, 1.4, 0.24), at = v(0, -0.5, -1.2), color = CLAW, shape = "Spike", turn = v(-105, 0, 0) },
		{ bone = "clawR", size = v(0.24, 1.2, 0.24), at = v(0.32, -0.5, -1.1), color = CLAW, shape = "Spike", turn = v(-105, 0, 0) },
		{ bone = "tail", size = v(1.3, 1.1, 1.8), at = v(0, -0.1, 0.2), color = HIDE },
	},
}

-- Pack Hunter: wolf-like, high shoulders, patchy fur over raw skin, pale eyes that catch the light.
local FUR = rgb(70, 64, 58)
local FUR_DARK = rgb(44, 41, 39)
local BARE = rgb(134, 92, 82)

local function leg(side: string, x: number, front: boolean): { Piece }
	local upper, lower = (if front then "front" else "hind") .. side, (if front then "frontLow" else "hindLow") .. side
	local thick = if front then 0.5 else 0.62
	return {
		{ bone = upper, size = v(thick, 1.35, thick + 0.15), at = v(0, -0.45, 0), color = FUR },
		{ bone = lower, size = v(0.28, 1.15, 0.3), at = v(0, -0.5, 0), color = if x < 0 then BARE else FUR_DARK },
		{ bone = lower, size = v(0.36, 0.24, 0.55), at = v(0, -1.02, -0.12), color = FUR_DARK },
	}
end

local hunterPieces: { Piece } = {
	{ bone = "body", size = v(1.25, 1.45, 1.9), at = v(0, 0.1, -0.75), color = FUR },
	{ bone = "body", size = v(0.95, 1.05, 2), at = v(0, 0.02, 0.5), color = BARE },
	{ bone = "body", size = v(1.05, 1.1, 1.1), at = v(0, 0.05, 1.15), color = FUR },
	{ bone = "body", size = v(0.6, 0.7, 2.6), at = v(0, 0.5, 0), color = FUR_DARK },
	{ bone = "neck", size = v(0.85, 0.95, 1.3), at = v(0, 0.1, -0.3), color = FUR, turn = v(25, 0, 0) },
	{ bone = "head", size = v(0.78, 0.72, 0.95), at = v(0, 0, -0.15), color = FUR },
	{ bone = "head", size = v(0.42, 0.38, 0.95), at = v(0, -0.08, -0.78), color = BARE },
	{ bone = "head", size = v(0.2, 0.16, 0.18), at = v(0, 0.02, -1.24), color = FUR_DARK },
	{ bone = "head", size = v(0.13, 0.11, 0.1), at = v(-0.24, 0.13, -0.56), color = rgb(214, 222, 170), glow = true },
	{ bone = "head", size = v(0.13, 0.11, 0.1), at = v(0.24, 0.13, -0.56), color = rgb(214, 222, 170), glow = true },
	{ bone = "head", size = v(0.24, 0.6, 0.2), at = v(-0.26, 0.5, 0.1), color = FUR_DARK, shape = "Spike", turn = v(15, 0, 12) },
	{ bone = "head", size = v(0.24, 0.45, 0.2), at = v(0.26, 0.42, 0.1), color = FUR_DARK, shape = "Spike", turn = v(25, 0, -18) },
	{ bone = "head", size = v(0.07, 0.24, 0.07), at = v(-0.13, -0.32, -1.08), color = TOOTH, shape = "Spike", turn = v(180, 0, 0) },
	{ bone = "head", size = v(0.07, 0.24, 0.07), at = v(0.13, -0.32, -1.08), color = TOOTH, shape = "Spike", turn = v(180, 0, 0) },
	{ bone = "jaw", size = v(0.36, 0.18, 0.85), at = v(0, -0.05, -0.4), color = RAW },
	{ bone = "tail", size = v(0.3, 0.3, 1.5), at = v(0, 0, 0.6), color = FUR_DARK },
}
for index, z in { -1.3, -0.8, -0.3, 0.25, 0.8 } do
	table.insert(hunterPieces, {
		bone = "body",
		size = v(0.22, 0.75 - index * 0.06, 0.45),
		at = v(0, 0.98 - index * 0.04, z),
		color = FUR_DARK,
		shape = "Spike",
		turn = v(42, 0, 0),
	})
end
for _, group in { leg("L", -1, true), leg("R", 1, true), leg("L", -1, false), leg("R", 1, false) } do
	for _, piece in group do
		table.insert(hunterPieces, piece)
	end
end

local hunter: Rig = {
	bones = {
		bone("body", nil, 0, 2.3, 0),
		bone("neck", "body", 0, 0.4, -1.45),
		bone("head", "neck", 0, 0.35, -0.75),
		bone("jaw", "head", 0, -0.24, -0.4),
		bone("tail", "body", 0, 0.2, 1.6),
		bone("frontL", "body", -0.45, -0.25, -1),
		bone("frontLowL", "frontL", 0, -1, 0),
		bone("frontR", "body", 0.45, -0.25, -1),
		bone("frontLowR", "frontR", 0, -1, 0),
		bone("hindL", "body", -0.42, -0.2, 1.2),
		bone("hindLowL", "hindL", 0, -1.05, 0.1),
		bone("hindR", "body", 0.42, -0.2, 1.2),
		bone("hindLowR", "hindR", 0, -1.05, 0.1),
	},
	pieces = hunterPieces,
}

local Rigs: { [string]: Rig } = { BlindOne = blindOne, Burrower = burrower, PackHunter = hunter }
return Rigs
