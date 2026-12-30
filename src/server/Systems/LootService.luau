--!strict
-- Containers: filled once per run from the zone they stand in and the danger of the map, opened with a timed prompt, emptied item by item.
-- Dropped bags, dead players and anomaly artifacts are containers too.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Blocks = require(Shared.Config.Blocks)
local Containers = require(Shared.Config.Containers)
local Noise = require(Shared.Config.Noise)
local Loot = require(Shared.Logic.Loot)
local Box = require(Shared.Logic.Box)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local ProgressionService = require(script.Parent.Parent.Services.ProgressionService)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local BlockLoader = require(script.Parent.BlockLoader)
local RadiationService = require(script.Parent.RadiationService)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

type Stack = Types.Stack
export type Container = {
	id: number,
	type: string,
	name: string,
	seconds: number,
	items: { Stack },
	part: BasePart,
	prompt: ProximityPrompt,
	temporary: boolean, -- bags and remains vanish when empty
	opened: boolean,
}

local BAG_MERGE_DISTANCE = 6
local LEAVE_SLACK = 4 -- the prompt and the server see slightly different positions
local EYE = Vector3.new(0, 1.5, 0) -- above the root part
local OWN_MARGIN = 0.5

local LootService = {}

local containers: { [number]: Container } = {}
local lastId = 0
local lastUid = 0

local function nextUid(): number
	lastUid += 1
	return lastUid
end

local function inReach(run: Runs.Run, container: Container): boolean
	local part = container.part
	return containers[container.id] == container
		and Box.distance(part.CFrame, part.Size, run.root.Position) <= Game.InteractDistance + LEAVE_SLACK
end

-- Walls, floors and shut doors block the view. A part that fits inside the marker is the container itself,
-- and a part the middle of the marker is stuck in (a few toolboxes stand inside a pillar) cannot hide it.
local function inSight(run: Runs.Run, container: Container): boolean
	local part = container.part
	local frame, half = part.CFrame, part.Size / 2
	local eye = run.root.Position + EYE
	local characters = {}
	for _, other in Runs.all() do
		if other.root then
			table.insert(characters, other.root.Parent :: Instance)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = characters

	local function own(hit: BasePart): boolean
		if hit == part then
			return true
		end
		local inner = hit.CFrame:PointToObjectSpace(frame.Position)
		local size = hit.Size / 2
		if math.abs(inner.X) <= size.X and math.abs(inner.Y) <= size.Y and math.abs(inner.Z) <= size.Z then
			return true
		end
		local at = frame:PointToObjectSpace(hit.Position)
		return hit.Size.Magnitude <= part.Size.Magnitude + 1
			and math.abs(at.X) <= half.X + OWN_MARGIN
			and math.abs(at.Y) <= half.Y + OWN_MARGIN
			and math.abs(at.Z) <= half.Z + OWN_MARGIN
	end
	-- The nearest point, the middle and the top: seeing any of them is enough.
	for _, target in { Box.closest(frame, part.Size * 0.8, eye), frame.Position, frame:PointToWorldSpace(Vector3.new(0, half.Y * 0.9, 0)) } do
		local hit = workspace:Raycast(eye, target - eye, params)
		if not hit or own(hit.Instance :: BasePart) then
			return true
		end
	end
	return false
end

local function inRange(run: Runs.Run, container: Container): boolean
	return inReach(run, container) and inSight(run, container)
end

local function show(run: Runs.Run, container: Container)
	NetService.send(
		run.player,
		"ContainerSync",
		{ id = container.id, type = container.type, items = container.items } :: Types.ContainerView
	)
end

local function closeFor(run: Runs.Run)
	run.viewing = nil
	NetService.send(run.player, "ContainerSync", nil)
end

local function remove(container: Container)
	containers[container.id] = nil
	for _, run in Runs.all() do
		if run.viewing == container.id then
			closeFor(run)
		end
	end
	container.part:Destroy()
end

