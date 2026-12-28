--!strict
-- Stand-in weapon models made of a few parts, held in the right hand, until the modelled ones arrive.
-- Each part: size, offset from the grip (Z- is forward), material, colour, optional cylinder along Z.
local METAL = Color3.fromRGB(58, 60, 62)
local DARK = Color3.fromRGB(34, 35, 37)
local WOOD = Color3.fromRGB(104, 66, 38)
local PAINT = Color3.fromRGB(140, 44, 34)

type Piece = { size: Vector3, at: Vector3, color: Color3, wood: boolean?, round: boolean?, tilt: number? }
local v = Vector3.new

local function gun(barrel: number, body: number, stock: boolean, wood: boolean, extra: { Piece }?): { Piece }
	local grip = if wood then WOOD else DARK
	local pieces: { Piece } = {
		{ size = v(0.16, 0.26, body), at = v(0, 0.22, -body / 2 + 0.15), color = METAL },
		{ size = v(0.12, 0.12, barrel), at = v(0, 0.27, -body - barrel / 2 + 0.15), color = DARK, round = true },
		{ size = v(0.15, 0.45, 0.2), at = v(0, -0.08, 0.05), color = grip, wood = wood, tilt = 15 },
		{ size = v(0.05, 0.08, 0.08), at = v(0, 0.38, -body - barrel + 0.25), color = DARK },
	}
	if stock then
		table.insert(pieces, { size = v(0.15, 0.32, 1), at = v(0, 0.08, 0.62), color = grip, wood = wood, tilt = -8 })
		table.insert(pieces, { size = v(0.18, 0.2, body * 0.7), at = v(0, 0.14, -body), color = grip, wood = wood })
	end
	local more: { Piece } = extra or {}
	for _, piece in more do
		table.insert(pieces, piece)
	end
	return pieces
end

local MODELS: { [string]: { Piece } } = {
	Knife = {
		{ size = v(0.14, 0.18, 0.55), at = v(0, 0, 0), color = WOOD, wood = true },
		{ size = v(0.05, 0.18, 0.95), at = v(0, 0, -0.75), color = METAL },
	},
	Crowbar = {
		{ size = v(0.14, 0.14, 2.4), at = v(0, 0, -0.8), color = PAINT, round = true },
		{ size = v(0.14, 0.45, 0.14), at = v(0, 0.15, -2), color = PAINT, tilt = 25 },
	},
	Axe = {
		{ size = v(0.16, 0.2, 2.6), at = v(0, 0, -0.8), color = WOOD, wood = true },
		{ size = v(0.12, 0.8, 0.5), at = v(0, 0.2, -1.9), color = PAINT },
		{ size = v(0.05, 0.9, 0.2), at = v(0, 0.7, -1.9), color = METAL },
	},
	ServicePistol = gun(0.15, 0.85, false, false),
	Revolver = gun(0.55, 0.5, false, true, { { size = v(0.3, 0.3, 0.35), at = v(0, 0.2, -0.2), color = METAL, round = true } }),
	MachinePistol = gun(0.35, 1, false, false, { { size = v(0.12, 0.7, 0.18), at = v(0, -0.2, -0.55), color = DARK } }),
	BoltRifle = gun(1.7, 1.1, true, true, { { size = v(0.35, 0.07, 0.07), at = v(0.2, 0.28, 0), color = METAL } }),
	Carbine = gun(1.2, 1, true, true, { { size = v(0.12, 0.4, 0.3), at = v(0, -0.12, -0.6), color = DARK } }),
	AssaultRifle = gun(1.1, 1.3, true, true, { { size = v(0.13, 0.75, 0.32), at = v(0, -0.25, -0.75), color = DARK, tilt = -18 } }),
	DoubleBarrel = gun(1.5, 0.6, true, true, { { size = v(0.13, 0.13, 1.5), at = v(0.13, 0.27, -1.2), color = DARK, round = true } }),
	Shotgun = gun(1.5, 1, true, false, { { size = v(0.24, 0.22, 0.7), at = v(0, 0.12, -1.5), color = WOOD, wood = true } }),
	LightMachineGun = gun(1.5, 1.7, true, false, {
		{ size = v(0.4, 0.5, 0.5), at = v(0, -0.15, -0.8), color = Color3.fromRGB(74, 78, 54) },
		{ size = v(0.06, 0.6, 0.06), at = v(0.2, 0, -2.6), color = DARK, tilt = 12 },
		{ size = v(0.06, 0.6, 0.06), at = v(-0.2, 0, -2.6), color = DARK, tilt = 12 },
	}),
}

local NAME = "HeldWeapon"

local WeaponModels = {}

function WeaponModels.hold(character: Instance, id: string?)
	local old = character:FindFirstChild(NAME)
	if old then
		old:Destroy()
	end
	local hand = character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm")
	local pieces = if id then MODELS[id] else nil
	if not pieces or not hand or not hand:IsA("BasePart") then
		return
	end
	local model = Instance.new("Model")
	model.Name = NAME
	-- The weapon points along the arm, so it points forward while the arm is raised (see client PoseArms).
	local grip = CFrame.new(0, -hand.Size.Y / 2, -0.1) * CFrame.Angles(-math.pi / 2, 0, 0)
	local muzzle: BasePart?
	local front = math.huge
	for _, piece in pieces do
		local part = Instance.new("Part")
		part.Size = if piece.round then Vector3.new(piece.size.Z, piece.size.X, piece.size.Y) else piece.size
		part.Shape = if piece.round then Enum.PartType.Cylinder else Enum.PartType.Block
		part.Material = if piece.wood then Enum.Material.Wood else Enum.Material.Metal
		part.Color = piece.color
		part.CanCollide = false
		part.CanTouch = false
		part.CanQuery = false
		part.Massless = true
		local turn = if piece.round then CFrame.Angles(0, math.pi / 2, 0) else CFrame.Angles(math.rad(piece.tilt or 0), 0, 0)
		local offset = grip * CFrame.new(piece.at) * turn
		part.CFrame = hand.CFrame * offset
		local weld = Instance.new("Weld")
		weld.Part0 = hand
		weld.Part1 = part
		weld.C0 = offset
		weld.Parent = part
		part.Parent = model
		local tip = piece.at.Z - piece.size.Z / 2
		if tip < front then
			front = tip
			muzzle = part
		end
	end
	if muzzle then
		local attachment = Instance.new("Attachment")
		attachment.Name = "Muzzle"
		attachment.WorldCFrame = hand.CFrame * grip * CFrame.new(0, 0.27, front)
		attachment.Parent = muzzle
	end
	model.Parent = character
end

return WeaponModels
