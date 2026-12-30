--!strict
-- Doors of a map. Ducking opens them slowly and quietly, standing up throws them open. Markers/Doors, see docs/BLOCKS.md.
-- Clients draw the movement; the server moves the leaf once it is over and does not let it block anyone meanwhile.
-- Mutants on the prowl respect a closed door, mutants on the hunt break through it (MutantService).
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Doors = require(Shared.Config.Doors)
local Game = require(Shared.Config.Game)
local Noise = require(Shared.Config.Noise)
local Box = require(Shared.Logic.Box)
local NetService = require(script.Parent.Parent.Services.NetService)
local BlockLoader = require(script.Parent.BlockLoader)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

export type Door = {
	model: Model,
	leaf: BasePart,
	shut: CFrame, -- of the leaf
	swing: number, -- degrees
	open: boolean,
	moving: boolean,
	prompt: ProximityPrompt,
}

local REACH_SLACK = 4 -- the prompt and the server see slightly different positions
local CELL = 16 -- studs

local DoorService = {}

local byPrompt: { [Instance]: Door } = {}
local cells: { [number]: { Door } } = {} -- a map has hundreds of doors

-- Turns the whole model round the hinge, the edge of the leaf at its local -X.
local function place(door: Door)
	local edge = CFrame.new(door.leaf.Size.X / 2, 0, 0)
	local before = door.leaf.CFrame
	local after = door.shut * edge:Inverse() * CFrame.Angles(0, if door.open then math.rad(door.swing) else 0, 0) * edge
	for _, part in door.model:GetDescendants() do
		if part:IsA("BasePart") then
			part.CFrame = after * before:ToObjectSpace(part.CFrame)
		end
	end
	door.prompt.ActionText = if door.open then "Close" else "Open"
end

local function move(door: Door, quiet: boolean)
	door.moving = true
	door.open = not door.open
	door.leaf.CanCollide = false
	door.leaf.CanQuery = false
	local seconds = if quiet then Doors.SlowSeconds else Doors.FastSeconds
	NetService.sendAll("DoorMove", { model = door.model, open = door.open, swing = door.swing, seconds = seconds, quiet = quiet })
	task.delay(seconds, function()
		door.moving = false
		if door.leaf.Parent then
			place(door)
			door.leaf.CanCollide = true
			door.leaf.CanQuery = true
		end
	end)
end

local function use(player: Player, door: Door)
	local run = Runs.get(player)
	if not run or door.moving or run.channel or Runs.stunned(run) then
		return
	end
	if Box.distance(door.leaf.CFrame, door.leaf.Size, run.root.Position) > Game.InteractDistance + REACH_SLACK then
		return
	end
	local quiet = run.crouch == true
	NoiseService.emit(door.leaf.Position, if quiet then Noise.DoorSlow else Noise.DoorFast)
	move(door, quiet)
end

function DoorService.setup(markers: BlockLoader.Markers)
	local models: { Instance } = markers.Doors or {}
	for _, model in models do
		local leaf = if model:IsA("Model") then model.PrimaryPart else nil
		if not leaf then
			continue
		end
		local prompt = Instance.new("ProximityPrompt")
		prompt.Style = Enum.ProximityPromptStyle.Custom
		prompt.ObjectText = "Door (duck: quiet)"
		prompt.RequiresLineOfSight = false
		prompt.MaxActivationDistance = Game.InteractDistance
		prompt.Parent = leaf
		local pass = Instance.new("PathfindingModifier")
		pass.PassThrough = true -- MutantService decides at the door
		pass.Parent = leaf
		local door: Door = {
			model = model :: Model,
			leaf = leaf,
			shut = leaf.CFrame,
			swing = (model:GetAttribute("Swing") :: number?) or Doors.Swing,
			open = false,
			moving = false,
			prompt = prompt,
		}
		prompt.ActionText = "Open"
		byPrompt[prompt] = door
		-- In every cell around it, so a lookup needs only one.
		local at = door.shut.Position
		for x = (at.X - CELL / 2) // CELL, (at.X + CELL / 2) // CELL do
			for z = (at.Z - CELL / 2) // CELL, (at.Z + CELL / 2) // CELL do
				local index = x * 4096 + z
				cells[index] = cells[index] or {}
				table.insert(cells[index], door)
			end
		end
	end
end

function DoorService.clear()
	table.clear(byPrompt)
	table.clear(cells)
end

-- The closed door that stands in the way at this point, if any.
function DoorService.closedAt(position: Vector3): Door?
	local near: { Door } = cells[(position.X // CELL) * 4096 + position.Z // CELL] or {}
	for _, door in near do
		if not door.open and not door.moving and Box.distance(door.shut, door.leaf.Size, position) <= Doors.BurstReach then
			return door
		end
	end
	return nil
end

-- A mutant throws itself against it. Its noise is not the player's, so nothing is emitted.
function DoorService.burst(door: Door)
	if not door.open and not door.moving then
		move(door, false)
	end
end

function DoorService.start()
	ProximityPromptService.PromptTriggered:Connect(function(prompt, player)
		local door = byPrompt[prompt]
		if door then
			use(player, door)
		end
	end)
end

return DoorService
