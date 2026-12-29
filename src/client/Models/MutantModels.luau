--!strict
-- The visible body of a mutant: the skinned model from ReplicatedStorage.Mutants, or rounded pieces while that is missing.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Body = require("./MutantBody")
local Rigs = require("./MutantRigs")

type Joint = { bone: Bone, name: string, rest: CFrame, back: CFrame, first: CFrame? }
export type Figure = {
	model: Model,
	parts: { BasePart }, -- moved by the controller, together with `offsets`
	offsets: { CFrame },
	holders: { string }, -- bone each part hangs on; empty: the place on the ground
	joints: { Joint },
	frames: Body.Frames,
	turns: Body.Frames,
}

local GLOW = Color3.fromRGB(255, 150, 48)

local MutantModels = {}

local function still(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
end

local function hang(result: Figure, part: BasePart, holder: string?, offset: CFrame)
	still(part)
	part.Parent = result.model
	table.insert(result.parts, part)
	table.insert(result.offsets, offset)
	table.insert(result.holders, holder or "")
end

local function skinned(result: Figure, kind: string, template: MeshPart)
	local skin = template:Clone()
	local middle: any = skin:GetAttribute("Middle")
	local turn = CFrame.Angles(0, math.rad((skin:GetAttribute("Turn") :: any) or 0), 0)
	hang(result, skin, nil, CFrame.new(middle) * turn)

	-- The importer may have turned the bones; `rest` is how a bone lies in the axes of the pose.
	local places: { [string]: CFrame } = {}
	local function walk(parent: Instance, frame: CFrame)
		for _, child in parent:GetChildren() do
			if child:IsA("Bone") then
				places[child.Name] = frame * child.CFrame
				walk(child, places[child.Name])
			end
		end
	end
	walk(skin, turn)
	for _, entry in Rigs[kind].bones do
		local bone = skin:FindFirstChild(entry.name, true)
		if bone and bone:IsA("Bone") then
			local rest = places[entry.name].Rotation
			table.insert(result.joints, {
				bone = bone,
				name = entry.name,
				rest = rest,
				back = rest:Inverse(),
				-- The first bone also carries the lift and the tilt of the whole body.
				first = if entry.bone.parent then nil else CFrame.new(-entry.bone.at),
			})
		end
	end
end

local function pieces(result: Figure, kind: string)
	for _, piece in Rigs[kind].pieces do
		local part = Instance.new("Part")
		part.Size = piece.size
		part.Color = piece.color
		part.Material = Enum.Material.Leather
		part.CastShadow = piece.size.Magnitude > 1.2 -- small pieces would only cost time on phones
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = part
		local turn = piece.turn
		hang(
			result,
			part,
			piece.bone,
			CFrame.new(piece.at) * CFrame.Angles(math.rad(turn.X), math.rad(turn.Y), math.rad(turn.Z))
		)
	end
end

function MutantModels.build(kind: string): Figure
	local model = Instance.new("Model")
	model.Name = kind
	local result: Figure =
		{ model = model, parts = {}, offsets = {}, holders = {}, joints = {}, frames = {}, turns = {} }
	local folder = ReplicatedStorage:FindFirstChild("Mutants")
	local template = folder and folder:FindFirstChild(kind)
	if template and template:IsA("MeshPart") then
		skinned(result, kind, template)
	else
		pieces(result, kind)
	end
	for _, eye in Rigs[kind].eyes do
		local part = Instance.new("Part")
		part.Name = "Eye"
		part.Shape = Enum.PartType.Ball
		part.Size = Vector3.one * eye.size
		part.Color = GLOW
		part.Material = Enum.Material.Neon
		part.CastShadow = false
		hang(result, part, eye.bone, CFrame.new(eye.at))
	end
	return result
end

-- Bends the skin after Body.solve has filled `frames` and `turns`.
function MutantModels.bend(figure: Figure)
	for _, joint in figure.joints do
		local turn = if joint.first then joint.first * figure.frames[joint.name] else figure.turns[joint.name]
		joint.bone.Transform = joint.back * turn * joint.rest
	end
end

return MutantModels
