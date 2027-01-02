--!strict
-- Swaps some of the plain crates of a freshly loaded map for the special ones, and gives markers of a special type their model.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Rigs = require(Shared.Config.CrateRigs)
local Special = require(Shared.Config.SpecialCrates)
local BlockLoader = require(script.Parent.BlockLoader)

local MapCrates = {}

local function shape(rig: Rigs.Rig, art: Instance?, name: "Body" | "Lid" | "Glow", piece: Rigs.Piece): BasePart
	local mesh = art and art:FindFirstChild(name)
	local part: BasePart
	if mesh then
		part = mesh:Clone() :: BasePart
	else
		-- Plain shapes until the models are uploaded.
		part = Instance.new("Part")
		part.Size = piece.size
		part.Color = if name == "Body" then rig.color else rig.color:Lerp(Color3.new(1, 1, 1), 0.12)
		part.Material = Enum.Material.Metal
	end
	if name == "Glow" then
		part.Material = Enum.Material.Neon
		part.Color = rig.light
	end
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	return part
end

-- `spot`: the middle of the footprint; the front looks to +Z.
function MapCrates.build(kind: string, spot: CFrame): Model
	local rig = Rigs[kind]
	local floor = spot * CFrame.new(0, rig.size.Y / 2 - rig.middle.Y, 0) -- some shapes start a little above their origin
	local folder = ReplicatedStorage:FindFirstChild("Crates")
	local art = folder and folder:FindFirstChild(kind)
	local model = Instance.new("Model")
	model.Name = kind
	model:SetAttribute("Type", kind)
	-- One plain box is what players bump into, search and shoot at.
	local hit = Instance.new("Part")
	hit.Name = "Hit"
	hit.Size = rig.size
	hit.CFrame = floor * CFrame.new(rig.middle)
	hit.Transparency = 1
	hit.Anchored = true
	hit.CastShadow = false
	hit.Material = if kind == "SmugglerTrunk" then Enum.Material.Wood else Enum.Material.Metal
	hit.Parent = model
	model.PrimaryPart = hit
	local lid = Instance.new("Model") -- the client swings everything in it, see Controllers/Crates
	lid.Name = "Lid"
	for name, piece in { Body = rig.body, Lid = rig.lid, Glow = rig.glow } do
		local part = shape(rig, art, name :: any, piece)
		-- Studio turns imported meshes half round and the file turns them back, so what the piece came with stays.
		part.CFrame = floor * CFrame.new(piece.at) * part.CFrame.Rotation
		part.Parent = if name == "Lid" or (name == "Glow" and rig.glowOnLid) then lid else model
		if name == "Glow" then
			local light = Instance.new("PointLight")
			light.Color = rig.light
			light.Range = 9
			light.Brightness = 1.2
			light.Shadows = false
			light.Parent = part
		end
	end
	lid.Parent = model
	return model
end

local function floorOf(marker: Instance): CFrame?
	local box = if marker:IsA("Model") then marker.PrimaryPart elseif marker:IsA("BasePart") then marker else nil
	return if box then box.CFrame * CFrame.new(0, -box.Size.Y / 2, 0) else nil
end

local function fits(kind: string, floor: CFrame, old: Instance): boolean
	local need = Special.Headroom[kind]
	if not need then
		return true
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { old }
	local size = Rigs[kind].size
	for _, x in { -0.4, 0.4 } do
		for _, z in { -0.4, 0.4 } do
			local from = floor:PointToWorldSpace(Vector3.new(size.X * x, 0.5, size.Z * z))
			if workspace:Raycast(from, Vector3.new(0, need - 0.5, 0), params) then
				return false
			end
		end
	end
	return true
end

local function choose(weights: { [string]: number }, used: { [string]: number }, floor: CFrame, old: Instance, random: () -> number): string?
	local options, total = {}, 0
	for kind, weight in weights do
		if (used[kind] or 0) < (Special.Most[kind] or math.huge) and fits(kind, floor, old) then
			table.insert(options, kind)
			total += weight
		end
	end
	table.sort(options)
	local roll = random() * total
	for _, kind in options do
		roll -= weights[kind]
		if roll < 0 then
			return kind
		end
	end
	return options[#options]
end

-- Changes markers.Containers in place, before the crates are filled.
function MapCrates.setup(block: string, markers: BlockLoader.Markers, random: (() -> number)?)
	local dice = random or math.random
	local list: { Instance } = markers.Containers or {}
	local weights = Special.Maps[block] or Special.Maps.Default
	local plain, used = {}, {}
	local function swap(at: number, kind: string, floor: CFrame)
		local old = list[at]
		local model = MapCrates.build(kind, floor)
		model.Parent = old.Parent
		old:Destroy()
		list[at] = model
		used[kind] = (used[kind] or 0) + 1
	end
	for at, marker in list do
		local kind = marker:GetAttribute("Type") :: string
		local floor = floorOf(marker)
		if floor and Rigs[kind] and not marker:FindFirstChild("Lid") then
			swap(at, kind, floor) -- the map asks for this one
		elseif floor and kind == "Crate" and not marker:GetAttribute("Loot") then
			table.insert(plain, at)
		end
	end
	for left = #plain, 2, -1 do
		local other = 1 + math.floor(dice() * left)
		plain[left], plain[other] = plain[other], plain[left]
	end
	local left = math.floor(#plain * Special.Share + 0.5)
	-- First some of every kind, the ones that need most room before the others.
	local kinds = {}
	for kind in Rigs do
		table.insert(kinds, kind)
	end
	table.sort(kinds, function(a, b)
		local high, low = Special.Headroom[a] or 0, Special.Headroom[b] or 0
		return if high == low then a < b else high > low
	end)
	for _, kind in kinds do
		local at = 1
		while (used[kind] or 0) < Special.Least and at <= #plain do
			local floor = floorOf(list[plain[at]]) :: CFrame
			if fits(kind, floor, list[plain[at]]) then
				swap(table.remove(plain, at) :: number, kind, floor)
				left -= 1
			else
				at += 1
			end
		end
	end
	for number = 1, math.min(left, #plain) do
		local at = plain[number]
		local floor = floorOf(list[at]) :: CFrame
		local kind = choose(weights, used, floor, list[at], dice)
		if kind then
			swap(at, kind, floor)
		end
	end
end

return MapCrates
