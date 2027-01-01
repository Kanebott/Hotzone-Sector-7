--!strict
-- The life of a block: load it, let players in, run the clock, reset.
-- The clock starts with the first deployment, and the block resets as soon as nobody is left inside,
-- so a player in the hideout almost never has to wait.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Blocks = require(Shared.Config.Blocks)
local Containers = require(Shared.Config.Containers)
local Game = require(Shared.Config.Game)
local Items = require(Shared.Config.Items)
local ShopLogic = require(Shared.Logic.Shop)
local Zones = require(Shared.Config.Zones)
local Tutorial = require(Shared.Config.Tutorial)
local MapIntel = require(Shared.Logic.MapIntel)
local Loot = require(Shared.Logic.Loot)
local Mutants = require(Shared.Config.Mutants)
local Inventory = require(Shared.Logic.Inventory)
local Levels = require(Shared.Logic.Levels)
local loadout = require(Shared.Logic.Loadout)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local DataService = require(script.Parent.Parent.Services.DataService)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local SquadService = require(script.Parent.Parent.Services.SquadService)
local AnomalyService = require(script.Parent.AnomalyService)
local CombatService = require(script.Parent.CombatService)
local MutantService = require(script.Parent.MutantService)
local BlockLoader = require(script.Parent.BlockLoader)
local MapCrates = require(script.Parent.MapCrates)
local DoorService = require(script.Parent.DoorService)
local ExtractionService = require(script.Parent.ExtractionService)
local LobbyService = require(script.Parent.LobbyService)
local LootService = require(script.Parent.LootService)
local MateService = require(script.Parent.MateService)
local MovementGuard = require(script.Parent.MovementGuard)
local RadiationService = require(script.Parent.RadiationService)
local RunEnd = require(script.Parent.RunEnd)
local Runs = require(script.Parent.Runs)
local TutorialService = require(script.Parent.TutorialService)

local SPAWN_CANDIDATES = 4
local SWAP_DELAY = 1
local GROUP_SECONDS = 60 -- how long the starting point of a squad or a party waits for its members
-- Where each of a group stands, in studs from the spawn marker: enough for a full server.
local SPOTS = {
	{ 0, 0 }, { 5, 0 }, { -5, 0 }, { 0, 5 }, { 0, -5 }, { 5, 5 }, { -5, 5 },
	{ 5, -5 }, { -5, -5 }, { 10, 0 }, { -10, 0 }, { 0, 10 }, { 0, -10 },
	-- in between, for markers in a narrow place
	{ 2.5, 2.5 }, { -2.5, 2.5 }, { 2.5, -2.5 }, { -2.5, -2.5 }, { 7.5, 0 }, { -7.5, 0 }, { 0, 7.5 }, { 0, -7.5 },
}

local MatchService = {}

local status: "Ready" | "Active" | "Resetting" = "Resetting"
local block = ""
local loadedGate = 1 -- the gate that leads to the loaded block
local wanted: number? -- the gate where players wait for a departure
local swapping = false
local endsAt: number?
local extractions: { Types.ExtractionView } = {}
local entrances: { Vector3 } = {}
local spawns: { BasePart } = {}
local intel: Types.MapIntel? -- loot, places and lairs of this run
local shownCanDeploy = false
local single = false -- a run server: one run, no next block
type Start = { spawn: BasePart, at: number, used: number } -- used: the last spot taken
local starts: { [string]: Start } = {} -- by squad id and by party id

local function canDeploy(): boolean
	if status == "Active" then
		return (endsAt :: number) - workspace:GetServerTimeNow() >= Game.MinTimeToDeploy
	end
	return status == "Ready"
end

local function view(): Types.MatchView
	return {
		status = status,
		block = block,
		endsAt = endsAt,
		canDeploy = canDeploy(),
		alive = Runs.count(),
		extractions = extractions,
		entrances = entrances,
		intel = intel,
	}
end

local function broadcast()
	shownCanDeploy = canDeploy()
	NetService.sendAll("MatchSync", view())
end

function MatchService.sync(player: Player)
	NetService.send(player, "MatchSync", view())
end

local function positions(list: { Instance }?): { Vector3 }
	local found: { Vector3 } = {}
	local markers: { Instance } = list or {}
	for _, marker in markers do
		if marker:IsA("BasePart") then
			table.insert(found, marker.Position)
		elseif marker:IsA("Model") then
			local primary = marker.PrimaryPart
			table.insert(found, if primary then primary.Position else marker:GetPivot().Position)
		end
	end
	return found
end

