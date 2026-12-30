--!strict
-- The training run: which step a player is at, whether it is done, and what the guide on the screen points to.
-- The run itself is a normal one behind gate 0 (MatchService); the steps are in Config/Tutorial.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Tutorial = require(Shared.Config.Tutorial)
local Weapons = require(Shared.Config.Weapons)
local Attachments = require(Shared.Logic.Attachments)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local DataService = require(script.Parent.Parent.Services.DataService)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local AnomalyService = require(script.Parent.AnomalyService)
local BlockLoader = require(script.Parent.BlockLoader)
local LobbyService = require(script.Parent.LobbyService)
local LootService = require(script.Parent.LootService)
local MutantService = require(script.Parent.MutantService)
local Runs = require(script.Parent.Runs)

local NEAR = 14 -- studs from a marker that count as there
local MOVED = 0.5 -- studs in one tick
local RELOAD_ROUNDS = 5
local RAD = 40 -- % at the start of the step about Rad-Away
local MUTANT_HEALTH = 0.6 -- share of the normal health
local FOLLOW = 3 -- studs the target moves before the client hears of it
local RETRY = 45 -- seconds after a departure that did not work

type Guide = {
	index: number,
	since: number,
	advanceAt: number?, -- the step is done, the next one starts then
	count: number,
	opened: boolean, -- the client says its window is open
	from: { rad: number, kills: number, ping: number }, -- how things were when the step began
	last: Vector3?,
	ran: boolean,
	mutant: MutantService.Mutant?,
	sent: Types.GuideTarget?,
}

local TutorialService = {}

local places: { [string]: Vector3 } = {}
local guides: { [Runs.Run]: Guide } = {}
local depart: ((player: Player) -> ())?
local greeted: { [Player]: boolean } = {}
local leaving: { [Player]: boolean } = {}

-- The run -----------------------------------------------------------------------------------------------------

function TutorialService.setup(markers: BlockLoader.Markers)
	table.clear(places)
	table.clear(guides)
	for _, name in { "Guide", "Anomalies", "Extractions", "Containers" } do
		for _, marker in (markers[name] or {}) :: { Instance } do
			local part = if marker:IsA("Model") then marker.PrimaryPart else marker :: BasePart
			if part then
				places[if name == "Guide" then marker.Name else name] = places[name] or part.Position
			end
			if name == "Containers" and marker:GetAttribute("Type") == "Crate" and part then
				places.Crate = part.Position
			end
		end
	end
end

local function lootValue(run: Runs.Run): number
	local own: { Types.Stack } = {}
	for _, stack in run.items do
		if not stack.bound then
			table.insert(own, stack)
		end
	end
	return Inventory.value(own)
end

local function has(run: Runs.Run, id: string): boolean
	for _, stack in run.items do
		if stack.id == id then
			return true
		end
	end
	return false
end

-- Free gear for a step that cannot go on without it.
local function supply(run: Runs.Run, id: string, n: number)
	Inventory.add(run.items, run.nextUid, id, n, nil, true)
	Runs.sync(run)
end

-- Free rounds for the gun in hand, if it has none left in the bag.
local function restock(run: Runs.Run)
	local held = Runs.held(run)
	local weapon = held and Weapons.Types[held.id]
	if weapon and weapon.ammo and Runs.rounds(run, held) == 0 then
		supply(run, weapon.ammo, RELOAD_ROUNDS)
	end
end

-- Rounds that fit and rounds that are in. A knife is always loaded.
local function magazine(run: Runs.Run): (number, number)
	local held = Runs.held(run)
	local size = held and (Attachments.weapon(held) :: Weapons.Weapon).magazine or 0
	local loaded = held and run.magazines[held.uid]
	return size, if loaded then loaded.own + loaded.bound else 0
end

local function near(run: Runs.Run, place: string): boolean
	local at = places[place]
	if not at then
		return true
	end
	local offset = at - run.root.Position
	return Vector3.new(offset.X, 0, offset.Z).Magnitude <= NEAR
end

-- What a step prepares when it begins.
local ENTER: { [string]: (run: Runs.Run, guide: Guide) -> () } = {
	Reload = function(run)
		restock(run)
	end,
	Heal = function(run, guide)
		run.rad = math.max(run.rad, RAD)
		guide.from.rad = run.rad
		if not has(run, "RadAway") then
			supply(run, "RadAway", 1)
		end
	end,
	Exit = function(run)
		run.training = "Exit" -- from here on the exit works
	end,
}

-- Called every tick; true once the step is done.
local CHECK: { [string]: (run: Runs.Run, guide: Guide) -> boolean } = {
	Walk = function(run)
		return near(run, "Walk")
	end,
	Move = function(run, guide)
		local last = guide.last or run.root.Position
		guide.last = run.root.Position
		local moved = (run.root.Position - last).Magnitude > MOVED
		if run.sprint and moved and not run.crouch then
			guide.ran = true
		end
		guide.count = if guide.ran then 1 else 0
		if guide.ran and run.crouch then
			guide.count = 2
		end
		return guide.count == 2
	end,
	Search = function(run)
		return run.viewing ~= nil or lootValue(run) > 0
	end,
	Loot = function(run)
		return lootValue(run) > 0 and (run.viewing == nil or LootService.isEmpty(run.viewing))
	end,
	Bag = function(_, guide)
		return guide.opened
	end,
	Ping = function(run, guide)
		return (run.cooldowns.ping or 0) > guide.from.ping
	end,
	Bolt = function(run)
		if run.bolts <= 0 then
			run.bolts = 1
			Runs.sync(run)
		end
		return AnomalyService.isTriggered()
	end,
	Shoot = function(run, guide)
		if run.kills > guide.from.kills then
			return true
		end
		local mutant = guide.mutant
		if places.Mutant and (not mutant or mutant.health <= 0 or MutantService.all()[mutant.id] ~= mutant) then
			local spawned = MutantService.spawn("BlindOne", places.Mutant, 1)[1]
			spawned.health *= MUTANT_HEALTH
			guide.mutant = spawned
		end
		local size, loaded = magazine(run)
		if size > 0 and loaded == 0 then
			restock(run)
		end
		return false
	end,
	Reload = function(run)
		local size, loaded = magazine(run)
		return loaded >= size or loaded > 0 and Runs.rounds(run, Runs.held(run)) == 0
	end,
	Heal = function(run, guide)
		return run.rad <= guide.from.rad - 10
	end,
	Map = function(_, guide)
		return guide.opened
	end,
	Exit = function(run)
		return run.extracting
	end,
	Hold = function()
		return false -- ends with the run
	end,
}

