--!strict
-- The parts of a weapon, placed round the right hand's grip (-Z is towards the muzzle). The server puts them into the hands
-- everybody sees, the client into its first person view. Until the modelled weapons are uploaded there are simple stand-ins:
-- each piece has a size, an offset from the grip, a colour and optionally a cylinder along Z.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Attachments = require("../Config/Attachments")
local AttachmentRigs = require("../Config/AttachmentRigs")
local Rigs = require("../Config/WeaponRigs")
local Skins = require("../Config/Skins")

-- `group`: "Bolt" and "Magazine" move, "Body" does not. "Optic" is an attachment that the player looks through.
export type Placed = { part: BasePart, at: CFrame, group: string }

local METAL = Color3.fromRGB(58, 60, 62)
local DARK = Color3.fromRGB(34, 35, 37)
local WOOD = Color3.fromRGB(104, 66, 38)
local PAINT = Color3.fromRGB(140, 44, 34)

type Mods = { [string]: string }
type Piece = { size: Vector3, at: Vector3, color: Color3, wood: boolean?, round: boolean?, tilt: number?, group: string? }
local v = Vector3.new
local SEGMENTS = 40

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
	Submachine = gun(0.45, 0.8, true, false, { { size = v(0.11, 0.6, 0.18), at = v(0, -0.18, -0.5), color = DARK, group = "Magazine" } }),
	Whisper = gun(1.08, 1.1, true, false, {
		{ size = v(0.2, 0.2, 0.9), at = v(0, 0.2, -1.5), color = DARK, round = true }, -- the silencer
		{ size = v(0.12, 0.55, 0.26), at = v(0, -0.14, -0.55), color = DARK, tilt = -12, group = "Magazine" },
	}),
	MarksmanRifle = gun(1.65, 1.5, true, false, { { size = v(0.13, 0.45, 0.3), at = v(0, -0.12, -0.6), color = DARK, group = "Magazine" } }),
	DrumShotgun = gun(0.93, 1.3, true, false, {
		{ size = v(0.5, 0.5, 0.3), at = v(0, -0.14, -0.6), color = DARK, round = true, group = "Magazine" },
		{ size = v(0.09, 0.08, 1.2), at = v(0, 0.39, -0.6), color = DARK }, -- the rail
	}),
	HeavySniper = gun(1.94, 1.6, true, false, {
		{ size = v(0.16, 0.45, 0.45), at = v(0, -0.12, -0.6), color = DARK, group = "Magazine" },
		{ size = v(0.28, 0.16, 0.26), at = v(0, 0.24, -3.26), color = METAL }, -- muzzle brake
		{ size = v(0.35, 0.07, 0.07), at = v(0.2, 0.28, -0.1), color = METAL }, -- bolt handle
	}),
	RangerRifle = gun(1.6, 1.2, true, true, ({ { size = v(0.1, 0.3, 0.32), at = v(0, -0.06, -0.52), color = DARK, group = "Magazine" } } :: { Piece })),
	SniperRifle = gun(1.7, 1.55, true, false, ({
		{ size = v(0.17, 0.2, 1.1), at = v(0, 0.18, -1.4), color = Color3.fromRGB(138, 116, 88) },
		{ size = v(0.11, 0.3, 0.32), at = v(0, -0.08, -0.53), color = DARK, group = "Magazine" },
		{ size = v(0.3, 0.07, 0.07), at = v(0.18, 0.15, -0.27), color = METAL },
	} :: { Piece })),
	FiftyCal = gun(1.75, 1.8, true, false, ({
		{ size = v(0.13, 0.4, 0.38), at = v(0, -0.12, -0.56), color = METAL, group = "Magazine" },
		{ size = v(0.27, 0.13, 0.32), at = v(0, 0.22, -3.22), color = METAL },
		{ size = v(0.05, 0.05, 1), at = v(0.08, 0.07, -2.15), color = DARK },
		{ size = v(0.05, 0.05, 1), at = v(-0.08, 0.07, -2.15), color = DARK },
	} :: { Piece })),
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
		part.Name = piece.group or "Body"
		part.Size = if piece.round then Vector3.new(piece.size.Z, piece.size.X, piece.size.Y) else piece.size
		part.Shape = if piece.round then Enum.PartType.Cylinder else Enum.PartType.Block
		part.Material = if piece.wood then Enum.Material.Wood else Enum.Material.Metal
		part.Color = piece.color
		prepare(part)
		local turn = if piece.round then CFrame.Angles(0, math.pi / 2, 0) else CFrame.Angles(math.rad(piece.tilt or 0), 0, 0)
		table.insert(list, { part = part :: BasePart, at = lift * CFrame.new(piece.at) * turn, group = piece.group or "Body" })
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

