-- Plays the training run of a new player from the first talk in the depot to the last, with the real client on the real map.
-- With PREVIEW_DIR set, it also writes each step as HTML (see render.luau); PREVIEW_SIZE=812x375 changes the screen,
-- PREVIEW_TOUCH=1 shows it as on a phone. HUD_DIR is the folder "UPLOAD TO ROBLOX/HUD pictures".
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Check = require("./check")
local World = require("./world")
local render = require("./render")

local V3, CF = roblox.Vector3, roblox.CFrame
World.mount(process.args[1])
World.tutorial = true
if process.env.PREVIEW_SIZE then
	local wide, high = process.env.PREVIEW_SIZE:match("(%d+)x(%d+)")
	World.viewport = roblox.Vector2.new(tonumber(wide), tonumber(high))
end
if not process.env.PREVIEW_TOUCH then
	local input = World.game:GetService("UserInputService")
	input.TouchEnabled, input.KeyboardEnabled = false, true
	rawset(input, "GetLastInputType", function()
		return roblox.Enum.UserInputType.Keyboard
	end)
end
if process.env.PREVIEW_DIR then
	-- The numbers render.luau knows the pictures by.
	local config = World.game:GetService("ReplicatedStorage").Shared.Config
	local hud = fs.readFile("src/shared/Config/HudArt.luau"):gsub("fill = %d+", "fill = 4"):gsub("lines = %d+", "lines = 5"):gsub("icons = %d+", "icons = 6")
	rawset(config.HudArt, "_source", hud)
	rawset(config.GuideArt, "_source", (fs.readFile("src/shared/Config/GuideArt.luau"):gsub("ATLAS = %d+", "ATLAS = 777")))
end
local cells = World.addBlock("School")
World.raycast = function(from, reach)
	local hit = if from.Z > 2000 then nil else World.castInto(cells, from, reach)
	if hit then
		-- What Logic/Sight wants to know about a part.
		local box = hit.Instance
		box.CFrame, box.Position, box.Size = box.cf, box.cf.Position, box.half * 2
	end
	return hit
end
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local shared = World.game:GetService("ReplicatedStorage").Shared
local Runs = run(server.Systems.Runs)
local DataService = run(server.Services.DataService)
local MatchService = run(server.Systems.MatchService)
local MutantService = run(server.Systems.MutantService)
local Tutorial = run(shared.Config.Tutorial)
local Inventory = run(shared.Logic.Inventory)
World.advance(1)

local player = World.join()
World.localPlayer = player
World.game:GetService("Players").LocalPlayer = player
local client = World.side(false)
local scripts = World.game:GetService("StarterPlayer").StarterPlayerScripts.Client
client(scripts.Main)
World.enter(player)

local gui = player.PlayerGui
local function wait(seconds)
	for _ = 1, math.ceil(seconds / 0.1) do
		World.advance(0.1)
		World.frame(0.1)
	end
end
local function shown(object)
	while object and object ~= gui do
		if object.Visible == false or object.Enabled == false then
			return false
		end
		object = object.Parent
	end
	return true
end
local function find(name)
	for _, object in gui:GetDescendants() do
		if object.Name == name and shown(object) then
			return object
		end
	end
	return nil
end
local pictures = {}
for number, file in fs.readFile("src/shared/Config/Icons.luau"):gmatch("= (%d+), %-%- (HZ_Menu_%w+%.png)") do
	pictures[`rbxassetid://{number}`] = `file://{process.cwd}/UPLOAD TO ROBLOX/Menu pictures/{file}`
end
pictures["rbxassetid://777"] = `file://{process.cwd}/UPLOAD TO ROBLOX/Guide pictures/HZ_Guide_Flare.png`
local function preview(name)
	if process.env.PREVIEW_DIR then
		fs.writeFile(`{process.env.PREVIEW_DIR}/{name}.html`, render(gui, World.viewport, pictures))
	end
end
local function guide()
	return player.received.GuideSync
end
local function id()
	local view = guide()
	return view and view.step and Tutorial.Steps[view.step].id
