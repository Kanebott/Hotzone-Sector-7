--!strict
-- Containers: filled once per run from the zone they stand in and the danger of the map, opened with a timed prompt, emptied item by item.
-- Dropped bags, dead players (Bodies) and anomaly artifacts are containers too.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Blocks = require(Shared.Config.Blocks)
local Containers = require(Shared.Config.Containers)
local Items = require(Shared.Config.Items)
local Noise = require(Shared.Config.Noise)
local Loot = require(Shared.Logic.Loot)
local Box = require(Shared.Logic.Box)
local Sight = require(Shared.Logic.Sight)
local Inventory = require(Shared.Logic.Inventory)
local Quests = require(Shared.Logic.Quests)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local DataService = require(script.Parent.Parent.Services.DataService)
local ProgressionService = require(script.Parent.Parent.Services.ProgressionService)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local BlockLoader = require(script.Parent.BlockLoader)
local Outfit = require(script.Parent.Outfit)
local Goggles = require(Shared.Models.Goggles)
local RadiationService = require(script.Parent.RadiationService)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)
local Bodies = require(script.Parent.Bodies)
local DropBag = require(script.Parent.DropBag)

type Stack = Types.Stack
export type Container = {
	id: number,
	type: string,
	name: string,
	seconds: number,
	items: { Stack },
	part: BasePart,
	prompt: ProximityPrompt,
	temporary: boolean, -- made by the game: gone when it is empty, unless it stays
	stays: boolean?, -- a dead player or what a player dropped: lies there until the match is over
	body: Model?,
	opened: boolean,
}

local BAG_MERGE_DISTANCE = 6
local BAG_MERGE_HEIGHT = 3 -- never with a bag on another floor
local LEAVE_SLACK = 4 -- the prompt and the server see slightly different positions
local EYE = Vector3.new(0, 1.5, 0) -- above the root part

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

local function characters(): { Instance }
	local list = {}
	for _, other in Runs.all() do
		if other.root then
			table.insert(list, other.root.Parent :: Instance)
		end
	end
	return list
end

local function inSight(run: Runs.Run, container: Container): boolean
	return Sight.sees(container.part, run.root.Position + EYE, characters())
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