local TUBE = Color3.fromRGB(38, 39, 41)

-- The red dot sight as the player's own eye needs it: an open tube with glass in it, round the same origin.
local function openSight(): { Placed }
	local list: { Placed } = {}
	local function add(shape: Enum.PartType, name: string, size: Vector3, at: CFrame): Part
		local part = Instance.new("Part")
		part.Name = name
		part.Shape = shape
		part.Size = size
		part.Color = TUBE
		part.Material = Enum.Material.SmoothPlastic
		prepare(part)
		table.insert(list, { part = part :: BasePart, at = at, group = "Optic" })
		return part
	end
	local eye = (AttachmentRigs.Points.RedDot :: any).eye :: Vector3
	local folder = ReplicatedStorage:FindFirstChild("Attachments")
	local open = folder and folder:FindFirstChild("RedDotOpen")
	if open and open:IsA("BasePart") then
		local part = open:Clone()
		prepare(part)
		table.insert(list, { part = part, at = open.CFrame, group = "Optic" })
	else
		-- Until the model is uploaded: thin plates round a circle, wider at both ends of the tube.
		for _, hoop in { { 0.0765, 0.13, -0.045, 0.0045 }, { 0.074, 0.03, 0.036, 0.011 }, { 0.079, 0.03, -0.112, 0.0075 } } do
			local inside, long, middle, thick = hoop[1], hoop[2], hoop[3], hoop[4]
			local wide = 2 * (inside + thick) * math.tan(math.pi / SEGMENTS) + 0.0005
			for index = 1, SEGMENTS do
				local turn = CFrame.Angles(0, 0, 2 * math.pi * index / SEGMENTS)
				add(Enum.PartType.Block, "Tube", v(wide, thick, long), CFrame.new(eye + v(0, 0, middle)) * turn * CFrame.new(0, inside + thick / 2, 0))
			end
		end
		add(Enum.PartType.Block, "Foot", v(0.08, 0.044, 0.2), CFrame.new(0, 0.02, 0))
		add(Enum.PartType.Cylinder, "Knob", v(0.045, 0.075, 0.075), CFrame.new(0, eye.Y + 0.1, -0.035) * CFrame.Angles(0, 0, math.pi / 2))
		add(Enum.PartType.Cylinder, "Knob", v(0.045, 0.075, 0.075), CFrame.new(-0.1, eye.Y, -0.035))
	end
	local glass = add(Enum.PartType.Cylinder, "Glass", v(0.004, 0.152, 0.152), CFrame.new(eye + v(0, 0, -0.1)) * CFrame.Angles(0, math.pi / 2, 0))
	glass.Color = Color3.fromRGB(190, 236, 224)
	glass.Transparency = 0.92
	glass.Reflectance = 0.04
	return list
end