end
-- Waits until a step is over and the next one begins.
local function finish(name, following, walked)
	wait(if walked then 0 else 0.6)
	Check.equal(id(), name, `still at {name}, so that the tick can be seen`)
	Check.that(guide().done, `{name} is done`)
	wait(Tutorial.ReadSeconds + 0.5)
	Check.equal(id(), following, `after {name} comes {following}`)
	wait(2.5) -- the text is written out
end

-- The depot -----------------------------------------------------------------------------------------------
wait(1.5)
local data = DataService.get(player)
Check.equal(data.tutorial, 0, "a new player has the training ahead")
Check.equal(player:GetAttribute("Place"), "Lobby", "and arrives in the depot")
Check.equal(guide() and guide().lobby, "Hello", "where Flare says hello")
Check.that(find("GuideButton"), "with a button")
wait(2.5)
preview("t00-hello")
Check.equal(select(2, World.request(player, "JoinGate", 1, { rookie = true, items = {} })), "TrainingFirst", "the gates are closed until then")
find("GuideButton"):FindFirstChild("Face").Activated.fire()
wait(8)
local me = Runs.get(player)
Check.that(me and me.training == "Steps", "the training run begins")
Check.equal(World.workspace:FindFirstChild("Training") ~= nil, true, "on the training ground")
Check.equal(MatchService.gateInfo(1).status, "Closed", "the other gates wait")
local ground = World.workspace.Training.Markers
local season = serde.encode("json", data.season.progress)
Check.equal(#ground.Containers:GetChildren(), 2, "two containers")
Check.equal(#ground.Extractions:GetChildren(), 1, "one exit")
Check.equal(#ground.MutantSpawns:GetChildren(), 0, "no mutants of its own")
for _, stack in me.items do
	Check.that(stack.bound, `{stack.id} is free gear`)
end

local function move(position)
	local last = me.root.Position
	for _ = 1, 400 do
		local offset = V3.new(position.X - me.root.Position.X, 0, position.Z - me.root.Position.Z)
		if offset.Magnitude < 0.1 or not me.open then
			break
		end
		local at = me.root.Position + offset.Unit * math.min(offset.Magnitude, 3)
		local floor = World.castInto(cells, at + V3.new(0, 4, 0), V3.new(0, -12, 0))
		Check.that(floor, "there is ground all the way")
		Check.that(not World.castInto(cells, last, at - last), `nothing is in the way at {at}`)
		at = V3.new(at.X, floor.Position.Y + 3, at.Z)
		me.root.CFrame, last = CF.new(at), at
		wait(0.25)
	end
end

-- Step by step --------------------------------------------------------------------------------------------
Check.equal(id(), "Walk", "first a walk")
wait(1)
preview("t01-walk")
Check.that(World.workspace:FindFirstChild("HotzoneGuideMarker"), "with a marker in the world")
local start = me.root.Position
Runs.damage(me, 500, "Fall")
Check.equal(me.humanoid.Health, Tutorial.LowestHealth, "nothing kills in training")
me.humanoid.Health = 100
move(V3.new(468, 0, -440))
move(V3.new(468, 0, -460)) -- just inside the range
finish("Walk", "Move", true)

World.request(player, "SetSprint", true)
move(V3.new(458, 0, -474))
Check.equal(guide().count, 1, "running is half of it")
preview("t02-move")
World.request(player, "SetSprint", false)
World.request(player, "SetCrouch", true)
finish("Move", "Search")
World.request(player, "SetCrouch", false)

local crate = ground.Containers.Crate153.PrimaryPart
move(V3.new(458.6, 0, -492))
move(crate.Position + V3.new(-6, 0, 2))
preview("t03-search")
crate.ProximityPrompt.Triggered.fire(player)
wait(3.6)
local box = player.received.ContainerSync
Check.equal(box and #box.items, 3, "the crate holds what it always holds")
finish("Search", "Loot")
preview("t04-loot")
Check.that(find("GuideStrip"), "a window leaves only the task")
World.request(player, "TakeLoot", box.id, 0)
finish("Loot", "Bag")
client(scripts.UI.Loot).close()
wait(0.3)
preview("t05-bag")
World.request(player, "GuideStep", 11)
wait(0.6)
Check.that(not guide().done, "a client cannot report another step")
client(scripts.UI.Menu.Menu).toggle()
finish("Bag", "Ping")
preview("t06-window")
Check.that(find("GuideStrip"), "the open window is in the way now")
client(scripts.UI.Menu.Menu).toggle()
wait(0.3)
Check.that(find("Bubble") and not find("GuideStrip"), "and the bubble is back once it is closed")

World.request(player, "PingGeiger")
Check.equal(#player.received.GeigerPing, 1, "the ping finds the radiation")
finish("Ping", "Bolt")
preview("t07-bolt")

local anomaly = ground.Anomalies.Anomaly.Position
World.request(player, "ThrowBolt", V3.new(0, 1, 0))
wait(0.6)
Check.that(not guide().done, "a bolt into the air does not count")
World.request(player, "ThrowBolt", (anomaly - me.root.Position).Unit)
finish("Bolt", "Shoot")
preview("t08-shoot")

local mutant
for _, one in MutantService.all() do
	Check.equal(mutant, nil, "one mutant only")
	mutant = one
end
Check.equal(mutant and mutant.type, "BlindOne", "a Blind One")
Check.that(guide().target.enemy, "and the marker is on it")
World.advance(20)
local before = 0
for _ in MutantService.all() do
	before += 1
end
Check.equal(before, 1, "nobody else comes, however long it takes")
Check.that(Runs.get(player), "and it cannot kill")
World.request(player, "Attack", mutant.position + V3.new(0, 2, 0))
MutantService.hurt(mutant.id, 1000, me)
finish("Shoot", "Reload")
preview("t09-reload")
World.request(player, "Reload")
wait(2.8)
finish("Reload", "Heal")
Check.that(me.rad >= 40, "there is radiation to treat")
preview("t10-heal")
Check.that(me.extract == 0, "the exit is still off")
me.stunnedUntil = 0
client(scripts.UI.Hud).useQuick(1)
wait(3.5)
finish("Heal", "Map")
preview("t11-map")
client(scripts.UI.MapScreen).toggle()
finish("Map", "Exit")
client(scripts.UI.MapScreen).toggle()
wait(0.3)
preview("t12-exit")

local truck = ground.Extractions:GetChildren()[1]
move(V3.new(458, 0, -496))
move(V3.new(456, 0, -512))
move(V3.new(truck.Position.X + 46, 0, truck.Position.Z + 4))
finish("Exit", "Hold", true)
preview("t13-hold")
Check.equal(data.tutorial, 0, "not done yet")
wait(Tutorial.HoldSeconds)

-- Home ----------------------------------------------------------------------------------------------------
Check.equal(Runs.get(player), nil, "the run is over")
Check.equal(player.received.RunEnded.outcome, "Extracted", "with an extraction")
Check.that(data.tutorial >= 1, "the training is done")
Check.equal(data.stats.extractions, 0, "it does not count as a real run")
Check.equal(serde.encode("json", data.season.progress), season, "nor for the season")
Check.equal(Inventory.value(DataService.stash(data)), 3 * 35 + 130 + 2 * 18, "the loot came home, the free gear did not")
wait(3)
Check.equal(guide() and guide().lobby, "Home", "Flare says what comes next")
find("Continue"):FindFirstChild("Face").Activated.fire()
wait(3)
preview("t14-home")
Check.that(find("GuideButton"), "in the depot")
find("GuideButton"):FindFirstChild("Face").Activated.fire()
wait(0.3)
Check.that(not find("Guide"), "and leaves")
wait(8)
Check.that(World.request(player, "JoinGate", 1, { rookie = true, items = {} }), "the gates are open")
World.request(player, "LeaveGate")
Check.equal(World.workspace:FindFirstChild("Training"), nil, "the training ground is gone")

-- Somebody who quits --------------------------------------------------------------------------------------
local other = World.join()
World.enter(other)
World.advance(1.5)
World.request(other, "ClientReady")
World.advance(Tutorial.HelloSeconds + 12)
Check.that(Runs.get(other), "without a press on the button it starts by itself")
local saved = DataService.get(other)
World.leave(other)
World.advance(1)
Check.equal(saved.tutorial, 2, "who leaves partway is not sent again")
Check.equal(saved.stats.deaths, 0, "and it was no death")
Check.equal(#DataService.stash(saved), 0, "nothing is kept")
local back = World.join(other.UserId)
World.enter(back)
World.advance(1.5)
World.request(back, "ClientReady")
World.advance(Tutorial.HelloSeconds + 12)
Check.equal(Runs.get(back), nil, "no second tutorial on the next visit")
Check.equal(DataService.needsTraining(back), false, "and the gates are open to them")
World.leave(back)

-- Two at once ---------------------------------------------------------------------------------------------
World.advance(10)
local x, y = World.join(), World.join()
for _, one in { x, y } do
	World.enter(one)
	World.advance(1)
	World.request(one, "ClientReady")
end
World.advance(Tutorial.HelloSeconds + 14)
Check.equal(Runs.count(), 1, "everybody trains alone")
local first = if Runs.get(x) then x else y
Runs.get(first).root.Parent = nil -- fell out of the world
World.advance(40)
Check.that(Runs.count() == 1, "then the next one, or the first again")

-- Somebody who played before the tutorial existed ------------------------------------------------------------
World.saves["9001"] = '{"version":1,"stats":{"firstJoin":5,"sessions":3,"extractions":2,"deaths":1},"currencies":{"rubles":900,"artifactDust":0},"inventory":{"weapons":[],"armor":[],"consumables":[],"artifacts":[],"misc":[]},"nextUid":1,"progression":{"level":3,"xp":0,"blueprints":{},"securePouchSlots":0,"stashTabs":2,"hideoutLevel":1},"loadout":[],"crafting":[],"radSickness":false,"daily":{"lastClaimAt":0,"streak":0},"quests":{"active":[],"completed":[]},"receipts":{},"settings":{},"tutorial":0,"cooldowns":{"lastDailyClaim":0,"lastContractRefresh":0}}'
local old = World.join(9001)
World.enter(old)
World.advance(1.5)
World.request(old, "ClientReady")
Check.equal(DataService.get(old).tutorial, 2, "old players skip it")
Check.equal(old.received.GuideSync, nil, "and hear nothing")

-- The owner of the game sees it once more, whatever their save says; nobody else does ----------------------
World.leave(old)
World.leave(x) -- they would be first in line for the training ground
World.leave(y)
World.advance(40)
World.game.CreatorId, World.game.CreatorType = 55, roblox.Enum.CreatorType.Group
local asked = 0
rawset(World.game:GetService("GroupService"), "GetGroupInfoAsync", function(_, id)
	asked += 1
	if asked == 1 then
		error("groups are down")
	end
	Check.equal(id, 55, "asks for the group of the game")
	return { Owner = { Id = 9002, Name = "Owner" } }
end)
local function visit(id: number)
	local one = World.join(id)
	World.enter(one)
	World.advance(1.5)
	World.request(one, "ClientReady")
	return one
end
for _, id in { "9002", "9003" } do
	World.saves[id] = '{"version":3,"tutorial":2,"stats":{"firstJoin":5,"sessions":3,"extractions":2,"deaths":1}}'
end
local boss = visit(9002)
Check.equal(DataService.needsTraining(boss), false, "the group cannot be asked: no replay this time")
World.leave(boss)
World.advance(5)
local guest = visit(9003)
Check.equal(DataService.needsTraining(guest), false, "other returning players get no replay")
World.leave(guest)
World.advance(5)
boss = visit(9002)
Check.equal(DataService.needsTraining(boss), true, "the owner gets one")
Check.equal(DataService.get(boss).stats.extractions, 2, "and keeps everything else")
World.advance(Tutorial.HelloSeconds + 14)
local replay = Runs.get(boss)
Check.that(replay ~= nil and replay.training ~= nil, "and is sent to training")
World.leave(boss)
World.advance(5)
boss = visit(9002)
Check.equal(DataService.needsTraining(boss), false, "only once")
World.leave(boss)

for _, err in World.errors do
	Check.that(false, err)
end
Check.that((me.root.Position - start).Magnitude > 100, "the walk went somewhere")
Check.finish("tutorial")