local function loadBlock(gate: number?)
	local name, markers = BlockLoader.load(gate)
	workspace:SetAttribute("Training", gate == Tutorial.Gate) -- the training raid is always by day
	block = name
	local config = Blocks.Pool[name]
	loadedGate = gate or (if config then config.danger else 1)
	MutantService.scripted = gate == Tutorial.Gate
	table.clear(starts)
	spawns = (markers.PlayerSpawns or {}) :: any
	RadiationService.setup(markers) -- first, because loot depends on the zones
	if gate ~= Tutorial.Gate then
		MapCrates.setup(name, markers)
	end
	LootService.setup(markers)
	AnomalyService.setup(markers)
	extractions = ExtractionService.setup(markers)
	entrances = positions(markers.Entrances)
	-- Furniture is everywhere, so only real containers count as loot points and hiding places.
	local containers = {}
	for _, marker in (markers.Containers or {}) :: { Instance } do
		local kind = Containers.Types[marker:GetAttribute("Type") :: string]
		if not (kind and kind.furniture) then
			table.insert(containers, marker)
		end
	end
	markers.Containers = containers
	MutantService.setup(markers)
	TutorialService.setup(markers)
	local level = if config then config.danger else 1
	intel = MapIntel.build(RadiationService.areas(), positions(containers), positions(markers.MutantSpawns), function(position)
		local odds = Loot.odds(RadiationService.levelAt(position), level)
		return { odds.Common, odds.Uncommon, odds.Rare, odds.Legendary }
	end)
	DoorService.setup(markers)
	endsAt = nil
	status = "Ready"
	broadcast()
end

local function clearBlock()
	LootService.clear()
	DoorService.clear()
	BlockLoader.unload()
	intel = nil
end

local function reset()
	status = "Resetting"
	broadcast()
	MutantService.clear()
	task.wait(Game.ResetPause)
	if single then
		return -- everybody goes home and the server closes
	end
	clearBlock()
	loadBlock(wanted) -- whoever waited during the run gets a map of the same gate
end

-- Loads the block for the gate that is wanted, if it is not there yet. Only while nobody is inside.
local function swap()
	swapping = true
	while true do
		task.wait(SWAP_DELAY) -- a player who only tries out the gates does not load a map each time
		local gate = wanted
		if not gate or gate == loadedGate or status ~= "Ready" then
			break
		end
		status = "Resetting"
		broadcast()
		local ok, err = pcall(function()
			MutantService.clear()
			clearBlock()
			task.wait() -- lets the old block go before the new one comes
			loadBlock(gate)
		end)
		if not ok then
			warn(`[Match] map for gate {gate} failed: {err}`)
			clearBlock()
			loadBlock()
			break
		end
	end
	swapping = false
end

-- Whether somebody can stand at `spot`, reached from the marker's middle: no wall or crate between, floor below.
local function standable(middle: Vector3, spot: Vector3): boolean
	local ignore: { Instance } = {}
	for _, run in Runs.all() do
		if run.spawned and run.root.Parent then
			table.insert(ignore, run.root.Parent)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = true
	for _, height in { -2.5, 0 } do
		local from = middle + Vector3.new(0, height, 0)
		if workspace:Raycast(from, spot - middle, params) then
			return false
		end
	end
	local floor = workspace:Raycast(spot, Vector3.new(0, -8, 0), params)
	return floor ~= nil and math.abs(floor.Position.Y - (middle.Y - 3.5)) < 2
end

-- The next free spot around a group's marker. On the marker itself if there is no room around it.
local function beside(start: Start): CFrame
	local middle = start.spawn.CFrame + Vector3.new(0, start.spawn.Size.Y / 2 + 3.5, 0)
	for index = start.used + 1, #SPOTS do
		local at = middle * CFrame.new(SPOTS[index][1], 0, SPOTS[index][2])
		if standable(middle.Position, at.Position) then
			start.used = index
			return at
		end
	end
	start.used = 0 -- full: round again
	return middle
end

