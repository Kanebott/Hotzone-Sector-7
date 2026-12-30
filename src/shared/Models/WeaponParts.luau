--!strict
-- The parts of a weapon, placed round the right hand's grip (-Z is towards the muzzle). The server puts them into the hands
-- everybody sees, the client into its first person view. Until the modelled weapons are uploaded there are simple stand-ins:
-- each piece has a size, an offset from the grip, a colour and optionally a cylinder along Z.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Attachments = require("../Config/Attachments")
local AttachmentRigs = require("../Config/AttachmentRigs")
local Rigs = require("../Config/WeaponRigs")

-- `group`: "Bolt" and "Magazine" move, "Body" does not. "Optic" is an attachment that the player looks through.
export type Placed = { part: BasePart, at: CFrame, group: string }

local METAL = Color3.fromRGB(58, 60, 62)
local DARK = Color3.fromRGB(34, 35, 37)
local WOOD = Color3.fromRGB(104, 66, 38)
local PAINT = Color3.fromRGB(140, 44, 34)

type Mods = { [string]: string }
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

local function base(id: string): { Placed }
	local list = modelled(id)
	return if #list > 0 then list else standIn(id)
end

-- The place of an attachment on a gun, and its size there.
function WeaponParts.mount(gun: string, part: string): (CFrame?, number)
	local mounts = AttachmentRigs.Mounts[gun]
	local mount = mounts and (mounts[part] or mounts[Attachments.Types[part].slot])
	if not mount then
		return nil, 1
	end
	return CFrame.new(mount.at) * CFrame.Angles(0, 0, math.rad(mount.roll or 0)), mount.scale or 1
end

-- One point of an attachment on a gun: "eye", "tip" or "beam". Nil if none of the parts has it.
function WeaponParts.point(gun: string, mods: Mods?, kind: string): Vector3?
	for _, part in (mods or {}) :: Mods do
		local points = AttachmentRigs.Points[part] :: any
		local point: Vector3? = if points then points[kind] else nil
		if point then
			local at, scale = WeaponParts.mount(gun, part)
			if at then
				return at * (point * scale)
			end
		end
	end
	return nil
end

-- Where shots come out, with whatever is on the barrel.
function WeaponParts.muzzle(gun: string, mods: Mods?): Vector3
	return WeaponParts.point(gun, mods, "tip") or Rigs[gun].muzzle
end

-- One attachment by itself, round its own origin.
function WeaponParts.attachment(id: string): Placed
	local folder = ReplicatedStorage:FindFirstChild("Attachments")
	local model = folder and folder:FindFirstChild(id)
	if model and model:IsA("BasePart") then
		local part = model:Clone()
		prepare(part)
		return { part = part, at = model.CFrame, group = "Body" }
	end
	local look = AttachmentRigs.StandIns[id]
	local part = Instance.new("Part")
	part.Name = id
	part.Size = if look.round then Vector3.new(look.size.Z, look.size.Y, look.size.Y) else look.size
	part.Shape = if look.round then Enum.PartType.Cylinder else Enum.PartType.Block
	part.Material = Enum.Material.Metal
	part.Color = look.color
	prepare(part)
	local turn = if look.round then CFrame.Angles(0, math.pi / 2, 0) else CFrame.identity
	return { part = part :: BasePart, at = CFrame.new(look.at) * turn, group = "Body" }
end

-- The pieces of a gun without any attachment.
WeaponParts.bare = base

-- An attachment as it sits on a gun, in the gun's own frame, and the point it is fastened at. Empty if it has no place there.
function WeaponParts.fitted(gun: string, name: string): ({ Placed }, CFrame)
	local slot = Attachments.Types[name].slot
	local longer = AttachmentRigs.Longer[gun]
	if slot == "Magazine" and longer then
		-- The gun's own magazine, and the same one again further out.
		local list: { Placed } = {}
		for _, placed in base(gun) do
			if placed.group == "Magazine" then
				table.insert(list, placed)
				table.insert(list, { part = placed.part:Clone(), at = placed.at + longer, group = "Magazine" })
			else
				placed.part:Destroy()
			end
		end
		return list, CFrame.identity
	end
	local at, scale = WeaponParts.mount(gun, name)
	if not at then
		return {}, CFrame.identity
	end
	local placed = WeaponParts.attachment(name)
	placed.part.Size *= scale
	placed.at = at * CFrame.new(placed.at.Position * scale) * placed.at.Rotation
	placed.group = if slot == "Magazine" or slot == "Optic" then slot else "Body"
	return { placed }, at
end

function WeaponParts.build(id: string, mods: Mods?): { Placed }
	local list = base(id)
	for slot, name in (mods or {}) :: Mods do
		local pieces = WeaponParts.fitted(id, name)
		if slot == "Magazine" and #pieces > 0 then
			for index = #list, 1, -1 do
				if list[index].group == "Magazine" then
					list[index].part:Destroy()
					table.remove(list, index)
				end
			end
		end
		table.move(pieces, 1, #pieces, #list + 1, list)
	end
	return list
end

-- The beam of a flashlight; `at` looks along it, in the world.
function WeaponParts.light(parent: BasePart, at: CFrame): SpotLight
	local attachment = Instance.new("Attachment")
	attachment.Name = "Beam"
	attachment.Parent = parent
	attachment.WorldCFrame = at
	local light = Instance.new("SpotLight")
	light.Face = Enum.NormalId.Front
	light.Angle = 48
	light.Range = 60
	light.Brightness = 3
	light.Color = Color3.fromRGB(255, 244, 222)
	light.Shadows = true
	light.Parent = attachment
	return light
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
