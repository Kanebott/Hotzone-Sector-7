--!strict
-- Picks a block, puts it into the world and reads its markers. The rules are in docs/BLOCKS.md.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Shared = ReplicatedStorage.Shared
local Blocks = require(Shared.Config.Blocks)
local Tutorial = require(Shared.Config.Tutorial)
local validate = require(Shared.BlockValidator)

export type Markers = { [string]: { Instance } }

local TrainingBlock = require(script.Parent.TrainingBlock)

local BlockLoader = {}

local current: Model?
local look: Instance? -- the light of the block, for the clients of the players inside

-- With a gate only maps of its danger level, if there are any.
local function pick(source: Instance, gate: number?): Instance
	local options, total = {}, 0
	for _, child in source:GetChildren() do
		local config = Blocks.Pool[child.Name]
		if config and config.weight > 0 and (not gate or config.danger == gate) then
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
	return if gate then pick(source) else source:FindFirstChild(Blocks.Fallback) :: Instance
end

local function build(source: Instance): Model
	local model = if source:IsA("ModuleScript") then (require(source) :: any)() else source:Clone()
	assert(model:IsA("Model") and model:FindFirstChild("Markers"), `block {source.Name} is not a Model with Markers`)
	model.Name = source.Name
	return model
end

function BlockLoader.unload()
	if current then
		current:Destroy()
		current = nil
	end
	if look then
		look:Destroy()
		look = nil
	end
end

function BlockLoader.load(gate: number?): (string, Markers)
	local source = ServerStorage:FindFirstChild("Blocks") :: Instance
	local training = gate == Tutorial.Gate
	local choice = if training then source:FindFirstChild(Tutorial.Map) or pick(source) else pick(source, gate)
	local ok, block = pcall(function()
		local made = build(choice)
		if training then
			TrainingBlock(made)
		end
		return made
	end)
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
	look = block:FindFirstChild("Lighting")
	if look then
		look.Name = "LookBlock"
		look.Parent = ReplicatedStorage
	end
	block.Parent = workspace
	current = block
	return block.Name, markers
end

return BlockLoader