-- A body shows only what is still on it, a bag whether anything is in it.
local function dress(container: Container)
	if container.type == "Bag" then
		DropBag.show(container.part, #container.items > 0)
	end
	local body = container.body
	if not body then
		return
	end
	local held = body:FindFirstChild("HeldWeapon")
	local gun = body:GetAttribute("Weapon")
	local mask: string?
	local headgear = false
	local armed = false
	for _, stack in container.items do
		armed = armed or stack.id == gun
		headgear = headgear or Items[stack.id].category == "headgear"
		if Items[stack.id].category == "mask" then
			mask = stack.id
		end
	end
	if held and not armed then
		held:Destroy()
	end
	Outfit.face(body, mask)
	Goggles.wear(body, headgear)
end

-- After something was taken out: gone when it was a bag and is empty, otherwise everybody who looks sees the change.
local function changed(container: Container)
	if #container.items == 0 and container.temporary and not container.stays then
		remove(container)
		return
	end
	dress(container)
	if container.stays then
		-- Already searched, so others need not.
		container.prompt.ObjectText = if #container.items == 0 then `{container.name} (empty)` else container.name
	end
	for _, other in Runs.all() do
		if other.viewing == container.id then
			show(other, container)
		end
	end
end

local function open(player: Player, container: Container)
	local run = Runs.get(player)
	-- Behind a wall it is as if it was not there: no answer at all.
	if not run or run.channel or not inRange(run, container) then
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
				current.searched += 1
				local data = DataService.get(player)
				if data and not current.test then
					Quests.record(data.quests, os.time(), "search", 1)
				end
				local xp = if Containers.Types[container.type].furniture then Containers.XpPerFurniture else Containers.XpPerContainer
				local _, added = ProgressionService.addXp(player, xp)
				current.xp += added
				current.opened += 1
				DataService.sync(player)
			end
		end
		Analytics.onboarding(player, "first_container_opened")
		current.viewing = container.id
		if #container.items == 0 then
			changed(container) -- marks a body that had nothing on it
		end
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
	prompt:AddTag("Loot") -- the client hides it while it cannot be seen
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
			local fixed = marker:GetAttribute("Loot") :: string? -- "id:count,id:count", in the training run
			if fixed then
				for id, n in fixed:gmatch("(%w+):(%d+)") do
					Inventory.add(items, nextUid, id, tonumber(n) :: number)
				end
			else
				for _, roll in Loot.container(type, RadiationService.levelAt(part.Position), Blocks.dangerOf(part), math.random) do
					Inventory.add(items, nextUid, roll.id, roll.n)
				end
			end
			register(part, type, config.name, config.seconds, items, false)
		end
	end
end

function LootService.isEmpty(id: number): boolean
	local container = containers[id]
	return not container or #container.items == 0
end

function LootService.clear()
	for _, container in containers do
		if container.temporary then
			container.part:Destroy()
			if container.body then
				container.body:Destroy()
			end
		end
	end
	table.clear(containers)
end

local function place(kind: "Bag" | "Remains" | "Artifact", at: CFrame, items: { Stack }): Container
	local own: { Stack } = {}
	for _, stack in items do
		Inventory.add(own, nextUid, stack.id, stack.n, stack.dur, stack.bound, stack.mods)
	end
	local part: BasePart
	if kind == "Bag" then
		part = DropBag.make(at)
	else
		part = Instance.new("Part")
		part.Name = kind
		part.Size = if kind == "Artifact" then Vector3.new(1.2, 1.2, 1.2) else Vector3.new(2.4, 1.2, 1.6)
		part.Position = at.Position
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.Color = Color3.fromRGB(74, 70, 52)
		part.Material = if kind == "Artifact" then Enum.Material.Neon else Enum.Material.Fabric
	end
	part.Parent = workspace
	local config = Containers.Special[kind]
	return register(part, kind, config.name, config.seconds, own, true)
end

-- The bag on this spot of the ground that new things go into: close by, on the same floor and not behind a wall.
local function bagAt(spot: Vector3): Container?
	for _, container in containers do
		if container.type == "Bag" then
			local away = container.part.Position - spot
			if away.Magnitude <= BAG_MERGE_DISTANCE and math.abs(away.Y) <= BAG_MERGE_HEIGHT and Sight.sees(container.part, spot + EYE, characters()) then
				return container
			end
		end
	end
	return nil
end

local function bag(floor: CFrame, items: { Stack }, stays: boolean): Container
	local container = bagAt(floor.Position)
	if container then
		for _, stack in items do
			Inventory.add(container.items, nextUid, stack.id, stack.n, stack.dur, stack.bound, stack.mods)
		end
	else
		container = place("Bag", Bodies.lay(floor, math.random() * 2 * math.pi), items)
	end
	local found = container :: Container
	found.stays = found.stays or stays
	changed(found)
	return found
end

-- What a player drops. The bag lies on the floor under them until the match is over, also when it was emptied.
function LootService.drop(run: Runs.Run, items: { Stack }): Container
	return bag(Bodies.floor(run), items, true)
end

-- What the game itself leaves, `position` a little above the ground. A bag is gone once it is empty.
function LootService.spawn(kind: "Bag" | "Artifact", position: Vector3, items: { Stack }): Container?
	if #items == 0 then
		return nil
	end
	if kind == "Bag" then
		return bag(CFrame.new(position - Vector3.new(0, 0.6, 0)), items, false)
	end
	return place(kind, CFrame.new(position), items)
end

-- A dead player. This is there even with nothing in it, and stays when it was emptied.
function LootService.remains(position: Vector3, items: { Stack }, body: Model?): Container
	local container = place("Remains", CFrame.new(position + Vector3.new(0, 0.6, 0)), items)
	container.stays = true
	container.body = body
	if body then
		container.part.Transparency = 1
		body.Parent = workspace
	end
	dress(container)
	return container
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
	if not container.temporary or container.type == "Artifact" then
		run.found[taken.id] = (run.found[taken.id] or 0) + taken.n
	end
	-- In a developer's test raid nothing from the block can leave it.
	Inventory.add(run.items, run.nextUid, taken.id, taken.n, taken.dur, taken.bound or run.test, taken.mods)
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
		changed(container)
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
		dropped.bound = dropped.bound or run.test
		LootService.drop(run, { dropped })
		changed(container)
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
			Runs.unpouch(run, uid)
		end
		local dropped = Inventory.take(run.items, uid, amount) :: Stack
		LootService.drop(run, { dropped })
		Runs.checkHeld(run)
		Runs.sync(run)
		return true, nil
	end

	NetService.on("DropItem", function(player, uid: number)
		return drop(player, uid)
	end)
	NetService.on("SplitItem", drop)

	-- Makes two stacks of one. Nothing leaves the bag.
	NetService.on("SplitStack", function(player, uid: number, n: number)
		local run = Runs.get(player)
		if not run then
			return false, "NotReady"
		end
		if not Inventory.find(run.items, uid) then
			return false, "NotOwned"
		end
		if not Inventory.split(run.items, run.nextUid, uid, n) then
			return false, "NotAllowed"
		end
		Runs.sync(run)
		return true
	end)
end

return LootService
