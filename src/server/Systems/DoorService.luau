--!strict
-- Doors of a map. Ducking opens them slowly and quietly, standing up throws them open. Markers/Doors, see docs/BLOCKS.md.
-- Clients draw the movement; the server moves the leaf once it is over and does not let it block anyone meanwhile.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Doors = require(Shared.Config.Doors)
local Game = require(Shared.Config.Game)
local Noise = require(Shared.Config.Noise) :: any
local Box = require(Shared.Logic.Box)
local NetService = require(script.Parent.Parent.Services.NetService)
local BlockLoader = require(script.Parent.BlockLoader)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

type Door = {
	model: Model,
	leaf: BasePart,
	hinge: CFrame, -- closed
	parts: { { part: BasePart, offset: CFrame } },
	swing: number,
	open: boolean,
	moving: boolean,
	prompt: ProximityPrompt,
}

local REACH_SLACK = 4 -- the prompt and the server see slightly different positions

local DoorService = {}

local doors: { Door } = {}

local function place(door: Door)
	local hinge = door.hinge * CFrame.Angles(0, if door.open then math.rad(door.swing) else 0, 0)
	for _, entry in door.parts do
		entry.part.CFrame = hinge * entry.offset
	end
	door.prompt.ActionText = if door.open then "Close" else "Open"
end

local function move(door: Door, quiet: boolean)
	if door.moving then
		return
	end
	door.moving = true
	door.open = not door.open
	door.leaf.CanCollide = false
	local seconds = if quiet then Doors.SlowSeconds else Doors.FastSeconds
	NoiseService.emit(door.leaf.Position, if quiet then Noise.DoorSlow or 4 else Noise.DoorFast or 22)
	NetService.sendAll("DoorMove", { model = door.model, open = door.open, swing = door.swing, seconds = seconds, quiet = quiet })
	task.delay(seconds, function()
		door.moving = false
		if door.leaf.Parent then
			place(door)
			door.leaf.CanCollide = true
		end
	end)
end

local function use(player: Player, door: Door)
	local run = Runs.get(player)
	if not run or run.channel or Runs.stunned(run) then
		return
	end
	if Box.distance(door.leaf.CFrame, door.leaf.Size, run.root.Position) > Game.InteractDistance + REACH_SLACK then
		return
	end
	move(door, (run :: any).crouch == true)
end

function DoorService.setup(markers: BlockLoader.Markers)
	for _, model in markers.Doors or {} do
		local leaf = model:IsA("Model") and model.PrimaryPart
		if not leaf then
			continue
		end
		local hinge = leaf.CFrame * CFrame.new(-leaf.Size.X / 2, 0, 0)
		local parts = {}
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				table.insert(parts, { part = part, offset = hinge:ToObjectSpace(part.CFrame) })
			end
		end
		local prompt = Instance.new("ProximityPrompt")
		prompt.ObjectText = "Door (duck: quiet)"
		prompt.RequiresLineOfSight = false
		prompt.MaxActivationDistance = Game.InteractDistance
		prompt.Parent = leaf
		local door: Door = {
			model = model :: Model,
			leaf = leaf,
			hinge = hinge,
			parts = parts,
			swing = (model:GetAttribute("Swing") :: number?) or Doors.Swing,
			open = math.random() < Doors.StartOpen,
			moving = false,
			prompt = prompt,
		}
		place(door)
		prompt.Triggered:Connect(function(player)
			use(player, door)
		end)
		table.insert(doors, door)
	end
end

function DoorService.clear()
	table.clear(doors)
end

-- Throws open a closed door within reach, for a mutant that runs into one. Returns whether there was one.
function DoorService.burst(position: Vector3): boolean
	for _, door in doors do
		if not door.open and Box.distance(door.leaf.CFrame, door.leaf.Size, position) <= Doors.BurstReach then
			move(door, false)
			return true
		end
	end
	return false
end

return DoorService
