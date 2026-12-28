--!strict
-- Picks a block, puts it into the world and reads its markers. The rules are in docs/BLOCKS.md.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Shared = ReplicatedStorage.Shared
local Blocks = require(Shared.Config.Blocks)
local validate = require(Shared.BlockValidator)

export type Markers = { [string]: { Instance } }

local BlockLoader = {}

local current: Model?
local lightingObjects: { Instance } = {}
local lightingBefore: { [string]: any } = {}

local function pick(source: Instance): Instance
	local options, total = {}, 0
	for _, child in source:GetChildren() do
		local config = Blocks.Pool[child.Name]
		if config and config.weight > 0 then
			table.insert(options, { child = child, weight = config.weight })
			total += config.weight
		end
	end
	local roll = math.random() * total
	for _, option in options do
		roll -= option.weight
		if roll <= 0 then
			return option.child
		end
	end
	return source:FindFirstChild(Blocks.Fallback) :: Instance
end

local function build(source: Instance): Model
	local model = if source:IsA("ModuleScript") then (require(source) :: any)() else source:Clone()
	assert(model:IsA("Model") and model:FindFirstChild("Markers"), `block {source.Name} is not a Model with Markers`)
	model.Name = source.Name
	return model
end

local function applyLighting(block: Model)
	local folder = block:FindFirstChild("Lighting")
	if not folder then
		return
	end
	for name, value in folder:GetAttributes() do
		local ok = pcall(function()
			lightingBefore[name] = (Lighting :: any)[name];
			(Lighting :: any)[name] = value
		end)
		if not ok then
			warn(`[Block] Lighting has no property {name}, or the value has the wrong type`)
		end
	end
	for _, object in folder:GetChildren() do
		table.insert(lightingObjects, object)
		object.Parent = Lighting
	end
end

function BlockLoader.unload()
	if current then
		current:Destroy()
		current = nil
	end
	for _, object in lightingObjects do
		object:Destroy()
	end
	for name, value in lightingBefore do
		(Lighting :: any)[name] = value
	end
	table.clear(lightingObjects)
	table.clear(lightingBefore)
end

function BlockLoader.load(): (string, Markers)
	local source = ServerStorage:FindFirstChild("Blocks") :: Instance
	local choice = pick(source)
	local ok, block = pcall(build, choice)
	if not ok then
		warn(`[Block] {choice.Name} failed to load: {block}`)
		block = build(source:FindFirstChild(Blocks.Fallback) :: Instance)
	end
	for _, problem in validate(block) do
		warn(`[Block] {problem}`)
	end

	local markers: Markers = {}
	for _, folder in (block:FindFirstChild("Markers") :: Instance):GetChildren() do
		markers[folder.Name] = folder:GetChildren()
		for _, marker in folder:GetChildren() do
			if marker:IsA("BasePart") then
				marker.Transparency = 1
				marker.CanCollide = false
				marker.CanTouch = false
				marker.CanQuery = false
				marker.Anchored = true
			end
		end
	end
	applyLighting(block)
	block.Parent = workspace
	current = block
	return block.Name, markers
end

return BlockLoader
