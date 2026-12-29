--!strict
-- The life of a block: load it, let players in, run the clock, reset.
-- The clock starts with the first deployment, and the block resets as soon as nobody is left inside,
-- so a player in the hideout almost never has to wait.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Zones = require(Shared.Config.Zones)
local Weapons = require(Shared.Config.Weapons)
local Extraction = require(Shared.Config.Extraction)
local Mutants = require(Shared.Config.Mutants)
local Inventory = require(Shared.Logic.Inventory)
local Levels = require(Shared.Logic.Levels)
local loadout = require(Shared.Logic.Loadout)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local DataService = require(script.Parent.Parent.Services.DataService)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local AnomalyService = require(script.Parent.AnomalyService)
local CombatService = require(script.Parent.CombatService)
local MutantService = require(script.Parent.MutantService)
local BlockLoader = require(script.Parent.BlockLoader)
local DoorService = require(script.Parent.DoorService)
local ExtractionService = require(script.Parent.ExtractionService)
local LootService = require(script.Parent.LootService)
local MovementGuard = require(script.Parent.MovementGuard)
local RadiationService = require(script.Parent.RadiationService)
local RunEnd = require(script.Parent.RunEnd)
local Runs = require(script.Parent.Runs)

local SPAWN_CANDIDATES = 4

local MatchService = {}

local status: "Ready" | "Active" | "Resetting" = "Resetting"
local block = ""
local endsAt: number?
local extractions: { Types.ExtractionView } = {}
local spawns: { BasePart } = {}
local shownCanDeploy = false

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
	}
end

local function broadcast()
	shownCanDeploy = canDeploy()
	NetService.sendAll("MatchSync", view())
end

function MatchService.sync(player: Player)
	NetService.send(player, "MatchSync", view())
end

local function loadBlock()
	local name, markers = BlockLoader.load()
	block = name
	spawns = (markers.PlayerSpawns or {}) :: any
	RadiationService.setup(markers) -- first, because loot depends on the zones
	LootService.setup(markers)
	AnomalyService.setup(markers)
	extractions = ExtractionService.setup(markers)
	MutantService.setup(markers)
	DoorService.setup(markers)
	endsAt = nil
	status = "Ready"
	broadcast()
end

local function reset()
	status = "Resetting"
	broadcast()
	MutantService.clear()
	task.wait(Game.ResetPause)
	LootService.clear()
	DoorService.clear()
	BlockLoader.unload()
	loadBlock()
end

-- Of a few random edge spawns, the one farthest from other players.
local function pickSpawn(): CFrame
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
	local spawn = best :: BasePart
	return spawn.CFrame + Vector3.new(0, spawn.Size.Y / 2 + 3.5, 0)
end

-- Yields. Returns false if the player left or the character did not load.
local function spawnCharacter(run: Runs.Run, health: number): boolean
	local player = run.player
	local at = pickSpawn()
	pcall(function()
		player:RequestStreamAroundAsync(at.Position, 5)
	end)
	if not run.open then
		return false
	end
	player:LoadCharacterAsync()
	local character = player.Character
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

local function deploy(player: Player, request: any): (boolean, string?)
	local data = DataService.get(player)
	if not data or not canDeploy() then
		return false, "NotReady"
	end
	if Runs.all()[player] then
		return false, "InRun"
	end
	if #DataService.stash(data) > DataService.stashSlots(data) then
		return false, "StashFull"
	end

	local baseKg = Levels.carryKg(data.progression.level)
	local nextUid = DataService.uids(data)
	local gear, left, problem = loadout(DataService.stash(data), request, baseKg, nextUid)
	if not gear or not left then
		return false, problem
	end
	DataService.setStash(data, left)
	data.run = { id = `{game.JobId}-{nextUid()}`, items = Inventory.copy(gear) }

	local run: Runs.Run = {
		player = player,
		startedAt = os.clock(),
		open = true,
		spawned = false,
		baseKg = baseKg,
		items = gear,
		nextUid = nextUid,
		bolts = Game.Bolts,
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
	for _, stack in table.clone(run.items) do
		if Weapons.Types[stack.id] then
			Runs.load(run, stack)
		end
	end
	Runs.checkHeld(run)
	Runs.applySpeed(run)
	Runs.sync(run)
	DataService.sync(player)
	Analytics.onboarding(player, "spawn")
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
		extract = if run.extracting then math.max(0, Extraction.HoldSeconds - run.extract) else nil,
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
		sendVitals(run)
	else
		broadcast()
	end
end

local function step(dt: number)
	if status ~= "Active" then
		return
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
	if Runs.count() == 0 then
		reset()
	elseif shownCanDeploy ~= canDeploy() then
		broadcast()
	end
end

-- Leaving during a run counts as death, otherwise quitting would be a free way out.
function MatchService.leave(player: Player)
	local run = Runs.all()[player]
	if run then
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

function MatchService.start()
	NetService.on("RequestDeploy", deploy)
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

	loadBlock()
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