local function open(player: Player, container: Container)
	local run = Runs.get(player)
	if not run or run.channel or not inReach(run, container) then
		return
	end
	if not inSight(run, container) then
		NetService.send(player, "Notice", "NoSight")
		return
	end
	local current: Runs.Run = run
	-- Crouched when the search starts: slower, and quiet as long as the player stays down.
	local quiet = run.crouch == true
	local nextNoise = 0
	local function rummage()
		-- Other clients play the search from it (client/Controllers/Sounds).
		local character = current.root.Parent
		if character then
			character:SetAttribute("Search", if quiet and current.crouch then `{container.type}:quiet` else container.type)
		end
		local now = os.clock()
		if now >= nextNoise then
			nextNoise = now + Noise.SearchEvery
			local metres = if quiet and current.crouch then Noise.SearchQuiet else Noise.SearchLoud
			NoiseService.emit(current.root.Position, metres)
		end
	end
	rummage()
	Runs.startChannel(run, "open", container.name, container.seconds * (if quiet then Noise.QuietSearchTime else 1), function()
		rummage()
		return inRange(current, container)
	end, function()
		if not container.opened then
			container.opened = true
			local model = container.part.Parent
			if model and model:FindFirstChild("Lid") then
				model:AddTag("OpenCrate") -- clients swing the lid up
			end
			if not container.temporary then
				local xp = if Containers.Types[container.type].furniture then Containers.XpPerFurniture else Containers.XpPerContainer
				ProgressionService.addXp(player, xp)
				current.xp += xp
			end
		end
		Analytics.onboarding(player, "first_container_opened")
		current.viewing = container.id
		show(current, container)
	end, quiet)
end

local function register(part: BasePart, type: string, name: string, seconds: number, items: { Stack }, temporary: boolean): Container
	lastId += 1
	local prompt = Instance.new("ProximityPrompt")
	prompt.Style = Enum.ProximityPromptStyle.Custom -- drawn by the client's UI/Prompts
	prompt.ObjectText = name
	prompt.ActionText = "Search"
	prompt.RequiresLineOfSight = false
	prompt.MaxActivationDistance = Game.InteractDistance + math.max(part.Size.X, part.Size.Z) / 2
	prompt.Parent = part
	local container = {
		id = lastId,
		type = type,
		name = name,
		seconds = seconds,
		items = items,
		part = part,
		prompt = prompt,
		temporary = temporary,
		opened = false,
	}
	containers[lastId] = container
	prompt.Triggered:Connect(function(player)
		open(player, container)
	end)
	return container
end

function LootService.setup(markers: BlockLoader.Markers)
	local spots: { Instance } = markers.Containers or {}
	for _, marker in spots do
		local part = if marker:IsA("Model") then marker.PrimaryPart else marker
		local type = marker:GetAttribute("Type") :: string
		local config = Containers.Types[type]
		if part and part:IsA("BasePart") and config then
			local items: { Stack } = {}
			for _, roll in Loot.container(type, RadiationService.levelAt(part.Position), Blocks.dangerOf(part), math.random) do
				Inventory.add(items, nextUid, roll.id, roll.n)
			end
			register(part, type, config.name, config.seconds, items, false)
		end
	end
end

function LootService.clear()
	for _, container in containers do
		if container.temporary then
			container.part:Destroy()
		end
	end
	table.clear(containers)
end

-- Puts items on the ground. A bag dropped next to another bag is added to it.
function LootService.spawn(kind: "Bag" | "Remains" | "Artifact", position: Vector3, items: { Stack }): Container?
	if #items == 0 then
		return nil
	end
	if kind == "Bag" then
		for _, container in containers do
			if container.type == "Bag" and (container.part.Position - position).Magnitude <= BAG_MERGE_DISTANCE then
				for _, stack in items do
					Inventory.add(container.items, nextUid, stack.id, stack.n, stack.dur, stack.bound, stack.mods)
				end
				return container
			end
		end
	end
	local own: { Stack } = {}
	for _, stack in items do
		Inventory.add(own, nextUid, stack.id, stack.n, stack.dur, stack.bound, stack.mods)
	end
	local part = Instance.new("Part")
	part.Name = kind
	part.Size = if kind == "Artifact" then Vector3.new(1.2, 1.2, 1.2) else Vector3.new(2.4, 1.2, 1.6)
	part.Position = position
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.Color = Color3.fromRGB(74, 70, 52)
	part.Material = if kind == "Artifact" then Enum.Material.Neon else Enum.Material.Fabric
	part.Parent = workspace
	local config = Containers.Special[kind]
	return register(part, kind, config.name, config.seconds, own, true)
