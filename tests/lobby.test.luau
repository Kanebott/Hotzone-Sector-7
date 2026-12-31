-- The depot against the real server scripts: gates, countdown, Relief Crate, squads.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3, CF = roblox.Vector3, roblox.CFrame
World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local Shared = World.game:GetService("ReplicatedStorage").Shared
local DataService = run(server.Services.DataService)
local Runs = run(server.Systems.Runs)
local RunEnd = run(server.Systems.RunEnd)
local CombatService = run(server.Systems.CombatService)
run(server.Systems.MutantService).step = function() end
local Crate = run(Shared.Config.Crate)
local Items = run(Shared.Config.Items)
local Relief = run(Shared.Logic.Relief)
World.advance(1)

local request = World.request
local ROOKIE = { rookie = true, items = {} }
local function join()
	local player = World.join()
	World.enter(player)
	World.advance(1.5)
	request(player, "ClientReady")
	return player
end
local function place(player)
	return player:GetAttribute("Place")
end
local function gate(player, number)
	return player.received.GateSync[number]
end
local lobby = World.workspace.Lobby
local pads = lobby.Markers.Gates

-- Arriving ------------------------------------------------------------------------------------------------
local a, b, c = join(), join(), join()
Check.equal(place(a), "Lobby", "players arrive in the depot")
Check.that((a.Character.HumanoidRootPart.Position - V3.new(0, 0, 4000)).Magnitude < 100, "which stands far from the block")
Check.equal(gate(a, 1).info.status, "Open", "the gate of the loaded map is open")
Check.equal(gate(a, 1).info.block, "Placeholder", "and says which map it is")
for number = 2, 4 do
	Check.equal(gate(a, number).info.status, "Open", `gate {number} is open too`)
	Check.equal(gate(a, number).info.block, nil, "its map is not decided yet")
end
World.advance(2)
Check.equal(select(2, request(a, "JoinGate", 9, ROOKIE)), "NotReady", "there is no gate 9")
Check.equal(select(2, request(a, "JoinGate", 1, { rookie = true, items = { { uid = 999, n = 1 } } })), "NotOwned", "gear must be owned")

-- One map, four gates -------------------------------------------------------------------------------------
local BlockLoader = run(server.Systems.BlockLoader)
local MatchService = run(server.Systems.MatchService)
local realLoad, loads, slow = BlockLoader.load, {}, 0
BlockLoader.load = function(number)
	table.insert(loads, number or 0)
	if slow > 0 then
		World.wait(slow)
	end
	return realLoad(number)