local TARGETS: { [string]: string } = {
	Walk = "Walk",
	Search = "Crate",
	Bolt = "Anomalies",
	Exit = "Extractions",
	Hold = "Extractions",
}

local function target(id: string, guide: Guide): Types.GuideTarget?
	local mutant = guide.mutant
	if id == "Shoot" and mutant and mutant.health > 0 then
		return { position = mutant.position + Vector3.new(0, mutant.config.height * 2, 0), enemy = true }
	end
	local at = TARGETS[id] and places[TARGETS[id]]
	return if at then { position = at, enemy = false } else nil
end

local function send(run: Runs.Run, guide: Guide)
	local step = Tutorial.Steps[guide.index]
	guide.sent = target(step.id, guide)
	NetService.send(run.player, "GuideSync", {
		step = guide.index,
		count = guide.count,
		done = guide.advanceAt ~= nil,
		target = guide.sent,
	} :: Types.GuideView)
end

local function enter(run: Runs.Run, guide: Guide, index: number)
	guide.index = index
	guide.since = os.clock()
	guide.advanceAt = nil
	guide.count = 0
	guide.opened = false
	guide.from = { rad = run.rad, kills = run.kills, ping = run.cooldowns.ping or 0 }
	local prepare = ENTER[Tutorial.Steps[index].id]
	if prepare then
		prepare(run, guide)
	end
	send(run, guide)
	Analytics.custom(run.player, "tutorial_step", index, { Tutorial.Steps[index].id })
end

function TutorialService.begin(run: Runs.Run)
	local guide: Guide = {
		index = 1,
		since = 0,
		count = 0,
		opened = false,
		from = { rad = 0, kills = 0, ping = 0 },
		ran = false,
	}
	guides[run] = guide
	enter(run, guide, 1)
end

-- After everything else in a tick, while the run is open.
function TutorialService.step(run: Runs.Run)
	local guide = guides[run]
	if not guide then
		return
	end
	local now = os.clock()
	if guide.advanceAt then
		if now >= guide.advanceAt then
			enter(run, guide, guide.index + 1)
		end
		return
	end
	local step = Tutorial.Steps[guide.index]
	local count = guide.count
	if CHECK[step.id](run, guide) and guide.index < #Tutorial.Steps then
		guide.advanceAt = math.max(now + Tutorial.DoneSeconds, guide.since + Tutorial.ReadSeconds)
		send(run, guide)
		return
	end
	local at, sent = target(step.id, guide), guide.sent
	local moved = at and (not sent or (at.position - sent.position).Magnitude > FOLLOW) or not at and sent ~= nil
	if moved or guide.count ~= count then
		send(run, guide)
	end
end

function TutorialService.sync(player: Player)
	for run, guide in guides do
		if run.player == player and run.open then
			send(run, guide)
		end
	end
end

-- The depot ---------------------------------------------------------------------------------------------------

local function train(player: Player)
	local go = depart
	if not go or leaving[player] or not greeted[player] or not DataService.needsTraining(player) then
		return
	end
	leaving[player] = true
	local ok, err: any = pcall(function(): any
		go(player)
		return nil
	end)
	leaving[player] = nil
	if not ok then
		warn(`[Tutorial] {player.Name}: {err}`)
	end
	task.delay(RETRY, function()
		-- Still here: the journey failed. The guide keeps its button.
		if greeted[player] and LobbyService.isHere(player) and not DataService.isTravelling(player) then
			TutorialService.welcome(player)
		end
	end)
end

-- A player stands in the depot and can see it. New ones are sent to training; who comes back from it is told what now.
function TutorialService.welcome(player: Player)
	local data = DataService.get(player)
	if not data or not depart then
		return
	end
	if DataService.needsTraining(player) then
		local first = not greeted[player]
		greeted[player] = true
		NetService.send(player, "GuideSync", { lobby = "Hello", seconds = if first then Tutorial.HelloSeconds else nil } :: Types.GuideView)
		if first then
			task.delay(Tutorial.HelloSeconds, train, player)
		end
	elseif data.tutorial == 1 then
		data.tutorial = 2
		NetService.send(player, "GuideSync", { lobby = "Home" } :: Types.GuideView)
	end
end

function TutorialService.leave(player: Player)
	greeted[player] = nil
	leaving[player] = nil
end

-- `go` brings a player from the depot to the training run; it may yield. Run servers have none.
function TutorialService.start(go: ((player: Player) -> ())?)
	depart = go
	NetService.on("GuideStep", function(player, index: number)
		local run = Runs.get(player)
		local guide = run and guides[run]
		if guide and guide.index == index and Tutorial.Steps[index].client then
			guide.opened = true
		end
	end)
	NetService.on("StartTraining", train)
end

return TutorialService
