--!strict
-- The parts of a weapon, placed round the right hand's grip (-Z is towards the muzzle). The server puts them into the hands
-- everybody sees, the client into its first person view. Until the modelled weapons are uploaded there are simple stand-ins:
-- each piece has a size, an offset from the grip, a colour and optionally a cylinder along Z.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Rigs = require("../Config/WeaponRigs")

-- `group`: "Bolt" and "Magazine" move, "Body" does not.
export type Placed = { part: BasePart, at: CFrame, group: string }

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

local WeaponParts = {}

local function prepare(part: BasePart)
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.Massless = true
end

local function modelled(name: string): { Placed }
	local folder = ReplicatedStorage:FindFirstChild("Weapons")
	local model = folder and folder:FindFirstChild(name)
	local list: { Placed } = {}
	if model then
		for _, child in model:GetChildren() do
			if child:IsA("BasePart") then
				local part = child:Clone()
				prepare(part)
				table.insert(list, { part = part, at = child.CFrame, group = child.Name })
			end
		end
	end
	return list
end

local function standIn(id: string): { Placed }
	local list: { Placed } = {}
	-- Stand-ins of hand weapons lie along the arm, but a handle stands upright in the fist.
	local lift = if Rigs[id].grip == "Fist" then CFrame.Angles(math.pi / 2, 0, 0) else CFrame.new()
	for _, piece in MODELS[id] do
		local part = Instance.new("Part")
		part.Name = "Body"
		part.Size = if piece.round then Vector3.new(piece.size.Z, piece.size.X, piece.size.Y) else piece.size
		part.Shape = if piece.round then Enum.PartType.Cylinder else Enum.PartType.Block
		part.Material = if piece.wood then Enum.Material.Wood else Enum.Material.Metal
		part.Color = piece.color
		prepare(part)
		local turn = if piece.round then CFrame.Angles(0, math.pi / 2, 0) else CFrame.Angles(math.rad(piece.tilt or 0), 0, 0)
		table.insert(list, { part = part :: BasePart, at = lift * CFrame.new(piece.at) * turn, group = "Body" })
	end
	return list
end

function WeaponParts.build(id: string): { Placed }
	local list = modelled(id)
	return if #list > 0 then list else standIn(id)
end

-- A gloved hand: "Pistol", "Stock" and "Fist" are right hands, "Support" and "Cup" left ones. Nil until they are uploaded.
function WeaponParts.hand(name: string): Placed?
	for _, placed in modelled("Hands") do
		if placed.group == name then
			return placed
		end
		placed.part:Destroy()
	end
	return nil
end

return WeaponParts
