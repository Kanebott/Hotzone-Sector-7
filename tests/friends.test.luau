-- Friend XP against the real server scripts, once on a lobby-and-run server and once on a run server.
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3, CF = roblox.Vector3, roblox.CFrame
local map, part = process.args[1], process.args[2] or "combined"
local RUN = 222

World.mount(map)
World.flat = true
if part == "run" then
	World.studio = false
	World.game.PlaceId = RUN
	local places = World.game:GetService("ReplicatedStorage").Shared.Config.Places
	rawset(places, "_source", (places._source:gsub("Lobby = %d+", "Lobby = 111"):gsub("Run = %d+", `Run = {RUN}`)))
end
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local Shared = World.game:GetService("ReplicatedStorage").Shared
local DataService = run(server.Services.DataService)
local ProgressionService = run(server.Services.ProgressionService)
local Friends = run(Shared.Logic.Friends)
World.advance(1)

local function friends(a, b)
	World.friends[`{math.min(a, b)}:{math.max(a, b)}`] = true
end
local function join(id)
	local player = World.join(id)
	World.enter(player)
	World.advance(1.5)
	return player
end
local function count(player)
	return player:GetAttribute("Friends")
end
friends(1, 2)
friends(1, 4)
friends(1, 5)

if part == "run" then
	Check.equal(World.workspace:GetAttribute("Role"), "Run", "a run server")
	local a, b = join(1), join(2)
	Check.that(count(a) == 1 and count(b) == 1, "both count a friend")
	World.leave(b)
	World.advance(1)
	Check.equal(count(a), 1, "a friend who left still counts")
	Check.equal(select(2, ProgressionService.addXp(a, 100)), 125, "and the bonus stays")
	join(2)
	Check.equal(count(a), 1, "coming back does not count twice")
	World.friendDelay = 5
	local d = join(4)
	World.leave(d)
	World.advance(8)
	Check.equal(count(a), 2, "a friend who left before Roblox answered was here all the same")
else
	Check.equal(Friends.multiplier(0), 1, "nobody: no bonus")
	for friendsHere, multiplier in { 1.25, 1.5, 1.75, 2, 2, 2 } do
		Check.equal(Friends.multiplier(friendsHere), multiplier, `{friendsHere} friends`)
	end
	Check.equal(Friends.text(1.25), "x1.25", "written")
	Check.equal(Friends.text(2), "x2", "written without a zero")

	local a, b, c = join(1), join(2), join(3)
	Check.equal(count(a), 1, "a has a friend here")
	Check.equal(count(b), 1, "and so has b")
	Check.equal(count(c), 0, "c has none")
	Check.equal(World.friendChecks, 3, "every pair is asked about once")

	local rubles = DataService.get(a).currencies.rubles
	Check.equal(select(2, ProgressionService.addXp(a, 100)), 125, "a quarter more XP")
	Check.equal(select(2, ProgressionService.addXp(a, 25)), 31, "rounded down")
	Check.equal(select(2, ProgressionService.addXp(c, 100)), 100, "nothing more without friends")
	Check.equal(DataService.get(a).currencies.rubles, rubles, "rubles are never multiplied")

	World.friendsError = true
	local d = join(4)
	World.friendsError = false
	Check.equal(count(d), 0, "a failed check counts as no friends")
	Check.equal(count(a), 1, "for both")
	World.leave(d)
	World.advance(1)
	d = join(4)
	Check.equal(count(a), 2, "after joining again it is asked anew")

	World.leave(b)
	World.advance(1)
	Check.equal(count(a), 1, "in the lobby a friend who left does not count")
	World.friendDelay = 5
	local e = join(5)
	World.leave(e)
	World.advance(8)
	Check.equal(count(a), 1, "nor one who left before Roblox answered")
	World.friendDelay = 0.1
	b = join(2)
	Check.equal(count(a), 2, "back again")

	-- The XP on the result screen is the XP really given --------------------------------------------------------
	local Levels = run(Shared.Logic.Levels)
	local Containers = run(Shared.Config.Containers)
	local Progression = run(Shared.Config.Progression)
	local Mutants = run(Shared.Config.Mutants)
	local Runs = run(server.Systems.Runs)
	local RunEnd = run(server.Systems.RunEnd)
	local MutantService = run(server.Systems.MutantService)
	MutantService.step = function() end
	local function total(player)
		local progression = DataService.get(player).progression
		local xp = progression.xp
		for level = 1, progression.level - 1 do
			xp += Levels.needed(level)
		end
		return xp
	end
	World.request(a, "ClientReady")
	World.advance(1)
	local before = total(a)
	Check.that(World.request(a, "RequestDeploy", { rookie = true, items = {} }), "a deploys")
	World.advance(3)
	local raid = Runs.get(a)

	local container = World.workspace.Placeholder.Markers.Containers:GetChildren()[1]
	local goal = container.PrimaryPart.Position + V3.new(0, 1, 5)
	-- Small steps, like a real walk, so the movement guard has nothing to say.
	while (raid.root.Position - goal).Magnitude > 0.1 do
		local offset = goal - raid.root.Position
		raid.root.CFrame = CF.new(raid.root.Position + offset.Unit * math.min(offset.Magnitude, 5))
		World.advance(0.25)
		raid.rad, raid.humanoid.Health = 0, 100
	end
	container.PrimaryPart.ProximityPrompt.Triggered.fire(a)
	World.advance(10)
	local searched = raid.xp
	local plain, furniture = Containers.XpPerContainer, Containers.XpPerFurniture
	Check.that(searched == math.floor(plain * 1.5) or searched == math.floor(furniture * 1.5), `a search counts with the bonus, got {searched}`)

	local mutant = MutantService.spawn("BlindOne", raid.root.Position + V3.new(0, 0, 60), 1)[1]
	MutantService.hurt(mutant.id, 1e6, raid)
	Check.equal(raid.xp - searched, math.floor(Mutants.Types.BlindOne.xp * 1.5), "a kill too")

	local earned = raid.xp
	RunEnd.finish(raid, "Extracted")
	World.advance(1)
	local debrief = a.received.RunEnded
	Check.equal(debrief.xp, total(a) - before, "the result screen shows the XP really given")
	Check.equal(debrief.xp, earned + math.floor((Progression.ExtractionXp + math.floor(debrief.lootValue * Progression.XpPerLootValue)) * 1.5), "once each, not twice")
	Check.equal(debrief.friends, 2, "and how many friends counted")

	local result = process.exec("lune", { "run", "tests/friends.test.luau", map, "run" })
	print((result.stdout:gsub("%s+$", "")))
	Check.that(result.ok, `run server: {result.stderr:sub(1, 600)}`)
end

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish(`friends ({part})`)
