--!strict
-- Charms and squad outfits, built from plain Parts: no uploads. The server hangs them on what everybody sees, the client on the
-- first person weapon. What exists, and what it is called, is in Config/Shop.
local Rigs = require("../Config/WeaponRigs")

export type Placed = { part: BasePart, at: CFrame }

local OUTFIT = "CosmeticOutfit"

local rgb = Color3.fromRGB
local v = Vector3.new
local M = Enum.Material
local BLOCK, BALL, TUBE = Enum.PartType.Block, Enum.PartType.Ball, Enum.PartType.Cylinder

local STEEL, DARK, BLACK, WHITE = rgb(150, 152, 150), rgb(48, 50, 51), rgb(22, 23, 24), rgb(222, 222, 214)
local RED, YELLOW, GLOW = rgb(178, 36, 32), rgb(214, 172, 36), rgb(92, 255, 96)

local Cosmetics = {}

local function make(shape: Enum.PartType, size: Vector3, color: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Name = "Cosmetic"
	part.Shape = shape
	part.Size = size
	part.Color = color
	part.Material = material
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Massless = true
	return part
end

local function turn(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

-- Charms --------------------------------------------------------------------------------------------------------

-- Where the chain is hooked in: on the left of the receiver just ahead of the right hand, or on the pommel.
local HOOKS: { [string]: Vector3 } = {
	AssaultRifle = v(-0.095, 0.15, -0.37),
	LightMachineGun = v(-0.13, 0.17, -0.36),
	BoltRifle = v(-0.085, 0.12, -0.37),
	Carbine = v(-0.085, 0.14, -0.37),
	Shotgun = v(-0.085, 0.13, -0.38),
	DoubleBarrel = v(-0.115, 0.12, -0.37),
	ServicePistol = v(-0.06, 0.06, -0.34),
	Revolver = v(-0.065, 0.09, -0.36),
	MachinePistol = v(-0.075, 0.1, -0.36),
	Submachine = v(-0.095, 0.12, -0.37),
	Whisper = v(-0.095, 0.15, -0.37),
	MarksmanRifle = v(-0.095, 0.15, -0.37),
	DrumShotgun = v(-0.11, 0.15, -0.37),
	HeavySniper = v(-0.12, 0.16, -0.37),
	Knife = v(0, -0.23, -0.02),
	Crowbar = v(-0.05, -0.6, 0),
	Axe = v(-0.06, -0.55, 0),
}
local LINK = 0.028 -- studs between two links

type Add = (shape: Enum.PartType, size: Vector3, at: CFrame, color: Color3, material: Enum.Material?) -> Part

-- A cylinder that stands upright.
local function rod(add: Add, wide: number, high: number, y: number, color: Color3, material: Enum.Material?): Part
	return add(TUBE, v(high, wide, wide), CFrame.new(0, y, 0) * turn(0, 0, 90), color, material)
end

-- A six-sided block, `wide` across the flats.
local function hex(add: Add, wide: number, high: number, y: number, color: Color3)
	for side = 0, 2 do
		add(BLOCK, v(wide, high, wide / math.sqrt(3)), CFrame.new(0, y, 0) * turn(0, side * 60, 0), color, M.Metal)
	end
end

-- Each one hangs down from its own origin.
local CHARMS: { [string]: (Add) -> () } = {
	CharmBolt = function(add)
		hex(add, 0.082, 0.034, -0.02, STEEL)
		rod(add, 0.044, 0.13, -0.1, STEEL, M.Metal)
		for thread = 0, 4 do
			add(TUBE, v(0.006, 0.052, 0.052), CFrame.new(0, -0.09 - thread * 0.0165, 0) * turn(0, 0, 84), DARK, M.Metal)
		end
		hex(add, 0.074, 0.028, -0.068, rgb(132, 104, 70))
		-- The strip of cloth that makes a thrown bolt easy to see.
		add(BLOCK, v(0.018, 0.09, 0.004), CFrame.new(0.03, -0.085, 0.028) * turn(8, 12, 16), WHITE, M.Fabric)
		add(BLOCK, v(0.018, 0.07, 0.004), CFrame.new(0.018, -0.08, 0.034) * turn(12, -10, -6), WHITE, M.Fabric)
	end,
	CharmTags = function(add)
		for index, lean in { -9, 11 } do
			local at = CFrame.new(-0.014 * (index - 1), 0, 0) * turn(lean, if index == 1 then 4 else -14, 0)
			local face = if index == 1 then STEEL else rgb(124, 126, 122)
			add(BLOCK, v(0.007, 0.105, 0.074), at * CFrame.new(0, -0.085, 0), face, M.Metal)
			for _, y in { -0.0325, -0.1375 } do
				add(TUBE, v(0.007, 0.074, 0.074), at * CFrame.new(0, y, 0), face, M.Metal)
			end
			add(TUBE, v(0.009, 0.014, 0.014), at * CFrame.new(0, -0.012, 0), BLACK, M.Metal)
			for line = 0, 3 do -- the stamped lines
				add(BLOCK, v(0.0095, 0.006, 0.05 - 0.012 * (line % 2)), at * CFrame.new(0, -0.055 - line * 0.02, 0), DARK, M.Metal)
			end
		end
	end,
	CharmDosimeter = function(add)
		add(BLOCK, v(0.05, 0.15, 0.09), CFrame.new(0, -0.095, 0), YELLOW, M.SmoothPlastic)
		add(BLOCK, v(0.054, 0.016, 0.094), CFrame.new(0, -0.024, 0), BLACK, M.SmoothPlastic)
		add(BLOCK, v(0.054, 0.016, 0.094), CFrame.new(0, -0.166, 0), BLACK, M.SmoothPlastic)
		add(BLOCK, v(0.054, 0.046, 0.066), CFrame.new(0, -0.066, 0), rgb(196, 204, 176), M.SmoothPlastic)
		add(BLOCK, v(0.057, 0.034, 0.005), CFrame.new(0, -0.066, 0.006) * turn(-38, 0, 0), RED, M.SmoothPlastic) -- the needle
		add(TUBE, v(0.058, 0.03, 0.03), CFrame.new(0, -0.125, -0.02), BLACK, M.SmoothPlastic)
		add(TUBE, v(0.058, 0.014, 0.014), CFrame.new(0, -0.125, 0.024), rgb(255, 84, 60), M.Neon)
	end,
	CharmTooth = function(add)
		rod(add, 0.05, 0.03, -0.012, rgb(112, 84, 48), M.Metal)
		local at = CFrame.new(0, -0.03, 0)
		for index = 0, 8 do -- a bent, tapering fang
			local wide = 0.066 * (1 - (index / 9) ^ 1.3)
			add(TUBE, v(0.03, wide, wide), at * CFrame.new(0, -0.012, 0) * turn(0, 0, 90), rgb(214, 200, 168):Lerp(rgb(238, 232, 212), index / 8), M.SmoothPlastic)
			at *= CFrame.new(0, -0.0185, 0) * turn(-7, 0, 0)
		end
		add(TUBE, v(0.007, 0.07, 0.07), CFrame.new(0, -0.05, 0.001) * turn(-6, 0, 78), rgb(96, 26, 20), M.SmoothPlastic)
	end,
	CharmCore = function(add)
		for _, y in { -0.014, -0.166 } do
			rod(add, 0.112, 0.02, y, DARK, M.Metal)
			rod(add, 0.07, 0.034, y, STEEL, M.Metal)
		end
		for bar = 0, 5 do
			add(BLOCK, v(0.01, 0.15, 0.01), turn(0, bar * 60, 0) * CFrame.new(0.047, -0.09, 0), DARK, M.Metal)
		end
		add(BALL, v(0.074, 0.074, 0.074), CFrame.new(0, -0.09, 0), GLOW, M.Neon)
		rod(add, 0.03, 0.13, -0.09, rgb(190, 255, 180), M.Neon)
		local light = Instance.new("PointLight")
		light.Color = GLOW
		light.Range = 2.5
		light.Brightness = 0.8
		light.Parent = add(BALL, v(0.082, 0.082, 0.082), CFrame.new(0, -0.09, 0), GLOW, M.ForceField)
	end,
	CharmIce = function(add)
		rod(add, 0.05, 0.03, -0.014, rgb(120, 126, 130), M.Metal)
		rod(add, 0.034, 0.02, -0.036, rgb(196, 224, 236), M.Glass)
		rod(add, 0.066, 0.11, -0.095, rgb(180, 224, 244), M.Glass).Transparency = 0.45
		rod(add, 0.05, 0.07, -0.108, rgb(96, 206, 236), M.Neon).Transparency = 0.25
		rod(add, 0.069, 0.03, -0.09, WHITE, M.SmoothPlastic)
		for shard = 0, 5 do -- ice that has grown round the bottom
			local size = 0.024 + 0.008 * (shard % 3)
			add(BLOCK, v(size, size * 1.9, size), turn(0, shard * 61, 0) * CFrame.new(0.032, -0.145 + 0.01 * (shard % 2), 0) * turn(18, shard * 40, 26), rgb(206, 238, 250), M.Ice)
		end
	end,
	CharmFirstOut = function(add)
		add(BLOCK, v(0.012, 0.13, 0.082), CFrame.new(0, -0.09, 0), rgb(214, 88, 28), M.SmoothPlastic)
		add(BLOCK, v(0.012, 0.058, 0.058), CFrame.new(0, -0.025, 0) * turn(45, 0, 0), rgb(214, 88, 28), M.SmoothPlastic)
		add(TUBE, v(0.015, 0.02, 0.02), CFrame.new(0, -0.02, 0), STEEL, M.Metal)
		add(BLOCK, v(0.0145, 0.026, 0.083), CFrame.new(0, -0.14, 0), WHITE, M.SmoothPlastic)
		-- An arrow that points out of the sector.
		add(BLOCK, v(0.015, 0.045, 0.014), CFrame.new(0, -0.097, 0), WHITE, M.SmoothPlastic)
		for _, side in { -1, 1 } do
			add(BLOCK, v(0.015, 0.038, 0.013), CFrame.new(0, -0.074, 0.011 * side) * turn(-45 * side, 0, 0), WHITE, M.SmoothPlastic)
		end
	end,
}

-- The parts of a charm on its chain, placed round the grip of the weapon like the parts of WeaponParts.build.
function Cosmetics.charm(key: string, weaponId: string): { Placed }
	local list: { Placed } = {}
	local build, rig = CHARMS[key], Rigs[weaponId]
	if not build or not rig then
		return list
	end
	local hook = CFrame.new(HOOKS[weaponId] or (if rig.grip == "Fist" then v(0, -0.25, 0) else v(-0.09, 0.1, -0.36)))
	local origin = hook
	local function add(shape: Enum.PartType, size: Vector3, at: CFrame, color: Color3, material: Enum.Material?): Part
		local part = make(shape, size, color, material or M.SmoothPlastic)
		table.insert(list, { part = part :: BasePart, at = origin * at })
		return part
	end
	add(TUBE, v(0.03, 0.03, 0.03), CFrame.new(0.006, 0, 0), DARK, M.Metal)
	for link = 1, 3 do
		add(BLOCK, v(0.007, 0.034, 0.018), CFrame.new(-0.014, 0.006 - link * LINK, 0) * turn(0, if link % 2 == 0 then 90 else 0, 0), STEEL, M.Metal)
	end
	origin = hook * CFrame.new(-0.03, -3 * LINK - 0.006, 0) -- away from the gun, so that thick charms do not sink into it
	build(add)
	return list
end

-- Outfits -------------------------------------------------------------------------------------------------------

-- The sizes of the limbs these pieces were fitted to; on another body they grow and shrink with the limb.
local FITTED: { [string]: Vector3 } = {
	Head = v(0.915, 1.276, 0.992),
	UpperTorso = v(1.685, 1.626, 1.397),
	LowerTorso = v(1.827, 0.989, 1.159),
	LeftUpperArm = v(0.867, 1.238, 0.799),
	RightUpperArm = v(0.911, 1.21, 0.623),
	LeftLowerArm = v(0.569, 0.765, 0.63),
	RightLowerArm = v(0.501, 0.765, 0.567),
	LeftUpperLeg = v(0.923, 1.359, 0.874),
	RightUpperLeg = v(0.936, 1.314, 0.88),
	LeftLowerLeg = v(0.624, 0.881, 0.789),
	RightLowerLeg = v(0.721, 0.836, 0.801),
}
-- Where a band goes round a limb: the middle, and half the width and depth there.
type Ring = { limb: string, at: CFrame, x: number, z: number }
local RINGS: { [string]: Ring } = {
	LeftArm = { limb = "LeftUpperArm", at = CFrame.new(-0.13, -0.17, -0.02) * turn(0, 0, -15), x = 0.29, z = 0.31 },
	RightArm = { limb = "RightUpperArm", at = CFrame.new(0.14, -0.17, -0.02) * turn(0, 0, 15), x = 0.32, z = 0.31 },
	LeftWrist = { limb = "LeftLowerArm", at = CFrame.new(-0.05, -0.27, -0.07) * turn(-12, 0, -8), x = 0.24, z = 0.255 },
	RightWrist = { limb = "RightLowerArm", at = CFrame.new(0.05, -0.27, -0.07) * turn(-12, 0, 8), x = 0.215, z = 0.235 },
	LeftThigh = { limb = "LeftUpperLeg", at = CFrame.new(-0.05, -0.2, -0.05), x = 0.4, z = 0.38 },
	RightThigh = { limb = "RightUpperLeg", at = CFrame.new(0.05, -0.2, -0.05), x = 0.4, z = 0.38 },
	LeftShin = { limb = "LeftLowerLeg", at = CFrame.new(-0.03, -0.17, 0.09), x = 0.3, z = 0.315 },
	RightShin = { limb = "RightLowerLeg", at = CFrame.new(0.03, -0.17, 0.05), x = 0.3, z = 0.315 },
	Neck = { limb = "UpperTorso", at = CFrame.new(-0.01, 0.76, -0.1) * turn(-8, 0, 0), x = 0.56, z = 0.56 },
	Waist = { limb = "LowerTorso", at = CFrame.new(0, 0.12, -0.03), x = 0.93, z = 0.57 },
	Hood = { limb = "Head", at = CFrame.new(0, -0.02, -0.01), x = 0.52, z = 0.55 },
}
local LEFT_RIGHT = { "Left", "Right" }

type Dress = {
	add: (limb: string, shape: Enum.PartType, size: Vector3, at: CFrame, color: Color3, material: Enum.Material?) -> (),
	-- A band of plates. `lift` moves it along the limb, `open` leaves that many degrees free on each side of the front.
	band: (ring: string, high: number, color: Color3, material: Enum.Material?, lift: number?, grow: number?, open: number?, lean: number?) -> (),
}


local function cross(dress: Dress, limb: string, at: CFrame, size: number)
	dress.add(limb, BLOCK, v(size, size / 3, 0.03), at, RED, M.Fabric)
	dress.add(limb, BLOCK, v(size / 3, size, 0.03), at, RED, M.Fabric)
end

-- A hood that leaves the face free, with an edge round the opening.
local function hood(dress: Dress, color: Color3, edge: Color3, material: Enum.Material)
	for row = 0, 3 do -- narrower towards the neck
		dress.band("Hood", 0.24, color, material, -0.42 + row * 0.21, -0.03 * math.max(0, 2 - row), 46)
	end
	for index = 0, 8 do
		local wide = 1.09 * math.sqrt(1 - (index / 8.25) ^ 2)
		dress.add("Head", TUBE, v(0.055, wide, wide), CFrame.new(0, 0.33 + index * 0.044, -0.03) * turn(0, 0, 90), color, material)
	end
	for _, side in { -1, 1 } do
		dress.add("Head", BLOCK, v(0.06, 0.74, 0.07), CFrame.new(0.37 * side, -0.06, -0.41) * turn(0, 42 * side, 0), edge, material)
		dress.add("Head", BLOCK, v(0.27, 0.07, 0.07), CFrame.new(0.27 * side, 0.32, -0.49) * turn(0, -28 * side, 0), edge, material)
	end
	dress.add("Head", BLOCK, v(0.32, 0.07, 0.07), CFrame.new(0, 0.32, -0.55), edge, material)
	dress.band("Neck", 0.24, color, material, 0.02, 0.02)
end

local OUTFITS: { [string]: (Dress) -> () } = {
	OutfitMedic = function(dress)
		for _, side in LEFT_RIGHT do
			local ring = RINGS[side .. "Arm"]
			local out = if side == "Left" then -1 else 1
			dress.band(side .. "Arm", 0.3, WHITE, M.Fabric)
			cross(dress, ring.limb, ring.at * CFrame.new((ring.x + 0.025) * out, 0, 0) * turn(0, 90, 0), 0.2)
		end
		dress.band("Hood", 0.13, WHITE, M.Fabric, 0.3, -0.045)
		cross(dress, "Head", CFrame.new(0, 0.28, -0.53), 0.11)
		-- Patches on the chest and on the back, and a bag on the hip.
		dress.add("UpperTorso", BLOCK, v(0.36, 0.36, 0.05), CFrame.new(0.38, 0.22, -0.63), WHITE, M.Fabric)
		cross(dress, "UpperTorso", CFrame.new(0.38, 0.22, -0.655), 0.26)
		dress.add("UpperTorso", BLOCK, v(0.72, 0.62, 0.05), CFrame.new(0, 0.22, 0.375), WHITE, M.Fabric)
		cross(dress, "UpperTorso", CFrame.new(0, 0.22, 0.4), 0.46)
		dress.add("LowerTorso", BLOCK, v(0.2, 0.42, 0.48), CFrame.new(0.98, -0.12, 0.02), WHITE, M.Fabric)
		dress.add("LowerTorso", BLOCK, v(0.215, 0.13, 0.5), CFrame.new(0.98, 0.05, 0.02), rgb(196, 194, 184), M.Fabric)
		cross(dress, "LowerTorso", CFrame.new(1.085, -0.15, 0.02) * turn(0, 90, 0), 0.18)
	end,
	OutfitNight = function(dress)
		local cloth, blue = rgb(24, 27, 34), rgb(64, 132, 214)
		hood(dress, cloth, rgb(38, 42, 52), M.Fabric)
		dress.add("Head", BLOCK, v(0.32, 0.025, 0.02), CFrame.new(0, 0.32, -0.585), blue, M.Neon)
		for _, name in { "Arm", "Wrist", "Thigh", "Shin" } do
			for _, side in LEFT_RIGHT do
				dress.band(side .. name, 0.2, cloth, M.Fabric)
				dress.band(side .. name, 0.055, blue, M.Neon, 0, 0.012)
			end
		end
		dress.band("Waist", 0.14, cloth, M.Fabric)
		-- A dark harness with a stripe on each strap.
		for _, x in { -0.4, 0.4 } do
			for _, z in { -0.68, 0.375 } do
				dress.add("UpperTorso", BLOCK, v(0.17, 1.15, 0.05), CFrame.new(x, 0.05, z), cloth, M.Fabric)
				dress.add("UpperTorso", BLOCK, v(0.05, 1.05, 0.06), CFrame.new(x, 0.05, z + 0.005 * math.sign(z)), blue, M.Neon)
			end
		end
	end,
	OutfitHazmat = function(dress)
		hood(dress, YELLOW, BLACK, M.SmoothPlastic)
		for _, name in { "Arm", "Wrist", "Thigh", "Shin" } do
			for _, side in LEFT_RIGHT do
				dress.band(side .. name, 0.17, YELLOW, M.SmoothPlastic)
				dress.band(side .. name, 0.05, BLACK, M.SmoothPlastic, 0, 0.01)
			end
		end
		dress.band("Waist", 0.15, YELLOW, M.SmoothPlastic)
		-- The radiation sign on the back.
		local back = CFrame.new(0, 0.2, 0.38)
		dress.add("UpperTorso", BLOCK, v(0.78, 0.74, 0.05), back, YELLOW, M.SmoothPlastic)
		for blade = 0, 2 do
			for part = 0, 1 do
				dress.add("UpperTorso", BLOCK, v(0.11 + 0.1 * part, 0.12, 0.02), back * CFrame.new(0, 0, 0.026) * turn(0, 0, blade * 120) * CFrame.new(0, 0.14 + 0.1 * part, 0), BLACK, M.SmoothPlastic)
			end
		end
		dress.add("UpperTorso", TUBE, v(0.024, 0.13, 0.13), back * CFrame.new(0, 0, 0.026) * turn(0, 90, 0), BLACK, M.SmoothPlastic)
	end,
	OutfitLiquidator = function(dress)
		local lead, seam, strap = rgb(92, 97, 100), rgb(66, 70, 73), rgb(64, 48, 34)
		-- Overlapping lead sheets over the chest, the belly and each thigh, so that the legs can still move.
		for row, y in { 0.34, -0.02, -0.38 } do
			local z = -0.7 - 0.008 * row
			dress.add("UpperTorso", BLOCK, v(0.86, 0.4, 0.06), CFrame.new(0, y, z) * turn(-3, 0, 0), lead, M.Metal)
			dress.add("UpperTorso", BLOCK, v(0.88, 0.035, 0.07), CFrame.new(0, y - 0.18, z), seam, M.Metal)
			for _, side in { -1, 1 } do
				dress.add("UpperTorso", BLOCK, v(0.34, 0.39, 0.06), CFrame.new(0.57 * side, y, z + 0.09) * turn(-3, -34 * side, 0), lead, M.Metal)
				dress.add("UpperTorso", TUBE, v(0.02, 0.06, 0.06), CFrame.new(0.37 * side, y + 0.12, z - 0.03) * turn(0, 90, 0), seam, M.Metal)
			end
		end
		dress.add("UpperTorso", BLOCK, v(0.62, 0.2, 0.06), CFrame.new(0, 0.6, -0.69), lead, M.Metal)
		dress.add("LowerTorso", BLOCK, v(1.02, 0.8, 0.06), CFrame.new(0, 0.02, -0.63), lead, M.Metal)
		dress.add("LowerTorso", BLOCK, v(1.06, 0.12, 0.05), CFrame.new(0, 0.12, -0.67), strap, M.Fabric)
		dress.add("LowerTorso", BLOCK, v(0.17, 0.17, 0.04), CFrame.new(0, 0.12, -0.7), STEEL, M.Metal)
		for _, side in { -1, 1 } do
			dress.add("LowerTorso", BLOCK, v(0.36, 0.8, 0.06), CFrame.new(0.66 * side, 0.02, -0.53) * turn(0, -36 * side, 0), lead, M.Metal)
			dress.add("UpperTorso", BLOCK, v(0.17, 0.05, 0.98), CFrame.new(0.6 * side, 0.53, -0.15) * turn(0, 0, -28 * side), strap, M.Fabric)
			dress.add("UpperTorso", BLOCK, v(0.13, 1.25, 0.05), CFrame.new(0, 0.02, 0.4) * turn(0, 0, 38 * side), strap, M.Fabric)
		end
		for _, side in LEFT_RIGHT do
			local out = if side == "Left" then -1 else 1
			dress.add(side .. "UpperLeg", BLOCK, v(0.62, 0.72, 0.06), CFrame.new(0.03 * out, 0.02, -0.47) * turn(4, 0, 0), lead, M.Metal)
			dress.add(side .. "UpperLeg", BLOCK, v(0.63, 0.05, 0.07), CFrame.new(0.03 * out, -0.3, -0.45) * turn(4, 0, 0), seam, M.Metal)
			dress.band(side .. "Wrist", 0.26, strap, M.Fabric)
		end
		dress.band("Waist", 0.12, strap, M.Fabric)
		-- A steel helmet with a brim and a lamp.
		for index = 0, 9 do
			local wide = 1.13 * math.sqrt(1 - (index / 9.25) ^ 2)
			dress.add("Head", TUBE, v(0.055, wide, wide), CFrame.new(0, 0.29 + index * 0.044, -0.01) * turn(0, 0, 90), rgb(196, 194, 184), M.Metal)
		end
		dress.add("Head", TUBE, v(0.04, 1.3, 1.3), CFrame.new(0, 0.27, -0.03) * turn(0, 0, 90), rgb(172, 170, 160), M.Metal)
		dress.add("Head", TUBE, v(0.05, 1.145, 1.145), CFrame.new(0, 0.33, -0.01) * turn(0, 0, 90), RED, M.SmoothPlastic)
		dress.add("Head", TUBE, v(0.12, 0.2, 0.2), CFrame.new(0, 0.44, -0.58) * turn(0, 90, 0), BLACK, M.SmoothPlastic)
		dress.add("Head", TUBE, v(0.13, 0.15, 0.15), CFrame.new(0, 0.44, -0.585) * turn(0, 90, 0), rgb(255, 240, 200), M.Neon)
	end,
	OutfitWinter = function(dress)
		local cloth, fur = rgb(206, 212, 216), { rgb(168, 154, 134), rgb(196, 184, 164), rgb(146, 130, 110) }
		hood(dress, cloth, rgb(176, 184, 190), M.Fabric)
		local function tuft(limb: string, at: CFrame, index: number)
			local size = 0.14 + 0.035 * (index * 7 % 3)
			dress.add(limb, BLOCK, v(size, size, size), at * turn(index * 47, index * 83, index * 29), fur[index % 3 + 1], M.Fabric)
		end
		local neck = RINGS.Neck
		for index = 1, 34 do
			local angle = 2 * math.pi * index / 17 -- twice round
			tuft("UpperTorso", neck.at * CFrame.new(math.sin(angle) * (neck.x + 0.05), if index > 17 then 0.13 else 0, math.cos(angle) * (neck.z + 0.04)), index)
		end
		for _, name in { "Wrist", "Shin" } do
			for _, side in LEFT_RIGHT do -- cloth strips, wound on at an angle
				for turnOf = 0, 3 do
					dress.band(side .. name, 0.14, if turnOf % 2 == 0 then WHITE else cloth, M.Fabric, -0.05 + turnOf * 0.105, 0.012 * (turnOf % 2), nil, 7)
				end
			end
		end
		dress.band("LeftArm", 0.16, WHITE, M.Fabric)
		dress.band("RightArm", 0.16, WHITE, M.Fabric)
		-- Goggles, pushed up.
		dress.band("Hood", 0.09, BLACK, M.Fabric, 0.36, 0.045)
		for _, side in { -1, 1 } do
			local at = CFrame.new(0.15 * side, 0.36, -0.6) * turn(0, 90 - 12 * side, 0)
			dress.add("Head", TUBE, v(0.12, 0.27, 0.27), at, BLACK, M.SmoothPlastic)
			dress.add("Head", TUBE, v(0.135, 0.21, 0.21), at, rgb(232, 136, 44), M.Glass)
		end
	end,
}

-- Dresses a character. "" takes off what was put on before; limbs the body does not have are left out.
function Cosmetics.outfit(character: Instance, key: string)
	local old = character:FindFirstChild(OUTFIT)
	if old then
		old:Destroy()
	end
	local build = OUTFITS[key]
	if not build then
		return
	end
	local model = Instance.new("Model")
	model.Name = OUTFIT

	local function add(limb: string, shape: Enum.PartType, size: Vector3, at: CFrame, color: Color3, material: Enum.Material?)
		local body = character:FindFirstChild(limb)
		if not body or not body:IsA("BasePart") then
			return
		end
		local grow = body.Size / FITTED[limb]
		local mean = (grow.X + grow.Y + grow.Z) / 3
		local part = make(shape, size * mean, color, material or M.SmoothPlastic)
		local offset = CFrame.new(at.Position * grow) * at.Rotation
		part.Anchored = false
		part.CFrame = body.CFrame * offset
		local weld = Instance.new("Weld")
		weld.Part0 = body
		weld.Part1 = part
		weld.C0 = offset
		weld.Parent = part
		part.Parent = model
	end
	local function band(name: string, high: number, color: Color3, material: Enum.Material?, lift: number?, grow: number?, open: number?, lean: number?)
		local ring = RINGS[name]
		local more = grow or 0
		local x, z = ring.x + more, ring.z + more
		local middle = ring.at * CFrame.new(0, lift or 0, 0) * turn(lean or 0, 0, 0)
		local free = math.rad(open or 0)
		local plates = if x > 0.45 then 12 else 8 -- few on a thin limb
		local step = 2 * (math.pi - free) / plates
		for plate = 0, plates - 1 do
			-- Angle 0 is the back, so the gap is in front.
			local from, to = -math.pi + free + plate * step, -math.pi + free + (plate + 1) * step
			local a, b = v(math.sin(from) * x, 0, math.cos(from) * z), v(math.sin(to) * x, 0, math.cos(to) * z)
			local along = (b - a).Unit
			local place = CFrame.fromMatrix((a + b) / 2, along, Vector3.yAxis, along:Cross(Vector3.yAxis))
			add(ring.limb, BLOCK, v((b - a).Magnitude + 0.015, high, 0.04), middle * place, color, material)
		end
	end
	build({ add = add, band = band })
	model.Parent = character
end

return Cosmetics
