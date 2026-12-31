-- Stage 2: lobby and runs on separate servers. Each server is a process of its own; what survives between them
-- (saves, MemoryStore, teleport options) is handed on as a file, like Roblox does it.
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")
local Check = require("./check")
local World = require("./world")

local map, part, file = process.args[1], process.args[2] or "lobby", process.args[3]
local LOBBY, RUN, START = 111, 222, 333 -- the players come from a start place that is not the lobby place
local ROOKIE = { rookie = true, items = {} }

World.mount(map)
World.flat = true
World.studio = false
local state = if file then serde.decode("json", fs.readFile(file)) else { saves = {}, memory = {} }
World.saves, World.memory = state.saves, state.memory
World.game.PlaceId = if part == "run" then RUN else START
World.game.PrivateServerId = state.server or ""

-- The place ids as Kane will fill them in.
local places = World.game:GetService("ReplicatedStorage").Shared.Config.Places
local source = fs.readFile("src/shared/Config/Places.luau"):gsub("Lobby = %d+", `Lobby = {LOBBY}`):gsub("Run = %d+", `Run = {RUN}`)
rawset(places, "_source", source)
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local DataService = run(server.Services.DataService)
World.advance(1)

local function join(id, teleportData)
	local player = World.join(id)
	player.teleportData = teleportData
	World.enter(player)
	World.advance(1.5)
	World.request(player, "ClientReady")
	return player
end
local function hand(name, extra)
	local path = `{map}.{part}-{name}.json`
	extra.saves, extra.memory = World.saves, World.memory
	fs.writeFile(path, serde.encode("json", extra))
	local result = process.exec("lune", { "run", "tests/travel.test.luau", map, name, path })
	print((result.stdout:gsub("%s+$", "")))
	Check.that(result.ok, `{name} server: {result.stderr:sub(1, 600)}`)
	fs.removeFile(path)
end