end
World.advance(2)
-- Two players at two gates in the same moment
Check.that(request(a, "JoinGate", 3, ROOKIE), "a waits at gate 3")
Check.equal(select(2, request(b, "JoinGate", 2, ROOKIE)), "GateClosed", "b is too late for gate 2")
Check.equal(gate(b, 1).info.status, "Closed", "gate 1 closes as well")
Check.that(request(c, "JoinGate", 3, ROOKIE), "c joins a")
World.advance(4)
Check.equal(table.concat(loads, " "), "3", "the map for gate 3 loads once")
Check.equal(gate(b, 3).info.status, "Open", "gate 3 stays open meanwhile")
Check.equal(#gate(b, 3).waiting, 2, "and nobody is thrown out")
Check.equal(select(2, request(c, "JoinGate", 2, ROOKIE)), "GateClosed", "c cannot take the server to gate 2")
Check.equal(#gate(b, 3).waiting, 2, "and keeps the place at gate 3")
request(c, "LeaveGate")
World.advance(1)
Check.that(request(a, "JoinGate", 2, ROOKIE), "alone, a may change the gate")
World.advance(4)
Check.equal(table.concat(loads, " "), "3 2", "then the map changes too")
request(a, "LeaveGate")
World.advance(1)
Check.equal(gate(b, 4).info.status, "Open", "with nobody waiting all gates are open again")

-- Changing one's mind quickly
loads = {}
for _, number in { 4, 3, 4, 1 } do
	request(a, "JoinGate", number, ROOKIE)
	World.advance(0.6)
end
World.advance(5)
Check.equal(loads[#loads], 1, "the last choice counts")
Check.that(#loads <= 2, `not every choice loads a map, got {#loads}`)
request(a, "LeaveGate")
World.advance(2)

-- A map that takes longer than the countdown
loads, slow = {}, 20
request(a, "JoinGate", 4, ROOKIE)
World.advance(17)
Check.that(not Runs.get(a) and #gate(a, 4).waiting == 1, "the departure waits for the map")
World.advance(17) -- the cutscenes on the way take 9.5 s
Check.that(Runs.get(a), "and happens when it is there")
Check.equal((MatchService.gate()), 4, "at gate 4")
Check.equal(gate(b, 1).info.status, "Closed", "during a run the other gates are closed")
Check.equal(select(2, request(b, "JoinGate", 1, ROOKIE)), "GateClosed", "also for the others")
slow = 0
RunEnd.finish(Runs.get(a), "Extracted")
World.advance(1)
Check.equal(gate(b, 1).info.status, "Resetting", "after the run the map is cleared")
World.advance(8)
for number = 1, 4 do
	Check.equal(gate(b, number).info.status, "Open", `then gate {number} is open`)
end

-- Somebody waits for the running map when its last player leaves
World.advance(2)
request(a, "JoinGate", 4, ROOKIE)
World.advance(27)
Check.that(Runs.get(a), "a plays behind gate 4")
Check.that(request(b, "JoinGate", 4, ROOKIE), "b waits to join")
World.advance(2)
RunEnd.finish(Runs.get(a), "Extracted")
World.advance(32)
Check.that(Runs.get(b), "b still departs, with a fresh map")
Check.equal((MatchService.gate()), 4, "of the same gate")
if Runs.get(b) then
	RunEnd.finish(Runs.get(b), "Extracted")
end
World.advance(10)

-- A map that never comes
loads, slow = {}, 200
local other = (MatchService.gate()) % 4 + 1
request(a, "JoinGate", other, ROOKIE)
World.advance(48)
Check.equal(a.received.Notice, "DepartureFailed", "nobody waits for ever")
Check.equal(#gate(a, other).waiting, 0, "the pad is free again")
slow = 0
World.advance(160)
-- The tests below use gate 1.
request(a, "JoinGate", 1, ROOKIE)
World.advance(4)
request(a, "LeaveGate")
World.advance(2)
a.received.Notice, b.received.Notice = nil, nil

-- Countdown -----------------------------------------------------------------------------------------------
World.advance(2)
Check.that(request(a, "JoinGate", 1, ROOKIE), "a waits at gate 1")
Check.that((a.Character.HumanoidRootPart.Position - pads["1"].Position).Magnitude < 12, "and stands on its pad")
Check.equal(gate(b, 1).waiting[1], a.UserId, "everybody sees who waits")
World.advance(5)
Check.that(request(b, "JoinGate", 1, ROOKIE), "b joins")
World.advance(1)
b.Character.HumanoidRootPart.CFrame = CF.new(V3.new(0, 3, 4000))
World.advance(1)
Check.equal(#gate(a, 1).waiting, 1, "walking away cancels")
Check.equal(b.received.Notice, "LeftGate", "and says so")
World.advance(5)
Check.that(not Runs.get(a), "not yet")
World.advance(16)
Check.that(Runs.get(a), "a is in the block after 15 seconds")
Check.equal(place(a), "Sector", "a is in the sector")
Check.equal(place(b), "Lobby", "b is still in the depot")
Check.equal(gate(b, 1).info.inside, 1, "the sign counts a")
Check.equal(#gate(b, 1).waiting, 0, "the pad is empty")
Check.equal(select(2, request(a, "JoinGate", 1, ROOKIE)), "NotReady", "no second departure during a run")
request(b, "JoinGate", 1, ROOKIE)
request(b, "LeaveGate")
World.advance(0.5)
Check.equal(gate(b, 1).startsAt, nil, "Cancel stops the countdown")

-- Coming back ---------------------------------------------------------------------------------------------
RunEnd.finish(Runs.get(a), "Extracted")
World.advance(1.5)
Check.equal(place(a), "Lobby", "a is back")
Check.that((a.Character.HumanoidRootPart.Position - pads["1"].Position).Magnitude < 12, "at the gate they left through")
World.advance(10)
request(a, "JoinGate", 1, ROOKIE)
World.advance(27)
Runs.get(a).humanoid.Health = 0
World.advance(5)
Check.equal(place(a), "Lobby", "the dead come back too")
local nearest = math.huge
for _, bed in lobby.Markers.Beds:GetChildren() do
	nearest = math.min(nearest, (a.Character.HumanoidRootPart.Position - bed.Position).Magnitude)
end
Check.that(nearest < 6, "on a bed of the medic")
a.Character:Destroy()
World.advance(3)
Check.that(a.Character and a.Character.Parent, "a lost character is replaced")

-- Stash --------------------------------------------------------------------------------------------------
local lockers = lobby.Markers.Lockers:GetChildren()[1]
lockers.OpenLockers.Triggered.fire(b)
Check.equal(c.received.StashOpened, lockers, "everybody hears the stash of a player")
c.received.StashOpened = nil
lockers.OpenLockers.Triggered.fire(b)
Check.equal(c.received.StashOpened, nil, "but not a hammering on the prompt")

-- Relief Crate --------------------------------------------------------------------------------------------
local prompt = lobby.Markers.Crate.Crate.OpenCrate
local before = #DataService.stash(DataService.get(b))
prompt.Triggered.fire(b)
World.advance(0.2)
Check.that(#DataService.stash(DataService.get(b)) > before, "the crate gives something")
Check.equal(c.received.CrateOpened.userId, b.UserId, "everybody sees it")
Check.that(b.received.ProfileSync.crateAt > os.time(), "the timer runs")
before = #DataService.stash(DataService.get(b))
prompt.Triggered.fire(b)
World.advance(0.2)
Check.equal(#DataService.stash(DataService.get(b)), before, "once a day")
Check.equal(b.received.Notice, "CrateEmpty", "and says so")
local full = DataService.get(c)
for _ = 1, DataService.stashSlots(full) do
	DataService.store(full, { { uid = 0, id = "Knife", n = 1 } })
end
prompt.Triggered.fire(c)
World.advance(0.2)
Check.equal(c.received.Notice, "StashFull", "a full stash keeps the crate shut")
Check.equal(full.daily.lastClaimAt, 0, "and the opening is not used up")
DataService.setStash(full, {})

local total, seen = 0, {}
for _, prize in Crate.Prizes do
	total += prize.chance
	for _, set in prize.sets do
		for _, item in set do
			Check.that(Items[item.id], `{item.id} exists`)
		end
	end
end
Check.equal(total, 100, "the chances add up to 100")
local rolls = 40000
for _ = 1, rolls do
	local id = Relief.roll(math.random)[1].id
	seen[id] = (seen[id] or 0) + 1
end
Check.near(seen.RadAway / rolls, 0.6, 0.02, "60 % medicine")
Check.near((seen.BackpackT3 + seen.MaskT3) / rolls, 0.02, 0.005, "2 % legendary")
Check.equal(Relief.readyAt(1000, 1000 + 43199), 1000 + 43200, "shut for 12 hours")
Check.equal(Relief.readyAt(1000, 1000 + 43200), 0, "then open again")

-- Squads --------------------------------------------------------------------------------------------------
local d = join()
local function squad(player)
	return player:GetAttribute("Squad")
end
Check.equal(select(2, request(a, "InviteSquad", a.UserId)), "NotReady", "nobody invites themselves")
Check.that(request(a, "InviteSquad", b.UserId), "a invites b")
Check.that(request(b, "AnswerSquad", true), "b accepts")
Check.that(squad(a) and squad(a) == squad(b), "a and b are a squad")
World.advance(5)
request(a, "InviteSquad", c.UserId)
Check.that(request(c, "AnswerSquad", true), "c is the third")
World.advance(5)
Check.that(request(a, "InviteSquad", d.UserId), "there is room for a fourth")
Check.that(request(d, "AnswerSquad", true), "d is the fourth")
World.advance(5)
local e = join()
Check.equal(select(2, request(a, "InviteSquad", e.UserId)), "SquadFull", "four is the limit")
Check.that(request(d, "LeaveSquad"), "d leaves again")
World.advance(5)
Check.equal(select(2, request(d, "InviteSquad", a.UserId)), "HasSquad", "a is taken")
Check.that(request(c, "LeaveSquad"), "c leaves")
Check.equal(squad(c), nil, "c is alone")
Check.that(request(d, "AnswerSquad", true), "an answer without an invitation")
Check.equal(squad(d), nil, "does nothing")

for _, player in { a, b, c } do
	Check.that(request(player, "JoinGate", 1, ROOKIE), "all go together")
end
World.advance(28)
local runA, runB, runC = Runs.get(a), Runs.get(b), Runs.get(c)
Check.that(runA and runB and runC, "all three are inside")
Check.that((runA.root.Position - runB.root.Position).Magnitude < 12, "mates start next to each other")
for _, pair in { { runA, runB }, { runA, runC }, { runB, runC } } do
	local apart = (pair[1].root.Position - pair[2].root.Position).Magnitude
	Check.that(apart > 3 and apart < 16, `side by side, not inside each other: {apart}`)
end
Check.that(a:GetAttribute("SquadColor") ~= b:GetAttribute("SquadColor"), "a colour of their own")
Check.equal(c:GetAttribute("SquadColor"), nil, "none without a squad")
World.advance(60)
local function shoot(from, at)
	from.root.CFrame = CF.new(V3.new(0, 3, 230))
	at.root.CFrame = CF.new(V3.new(0, 3, 224))
	from.rad, at.rad, at.humanoid.Health = 0, 0, 100
	request(from.player, "Attack", at.root.Position)
	World.advance(0.05)
	return 100 - at.humanoid.Health
end
Check.that(not CombatService.isSafe(runA), "spawn protection is over")
Check.equal(shoot(runA, runB), 0, "no damage between mates")
World.advance(3)
Check.that(shoot(runA, runC) > 0, "damage to others")

World.leave(b)
World.advance(1)
Check.equal(squad(a), nil, "a squad of one is no squad")

-- Strangers who leave through a gate together start together too -------------------------------------------
Check.equal(a:GetAttribute("SquadColor"), nil, "no colour without a squad")
for _, player in { a, c } do
	if Runs.get(player) then
		RunEnd.finish(Runs.get(player), "Extracted")
	end
end
World.advance(90)
Check.that(request(c, "JoinGate", 1, ROOKIE), "c waits")
Check.that(request(d, "JoinGate", 1, ROOKIE), "d, a stranger, too")
World.advance(28)
local first, second = Runs.get(c), Runs.get(d)
Check.that(first and second, "both are inside")
local apart = (first.root.Position - second.root.Position).Magnitude
Check.that(apart > 3 and apart < 16, `they start next to each other: {apart}`)

-- The real depot ------------------------------------------------------------------------------------------
local depot = roblox.deserializeModel(fs.readFile("assets/lobby/Depot7.rbxm"))[1]
local marks = depot.Markers
for kind, least in { Spawns = 6, Beds = 3, Gates = 4, Signs = 4, Crate = 1, CrateSign = 1, CrateHinge = 1, Sell = 1, SellView = 2, Buy = 1, BuyView = 2, Medic = 1, Lockers = 1, Arsenal = 1, ArsenalGun = 1, Walls = 4, Invite = 1, InviteSign = 1, Event = 1, EventSign = 1, EventDoors = 26, EventCore = 1 } do
	local folder = marks:FindFirstChild(kind)
	Check.that(folder and #folder:GetChildren() >= least, `Depot7 has {least} {kind}`)
end
local mat = depot:FindFirstChild("TableMat", true)
local grip = marks.ArsenalGun:GetChildren()[1].CFrame
Check.that(mat and math.abs(mat.CFrame.Y + mat.Size.Y / 2 - grip.Y) < 0.02, "a gun lies on the mat of the arsenal table")
Check.that((marks.Arsenal:GetChildren()[1].CFrame.Position - grip.Position).Magnitude < 1, "and is customised there")
Check.that(depot:FindFirstChild("Lighting"), "Depot7 has its own light")
local lidParts = depot.Geometry:FindFirstChild("CrateLid")
Check.that(lidParts and #lidParts:GetDescendants() > 0, "the lid can move on its own")
-- Walk from the door over a grid: the space between 1 and 5 studs above the floor has to be free of solid shapes.
local HALF_X, HALF_Z, STEP, BODY = 84, 64, 1, 1
local blocked = {}
for _, part in depot:GetDescendants() do
	local wall = part:FindFirstAncestor("Walls") ~= nil
	if part:IsA("BasePart") and (wall or part.CanCollide) then
		local cf, half = part.CFrame, part.Size / 2
		local x, y, z = cf.RightVector, cf.UpVector, cf.LookVector
		local reach = V3.new(
			math.abs(x.X) * half.X + math.abs(y.X) * half.Y + math.abs(z.X) * half.Z,
			math.abs(x.Y) * half.X + math.abs(y.Y) * half.Y + math.abs(z.Y) * half.Z,
			math.abs(x.Z) * half.X + math.abs(y.Z) * half.Y + math.abs(z.Z) * half.Z
		)
		if cf.Y + reach.Y > 1.2 and cf.Y - reach.Y < 5 then
			for gx = math.ceil(cf.X - reach.X - BODY), math.floor(cf.X + reach.X + BODY) do
				for gz = math.ceil(cf.Z - reach.Z - BODY), math.floor(cf.Z + reach.Z + BODY) do
					blocked[gx * 1000 + gz] = part
				end
			end
		end
	end
end
local reached, queue = {}, {}
for _, spawn in marks.Spawns:GetChildren() do
	local gx, gz = math.round(spawn.CFrame.X), math.round(spawn.CFrame.Z)
	Check.that(not blocked[gx * 1000 + gz], "a spawn stands free")
	table.insert(queue, { gx, gz })
end
local outside = false
while #queue > 0 do
	local at = table.remove(queue)
	local key = at[1] * 1000 + at[2]
	if not reached[key] and not blocked[key] then
		reached[key] = true
		if math.abs(at[1]) > HALF_X or math.abs(at[2]) > HALF_Z then
			outside = true
			break
		end
		for _, step in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
			table.insert(queue, { at[1] + step[1] * STEP, at[2] + step[2] * STEP })
		end
	end
end
Check.that(not outside, "nobody can leave the depot on foot")
local function near(marker, range)
	for gx = -range, range do
		for gz = -range, range do
			if gx * gx + gz * gz <= range * range and reached[(math.round(marker.CFrame.Position.X) + gx) * 1000 + math.round(marker.CFrame.Position.Z) + gz] then
				return true
			end
		end
	end
	return false
end
for _, kind in { "Beds", "Gates", "Crate", "Sell", "Buy", "Medic", "Lockers", "Arsenal", "Invite", "Event" } do
	for _, marker in marks[kind]:GetChildren() do
		Check.that(near(marker, if kind == "Beds" or kind == "Gates" then 1 else 8), `Depot7: {kind} {marker.Name} can be reached`)
	end
end

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("lobby")