-- Of a few random edge spawns, the one farthest from other players. A squad, and everybody who left through the gate
-- together, start at the same one.
local function pickSpawn(squad: string?, party: string?): CFrame
	local keys: { string } = {}
	if squad then
		table.insert(keys, squad)
	end
	if party then
		table.insert(keys, party)
	end
	local start: Start? = nil
	for _, key in keys do
		local found = starts[key]
		if found and os.clock() - found.at < GROUP_SECONDS then
			start = found
			break
		end
	end
	if not start then
		local best: BasePart?
		local bestDistance = -1
		for _ = 1, SPAWN_CANDIDATES do
			local spawn = spawns[math.random(#spawns)]
			local nearest = math.huge
			for _, other in Runs.all() do
				if other.spawned then
					nearest = math.min(nearest, (other.root.Position - spawn.Position).Magnitude)
				end
			end
			if nearest > bestDistance then
				best, bestDistance = spawn, nearest
			end
		end
		start = { spawn = best :: BasePart, at = os.clock(), used = 0 }
	end
	for _, key in keys do
		starts[key] = start :: Start
	end
	return beside(start :: Start)
end

-- Yields. Returns false if the player left or the character did not load.
local function spawnCharacter(run: Runs.Run, health: number): boolean
	local player = run.player
	local at = pickSpawn(run.squad, run.party)
	pcall(function()
		player:RequestStreamAroundAsync(at.Position, 5)
	end)
	if not run.open then
		return false
	end
	LobbyService.takeOut(player)
	local old = player.Character
	player:LoadCharacterAsync()
	local character = player.Character
	if old and old ~= character then
		old:Destroy() -- never two bodies of one player
	end
	local root = character and character:WaitForChild("HumanoidRootPart", 10)
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not run.open or not character or not root or not humanoid then
		if character then
			character:Destroy()
		end
		return false
	end
	character:PivotTo(at)
	humanoid.MaxHealth = health
	humanoid.Health = health
	humanoid.BreakJointsOnDeath = false -- Bodies lays the body down
	run.root = root :: BasePart
	run.humanoid = humanoid
	run.spawned = true
	run.startedAt = os.clock()
	humanoid.Died:Connect(function()
		RunEnd.finish(run, "Died")
		broadcast()
	end)
	return true
end

-- Yields until the player stands in the block. Takes the gear out of the stash.
function MatchService.deploy(player: Player, request: any, party: string?): (boolean, string?)
	local data = DataService.get(player)
	if not data or not canDeploy() then
		return false, "NotReady"
	end
	if Runs.all()[player] then
		return false, "InRun"
	end
	if DataService.stored(data) > DataService.stashSlots(data) then
		return false, "StashFull"
	end

	local baseKg = Levels.carryKg(data.progression.level)
	local nextUid = DataService.uids(data)
	local gear, left, problem = loadout(DataService.stash(data), request, baseKg, nextUid)
	if not gear or not left then
		return false, problem
	end
	DataService.setStash(data, left)
	-- Insurance covers the most valuable gun that goes in.
	local insured: number? = nil
	local worth = 0
	for _, stack in gear do
		if not stack.bound and Items[stack.id].category == "weapon" and Items[stack.id].value > worth then
			insured, worth = stack.uid, Items[stack.id].value
		end
	end
	if insured and not ShopLogic.insure(data.shop, os.time()) then
		insured = nil
	end
	data.run = { id = `{game.JobId}-{nextUid()}`, items = Inventory.copy(gear), insured = insured }

	local run: Runs.Run = {
		player = player,
		squad = SquadService.id(player),
		party = party,
		startedAt = os.clock(),
		open = true,
		spawned = false,
		baseKg = baseKg,
		items = gear,
		nextUid = nextUid,
		bolts = Game.Bolts,
		pouch = {},
		insured = insured,
		charms = table.clone(data.shop.charms),
		skins = table.clone(data.shop.skins),
		opened = 0,
		xp = 0,
		rad = 0,
		zone = "Green",
		heat = 0,
		extraRad = 0,
		extract = 0,
		extracting = false,
		sprint = false,
		magazines = {},
		nextAttack = 0,
		stunnedUntil = 0,
		nextStep = 0,
		kills = 0,
		searched = 0,
		found = {},
		training = if loadedGate == Tutorial.Gate then "Steps" else nil,
		cooldowns = {},
		root = nil :: any, -- set by spawnCharacter
		humanoid = nil :: any,
	}
	Runs.set(player, run)
	if status == "Ready" then
		status = "Active"
		endsAt = workspace:GetServerTimeNow() + Game.RunLength
	end

	local ok, spawned = pcall(spawnCharacter, run, if data.radSickness then 100 * Zones.LastingSicknessHealth else 100)
	if not ok or not spawned then
		if not ok then
			warn(`[Match] spawn failed: {spawned}`)
		end
		RunEnd.refund(run)
		broadcast()
		return false, "NotReady"
	end
	Runs.loadAll(run)
	Runs.checkHeld(run)
	Runs.applySpeed(run)
	Runs.sync(run)
	DataService.sync(player)
	Analytics.onboarding(player, "spawn")
	if run.training then
		TutorialService.begin(run)
	end
	broadcast()
	return true
end

local function sendVitals(run: Runs.Run)
	local mask = Inventory.ofCategory(run.items, "mask")
	NetService.send(run.player, "VitalsSync", {
		rad = run.rad,
		zone = run.zone,
		heat = run.heat,
		needle = run.needle,
		filter = if mask then mask.dur else nil,
		extract = if run.extracting then math.max(0, ExtractionService.seconds(run) - run.extract) else nil,
		pull = run.pull,
		stunned = Runs.stunned(run),
		safe = CombatService.isSafe(run),
	} :: Types.Vitals)
end

local function stepRun(run: Runs.Run, dt: number)
	if not run.root.Parent then
		-- The character is gone without dying, for example after falling out of the world.
		RunEnd.finish(run, "Died")
		broadcast()
		return
	end
	MovementGuard.step(run, dt)
	if run.humanoid.FloorMaterial ~= Enum.Material.Air then
		run.ground = run.root.Position
	end
	AnomalyService.step(run)
	RadiationService.step(run, dt)
	if not run.open or run.humanoid.Health <= 0 then
		return -- Humanoid.Died settles the run
	end
	Runs.stepChannel(run)
	LootService.step(run)
	Runs.applySpeed(run)
	ExtractionService.step(run, dt)
	if run.open then
		TutorialService.step(run)
		sendVitals(run)
	else
		broadcast()
	end
end

local function step(dt: number)
	if status ~= "Active" then
		return
	end
	if loadedGate == Tutorial.Gate and not canDeploy() then
		endsAt = workspace:GetServerTimeNow() + Game.RunLength -- training has no time limit
		broadcast()
	end
	local timeUp = workspace:GetServerTimeNow() >= (endsAt :: number)
	for _, run in table.clone(Runs.all()) do
		if run.spawned then
			-- One broken run must not stop the others.
			local ok, err = pcall(function()
				if timeUp then
					RunEnd.finish(run, "Died", "TimeUp")
				else
					stepRun(run, dt)
				end
			end)
			if not ok then
				warn(`[Match] {run.player.Name}: {err}`)
			end
		end
	end
	ExtractionService.signal()
	MateService.send()
	if Runs.count() == 0 and not (single and canDeploy()) then
		reset()
	elseif shownCanDeploy ~= canDeploy() then
		broadcast()
	end
end

-- Leaving during a run counts as death, otherwise quitting would be a free way out.
function MatchService.leave(player: Player)
	local run = Runs.all()[player]
	if run then
		-- The tutorial starts once: whoever leaves the game in the middle of it is not sent again.
		local data = DataService.get(player)
		if run.training and data and data.tutorial == 0 then
			data.tutorial = 2
		end
		if run.spawned then
			RunEnd.finish(run, "Died", "Left")
		else
			RunEnd.refund(run)
		end
		broadcast()
	end
end

function MatchService.isInRun(player: Player): boolean
	return Runs.all()[player] ~= nil
end

-- What the gate of the loaded block shows.
function MatchService.gate(): (number, Types.GateInfo)
	return loadedGate,
		{
			status = if status == "Resetting" then "Resetting" elseif canDeploy() then "Open" else "Late",
			block = block,
			inside = Runs.count(),
			endsAt = endsAt,
		}
end

-- Lobby and runs on one server. During a run only its gate is open. Otherwise every gate is, until somebody waits at
-- one: the block is then loaded for that gate, so the others close.
function MatchService.gateInfo(gate: number): Types.GateInfo
	local _, info = MatchService.gate()
	if status == "Active" then
		return if gate == loadedGate then info else { status = "Closed", inside = 0 }
	elseif wanted and gate ~= wanted then
		return { status = "Closed", inside = 0 }
	elseif status == "Resetting" and not swapping then
		return { status = "Resetting", inside = 0 }
	end
	return { status = "Open", block = if status == "Ready" and gate == loadedGate then block else nil, inside = 0 }
end

-- Somebody waits at this gate, or nobody waits any more (nil).
function MatchService.want(gate: number?)
	wanted = gate
	if gate and not swapping and status == "Ready" and gate ~= loadedGate then
		task.spawn(swap)
	end
end

function MatchService.isLoaded(gate: number): boolean
	return status ~= "Resetting" and loadedGate == gate
end

-- Run servers: loads a block for the first player who arrives.
function MatchService.open(gate: number)
	if block == "" then
		loadBlock(gate)
	end
end

-- With `oneRun` the block is loaded by MatchService.open, and there is no second one.
function MatchService.start(oneRun: boolean)
	single = oneRun
	NetService.on("SetSprint", function(player, sprint: boolean)
		local run = Runs.get(player)
		if run then
			run.sprint = sprint
			Runs.applySpeed(run)
		end
	end)
	game:BindToClose(function()
		for _, run in table.clone(Runs.all()) do
			RunEnd.refund(run)
		end
	end)

	if not single then
		loadBlock()
	end
	task.spawn(function()
		while true do
			local dt = task.wait(Mutants.Tick)
			if status == "Active" then
				local seconds = Game.RunLength - ((endsAt :: number) - workspace:GetServerTimeNow())
				local ok, err = pcall(function()
					MutantService.step(dt, seconds)
				end)
				if not ok then
					warn(`[Mutants] {err}`)
				end
			end
		end
	end)
	task.spawn(function()
		while true do
			step(task.wait(Game.Tick))
		end
	end)
end

return MatchService