-- The holographic sight's stand-in for the player's own eye: a window that can be looked through. The model is open already.
local function openHolo(): { Placed }
	local folder = ReplicatedStorage:FindFirstChild("Attachments")
	if folder and folder:FindFirstChild("HoloSight") then
		return { WeaponParts.attachment("HoloSight") }
	end
	local list: { Placed } = {}
	local function add(name: string, size: Vector3, at: Vector3): Part
		local part = Instance.new("Part")
		part.Name = name
		part.Size = size
		part.Color = TUBE
		part.Material = Enum.Material.SmoothPlastic
		prepare(part)
		table.insert(list, { part = part :: BasePart, at = CFrame.new(at), group = "Optic" })
		return part
	end
	local eye = (AttachmentRigs.Points.HoloSight :: any).eye :: Vector3
	add("Foot", v(0.14, 0.072, 0.29), v(0, 0.036, 0))
	for _, side in { -1, 1 } do
		add("Hood", v(0.012, 0.15, 0.16), v(side * 0.074, eye.Y, -0.057))
	end
	add("Hood", v(0.16, 0.014, 0.13), v(0, eye.Y + 0.082, -0.07))
	local glass = add("Glass", v(0.136, 0.14, 0.004), v(0, eye.Y, -0.11))
	glass.Color = Color3.fromRGB(190, 236, 224)
	glass.Transparency = 0.92
	glass.Reflectance = 0.04
	return list
end

-- An attachment as it sits on a gun, in the gun's own frame, and the point it is fastened at. Empty if it has no place there.
-- `own`: for the hands of the player who looks through an optic, not for everybody else's eyes.
function WeaponParts.fitted(gun: string, name: string, own: boolean?): ({ Placed }, CFrame)
	local slot = Attachments.Types[name].slot
	local longer = AttachmentRigs.Longer[gun]
	if slot == "Magazine" and longer and name == "LongMagazine" then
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
	local list: { Placed } = if own and name == "RedDot"
		then openSight()
		elseif own and name == "HoloSight" then openHolo()
		else { WeaponParts.attachment(name) }
	for _, placed in list do
		placed.part.Size *= scale
		placed.at = at * CFrame.new(placed.at.Position * scale) * placed.at.Rotation
		placed.group = if slot == "Magazine" or slot == "Optic" then slot else "Body"
	end
	return list, at
end

-- Puts a skin (Config/Skins) on the gun itself; attachments keep their own look.
function WeaponParts.paint(id: string, list: { Placed }, key: string?)
	local skin = if key then Skins[key] else nil
	if not skin or skin.weapon and skin.weapon ~= id then
		return
	end
	local folder = ReplicatedStorage:FindFirstChild("Skins")
	local surface = if skin.surface and folder then folder:FindFirstChild(key :: string) else nil
	local paint: any = skin.paint
	for _, placed in list do
		local part = placed.part
		if part:IsA("MeshPart") then
			if skin.texture then
				part.TextureID = skin.texture
			end
			if surface then
				local old = part:FindFirstChildOfClass("SurfaceAppearance")
				if old then
					old:Destroy()
				end
				surface:Clone().Parent = part
			end
		elseif paint then
			local role = if part.Color == WOOD then "wood" elseif part.Color == DARK then "dark" elseif part.Color == PAINT then "accent" else "metal"
			part.Color = paint[role] or part.Color
		end
	end
	if skin.apply then
		skin.apply(list)
	end
end

function WeaponParts.build(id: string, mods: Mods?, own: boolean?, skin: string?): { Placed }
	local list = base(id)
	WeaponParts.paint(id, list, skin)
	for slot, name in (mods or {}) :: Mods do
		local pieces = WeaponParts.fitted(id, name, own)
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

-- The weapon of a skin, painted for a ViewportFrame. It shows little of a SurfaceAppearance, so the skin's colours go
-- on as a plain texture.
function WeaponParts.preview(key: string): { Placed }
	local skin = Skins[key]
	local list = WeaponParts.build(skin.weapon or "AssaultRifle", nil, false, key)
	if skin.surface then
		for _, placed in list do
			local part = placed.part
			local look = part:FindFirstChildOfClass("SurfaceAppearance")
			if look and part:IsA("MeshPart") then
				-- ColorMap itself is closed to game scripts (PluginSecurity); the Content beside it can be read.
				part.TextureID = look.ColorMapContent.Uri or ""
				look:Destroy()
			end
		end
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