if part == "lobby" then
	Check.equal(World.workspace:GetAttribute("Role"), "Lobby", "a server of the start place is a lobby")
	Check.that(not World.workspace:FindFirstChild("Placeholder"), "a lobby loads no map")
	local a, b, c = join(1), join(2), join(3)
	for number = 1, 4 do
		Check.equal(a.received.GateSync[number].info.status, "Open", `gate {number} is open`)
	end
	World.request(a, "InviteSquad", 2)
	World.request(b, "AnswerSquad", true)
	World.request(a, "BuyItems", { { id = "MaskT1", n = 1 } })
	local mask = a.received.ProfileSync.stash[1]
	Check.that(World.request(a, "JoinGate", 3, { rookie = true, items = { { uid = mask.uid, n = 1 } } }), "a at gate 3")
	Check.that(World.request(b, "JoinGate", 3, ROOKIE), "b at gate 3")
	Check.that(World.request(c, "JoinGate", 2, ROOKIE), "c at gate 2 at the same time")
	World.advance(21)
	Check.equal(#World.teleports, 2, "two journeys")
	local trip = World.teleports[1]
	if #trip.players ~= 2 then
		trip = World.teleports[2]
	end
	Check.equal(trip.place, RUN, "to the run place")
	Check.equal(#trip.players, 2, "a and b together")
	Check.equal(trip.options.TeleportData, nil, "nothing about the gear is visible to clients")
	Check.equal(#DataService.stash(DataService.get(a)), 1, "the mask is still in the stash")
	Check.equal(select(2, World.request(a, "SellItems", { { uid = mask.uid, n = 1 } })), "Busy", "but cannot be sold any more")
	Check.equal(a.received.Travel, "Sewer Hatch", "the client shows the journey")
	Check.equal(a.received.Cutscene.block, nil, "a new run's map is not known here: the gate shot plays")

	-- A journey that fails
	World.teleportError = "no servers"
	local d = join(4)
	World.request(d, "JoinGate", 1, ROOKIE)
	World.advance(25)
	Check.equal(d.received.Notice, "DepartureFailed", "a failed journey is reported")
	Check.that(not DataService.isTravelling(d), "and the player can go on")
	Check.that(World.request(d, "BuyItems", { { id = "Bandage", n = 1 } }), "for example buy something")
	World.teleportError = nil
	local expected = 0
	for _, err in table.clone(World.errors) do
		if err:find("no servers", 1, true) then
			expected += 1
			table.remove(World.errors, table.find(World.errors, err))
		end
	end
	Check.equal(expected, 3, "after three tries")

	-- A run that other lobbies can join
	World.memory.Runs4 = { ["other-run"] = { value = { inside = 5, endsAt = World.workspace:GetServerTimeNow() + 800, block = "Hospital" } } }
	World.memory.Runs1 = { ["old-run"] = { value = { inside = 2, endsAt = World.workspace:GetServerTimeNow() + 200, block = "School" } } }
	World.advance(11)
	Check.equal(d.received.GateSync[4].info.inside, 5, "the sign shows the running run")
	Check.equal(d.received.GateSync[4].info.block, "Hospital", "and its map")
	Check.equal(d.received.GateSync[1].info.inside, 0, "a run that is nearly over is not offered")
	World.request(d, "JoinGate", 4, ROOKIE)
	World.advance(26) -- countdown, then 8.7 s of the ride to the Hospital
	Check.equal(World.teleports[#World.teleports].options.ReservedServerId, "other-run", "latecomers join it")
	Check.equal(d.received.Cutscene.block, "Hospital", "after the ride to its map")
	Check.equal(World.memory.Tickets[`other-run/{d.UserId}`].value.ride, true, "which the run server does not repeat")
	World.memory.Runs4, World.memory.Runs1 = nil, nil

	World.leave(a)
	World.leave(b)
	World.advance(1)
	hand("run", { server = trip.options.ReservedServerId })
elseif part == "run" then
	Check.equal(World.workspace:GetAttribute("Role"), "Run", "a server of the run place plays a run")
	Check.that(not World.workspace:FindFirstChild("Lobby"), "without a depot")
	run(server.Systems.MutantService).step = function() end
	local Runs = run(server.Systems.Runs)
	local RunEnd = run(server.Systems.RunEnd)
	local a, b = join(1), join(2)
	World.advance(2)
	Check.that(Runs.get(a) and Runs.get(b), "both are in the block")
	Check.equal(a:GetAttribute("Squad") ~= nil and a:GetAttribute("Squad"), b:GetAttribute("Squad"), "still a squad")
	Check.equal(#DataService.stash(DataService.get(a)), 0, "now the mask left the stash")
	local carried = 0
	for _, stack in Runs.get(a).items do
		carried += if stack.id == "MaskT1" then 1 else 0
	end
	Check.equal(carried, 1, "a carries it")
	World.advance(11)
	local entry = World.memory.Runs3 and World.memory.Runs3[World.game.PrivateServerId]
		or World.memory.Runs1 and World.memory.Runs1[World.game.PrivateServerId]
	Check.equal(entry and entry.value.inside, 2, "the lobbies are told")

	local stranger = join(9)
	World.advance(8)
	Check.equal(World.teleports[1].players[1], stranger, "without a ticket: straight to the lobby")
	Check.equal(World.teleports[1].place, LOBBY, "the lobby place")

	RunEnd.finish(Runs.get(a), "Extracted")
	World.advance(1)
	Check.equal(#DataService.stash(DataService.get(a)), 1, "the mask is home")
	World.request(a, "ReturnToLobby")
	World.advance(1)
	local trip = World.teleports[2]
	Check.equal(trip.players[1], a, "a travels back")
	Check.equal(trip.place, START, "to the place a came from")
	Check.equal(trip.options.TeleportData.gate, 3, "to gate 3")
	Check.equal(trip.options.TeleportData.block, "Placeholder", "saying which map a comes from")
	Check.equal(trip.options.ServerInstanceId, "test", "into the very server the group left")
	World.leave(a)
	Runs.get(b).humanoid.Health = 0
	World.advance(50)
	Check.equal(World.teleports[3].options.TeleportData.died, true, "b follows alone after the result screen")
	Check.equal(World.teleports[3].options.ServerInstanceId, "test", "to the same server as a")
	World.leave(b)
	World.advance(1)

	-- The lobby a group left has closed: they meet in a reserved one
	local TravelService = run(server.Services.TravelService)
	local home = { group = "other-group", size = 2, job = "closed-server" }
	local e, f = join(13), join(14)
	World.advance(8)
	-- (they came without a ticket and were already sent on; take that journey back)
	DataService.setTravelling(e, false)
	DataService.setTravelling(f, false)
	local before = #World.teleports
	World.spawn(TravelService.sendHome, e, LOBBY, 1, false, home)
	World.advance(1)
	World.spawn(TravelService.sendHome, f, LOBBY, 1, false, home)
	World.advance(1)
	local first, second = World.teleports[before + 1].options, World.teleports[before + 2].options
	Check.that(first.ReservedServerId == "other-group", "they get a reserved lobby of their own")
	Check.equal(second.ReservedServerId, first.ReservedServerId, "and both go there")
	hand("back", { died = true })
else
	local a, b = join(1, { gate = 3, died = false }), join(2, { gate = 3, died = true })
	Check.equal(#DataService.stash(DataService.get(a)), 1, "a has the mask, once")
	Check.equal(DataService.get(a).stats.extractions, 1, "and one extraction")
	Check.equal(DataService.get(b).stats.deaths, 1, "b has one death")
	local markers = World.workspace.Lobby.Markers
	Check.that((a.Character.HumanoidRootPart.Position - markers.Gates["3"].Position).Magnitude < 12, "a stands at gate 3")
	local c = join(3, { gate = "x", died = 5 })
	Check.equal(c:GetAttribute("Place"), "Lobby", "nonsense in teleport data does no harm")
	Check.equal(a.received.Cutscene.block, nil, "without a map the common way home is shown")
	local d = join(5, { gate = 2, died = false, block = "School" })
	Check.equal(d.received.Cutscene.block, "School", "from a known map, that map's ride home")
	local e = join(6, { gate = 2, died = false, block = 7 })
	Check.equal(e.received.Cutscene.block, nil, "a nonsense map is left out")
end

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish(`travel ({part})`)