end

function LootService.step(run: Runs.Run)
	local container = if run.viewing then containers[run.viewing] else nil
	if container and not inRange(run, container) then
		closeFor(run)
	end
end

local function moveTo(run: Runs.Run, container: Container, stack: Stack): boolean
	local n = Inventory.fits(run.items, run.baseKg, stack)
	if n == 0 then
		return false
	end
	local taken = Inventory.take(container.items, stack.uid, n) :: Stack
	Inventory.add(run.items, run.nextUid, taken.id, taken.n, taken.dur, taken.bound, taken.mods)
	return true
end

function LootService.start()
	NetService.on("TakeLoot", function(player, id: number, uid: number)
		local run = Runs.get(player)
		local container = containers[id]
		if not run or not container or run.viewing ~= id or not inRange(run, container) then
			return false, "TooFar"
		end
		local moved = false
		if uid == 0 then
			for _, stack in table.clone(container.items) do
				moved = moveTo(run, container, stack) or moved
			end
		else
			local stack = Inventory.find(container.items, uid)
			if not stack then
				return false, "NotOwned" -- someone else was faster
			end
			moved = moveTo(run, container, stack)
		end
		if not moved then
			return false, "BagFull"
		end
		Analytics.onboarding(player, "first_loot")
		Runs.checkHeld(run)
		Runs.sync(run)
		if container.temporary and #container.items == 0 then
			remove(container)
		else
			for _, other in Runs.all() do
				if other.viewing == id then
					show(other, container)
				end
			end
		end
		return true
	end)

	-- Throws something out of an open container into a bag at the player's feet, without taking it first.
	NetService.on("DropLoot", function(player, id: number, uid: number)
		local run = Runs.get(player)
		local container = containers[id]
		if not run or not container or run.viewing ~= id or not inRange(run, container) then
			return false, "TooFar"
		end
		local stack = Inventory.find(container.items, uid)
		if not stack then
			return false, "NotOwned"
		end
		local dropped = Inventory.take(container.items, uid, stack.n) :: Stack
		LootService.spawn("Bag", run.root.Position - Vector3.new(0, 2.4, 0), { dropped })
		if container.temporary and #container.items == 0 then
			remove(container)
		else
			for _, other in Runs.all() do
				if other.viewing == id then
					show(other, container)
				end
			end
		end
		return true
	end)

	-- Puts n of a stack on the ground; without n, all of it.
	local function drop(player: Player, uid: number, n: number?): (boolean, string?)
		local run = Runs.get(player)
		if not run then
			return false, "NotReady"
		end
		local stack = Inventory.find(run.items, uid)
		if not stack then
			return false, "NotOwned"
		end
		local amount = n or stack.n
		if amount < 1 or amount > stack.n then
			return false, "NotAllowed"
		end
		if amount == stack.n then
			Runs.unload(run, uid)
			if run.pouchUid == uid then
				run.pouchUid = nil
			end
		end
		local dropped = Inventory.take(run.items, uid, amount) :: Stack
		LootService.spawn("Bag", run.root.Position - Vector3.new(0, 2.4, 0), { dropped })
		Runs.checkHeld(run)
		Runs.sync(run)
		return true, nil
	end

	NetService.on("DropItem", function(player, uid: number)
		return drop(player, uid)
	end)
	NetService.on("SplitItem", drop)
end

return LootService
