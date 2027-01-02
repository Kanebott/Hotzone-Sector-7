-- Plays whole runs against the real server scripts on a virtual clock (see world.luau).
local process = require("@lune/process")
local serde = require("@lune/serde")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3, CF = roblox.Vector3, roblox.CFrame
World.mount(process.args[1])
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local DataService = run(server.Services.DataService)
local Runs = run(server.Systems.Runs)
local RadiationService = run(server.Systems.RadiationService)
local Inventory = run(World.game:GetService("ReplicatedStorage").Shared.Logic.Inventory)
local AnomalyService = run(server.Systems.AnomalyService)
local MutantService = run(server.Systems.MutantService)
-- Mutants would disturb these tests; fight.test.luau covers them.
MutantService.step = function() end
World.advance(1)

local request = World.request
local ROOKIE = { rookie = true, items = {} }

local function join()
	local player = World.join()
	World.enter(player)
	World.advance(1)
	return player
end
local function move(player, position)
	-- Small steps, like a real walk, so the movement guard has nothing to say.
	local root = Runs.get(player).root
	while (root.Position - position).Magnitude > 0.1 do
		local offset = position - root.Position
		root.CFrame = CF.new(root.Position + offset.Unit * math.min(offset.Magnitude, 5))
		World.advance(0.25)
		local current = Runs.get(player)
		if not current then
			return
		end
		current.rad = 0 -- these walks test movement, not exposure
		current.humanoid.Health = 100
	end
end
local function count(stacks, id)
	local n = 0
	for _, stack in stacks do
		if stack.id == id then
			n += stack.n
		end
	end
	return n
end
local function markers(name)
	return World.workspace.Placeholder.Markers[name]:GetChildren()
end
local function safeSpot()
	-- Between the houses, outside every anomaly.
	return V3.new(0, 3, 235)
end

-- Joining ------------------------------------------------------------------------------------------------
local a = join()
Check.equal(a.received.ProfileSync.rubles, 250, "starting money")
Check.equal(a.received.MatchSync == nil, true, "match state waits for ClientReady")
request(a, "ClientReady")
Check.equal(a.received.MatchSync.status, "Ready", "block is ready")
Check.equal(a.received.MatchSync.block, "Placeholder", "placeholder is used while there is no real block")

-- Hideout ------------------------------------------------------------------------------------------------
Check.that(request(a, "BuyItems", { { id = "MaskT1", n = 1 } }), "buy a mask")
Check.equal(select(2, request(a, "BuyItems", { { id = "MaskT1", n = 1 } })), "NoMoney", "cannot overspend")
Check.equal(select(2, request(a, "BuyItems", { { id = "MaskT3", n = 1 } })), "NotAllowed", "rare gear is not for sale")
local mask = a.received.ProfileSync.stash[1]

-- Deploy -------------------------------------------------------------------------------------------------
Check.that(request(a, "RequestDeploy", { rookie = true, items = { { uid = mask.uid, n = 1 } } }), "deploy")
Check.equal(#a.received.ProfileSync.stash, 0, "the mask left the stash")
Check.equal(a.received.RunSync.bolts, 5, "five bolts")
Check.equal(a.received.MatchSync.status, "Active", "the clock runs")
World.advance(2.5)
Check.equal(select(2, request(a, "RequestDeploy", ROOKIE)), "InRun", "cannot deploy twice")
Check.equal(select(2, request(a, "SellItems", { { uid = mask.uid, n = 1 } })), "InRun", "cannot trade during a run")

-- Loot ---------------------------------------------------------------------------------------------------
local crate = markers("Containers")[1]
move(a, crate.PrimaryPart.Position + V3.new(0, 1, 5))
local lid = crate:FindFirstChild("Lid") or World.new("Model", { Name = "Lid", Parent = crate })
-- A wall between the player and the crate.
World.raycast = function(from, reach)
	local at = from + reach * 0.5
	local wall = { Position = at, Size = V3.new(20, 10, 1), CFrame = roblox.CFrame.new(at) }
	return { Position = wall.Position, Instance = wall }
end
crate.PrimaryPart.ProximityPrompt.Triggered.fire(a)
World.advance(0.3)
Check.that(Runs.get(a).channel == nil, "no looting through walls")
Check.equal(a.received.Notice, nil, "and nothing is said about it")
World.raycast = nil
crate.PrimaryPart.ProximityPrompt.Triggered.fire(a)
World.advance(0.3)
Check.that(not crate:HasTag("OpenCrate"), "the lid stays down during the search")
Check.equal(a.received.ChannelSync.kind, "open", "opening takes time")
World.advance(6)
local shown = a.received.ContainerSync
Check.that(type(shown) == "table" and #shown.items > 0, "container shows its loot")
Check.that(lid.Parent == crate and crate:HasTag("OpenCrate"), "the lid swings up")
Check.equal(select(2, request(a, "TakeLoot", shown.id + 1, 0)), "TooFar", "cannot loot another container")
Check.that(request(a, "TakeLoot", shown.id, 0), "take all")
Check.equal(#a.received.ContainerSync.items, 0, "container is empty")
Check.equal(select(2, request(a, "TakeLoot", shown.id, 0)), "BagFull", "cannot take the same loot twice")

-- Interrupted opening
local second = markers("Containers")[2]
second.PrimaryPart.ProximityPrompt.Triggered.fire(a)
World.advance(1)
Check.that(Runs.get(a).channel == nil, "a container out of reach does not open")

-- Drop and pick up ---------------------------------------------------------------------------------------
local rookieRad = nil
for _, stack in a.received.RunSync.items do
	if stack.bound and stack.id == "RadAway" then
		rookieRad = stack
	end
end
Check.that(request(a, "DropItem", rookieRad.uid), "drop an item")
Check.equal(select(2, request(a, "DropItem", rookieRad.uid)), "NotOwned", "cannot drop it twice")
local dropped = World.workspace.Bag
Check.that(dropped ~= nil, "a bag lies on the ground")
dropped.ProximityPrompt.Triggered.fire(a)
World.advance(1.5)
Check.that(request(a, "TakeLoot", a.received.ContainerSync.id, 0), "pick it up again")
Check.equal(World.workspace.Bag, dropped, "the emptied bag stays")
Check.equal(dropped.Gear.Transparency, 1, "with nothing sticking out")
do
	-- The uploaded meshes stand turned in the file, and have to keep that turn.
	local art = World.game:GetService("ReplicatedStorage"):FindFirstChild("DropBag")
	Check.that(art and art:FindFirstChild("Body"), "the model is in the game")
	local bag = run(server.Systems.DropBag).make(CF.new(0, 0, 0))
	for _, name in { "Body", "Gear", "Glow" } do
		Check.near((bag[name].CFrame.Position - art[name].CFrame.Position).Magnitude, 0, 0.001, `{name} sits where it was modelled`)
		Check.near(bag[name].CFrame.LookVector:Dot(art[name].CFrame.LookVector), 1, 0.001, `{name} faces the way it was modelled`)
	end
end
Check.that(dropped.ProximityPrompt.ObjectText:find("empty"), "and says so")

-- Splitting a stack
local function rounds()
	for _, stack in a.received.RunSync.items do
		if stack.id:match("^Ammo") and stack.n > 1 then
			return stack
		end
	end
	return nil
end
local ammo = rounds()
local had, ammoUid = ammo.n, ammo.uid
Check.equal(select(2, request(a, "SplitItem", ammoUid, had + 1)), "NotAllowed", "cannot drop more than the stack")
Check.that(not request(a, "SplitItem", ammoUid, 0), "cannot drop nothing")
World.advance(2)
Check.that(request(a, "SplitItem", ammoUid, 5), "drop part of a stack")
Check.equal(rounds().n, had - 5, "the rest stays")
Check.equal(World.workspace.Bag, dropped, "it goes into the bag that is there")
Check.equal(dropped.Gear.Transparency, 0, "which is full again")
Check.that(not dropped.ProximityPrompt.ObjectText:find("empty"), "and no longer called empty")
do
	-- What lies on another floor or behind a wall is never mixed in: nobody would find it there.
	local LootService = run(server.Systems.LootService)
	local function bagAt(offset)
		return LootService.spawn("Bag", dropped.Position + offset, { { uid = 1, id = "Bandage", n = 1 } })
	end
	Check.that(bagAt(V3.new(0, 5, 0)).part ~= dropped, "a bag on the floor above is another one")
	World.raycast = function(from, reach)
		return if reach.X ~= 0 or reach.Z ~= 0 then { Position = from + reach / 2 } else nil
	end
	Check.that(bagAt(V3.new(4, 0, 0)).part ~= dropped, "and so is one behind a wall")
	World.raycast = nil
	Check.equal(bagAt(V3.new(-4, 0, 0)).part, dropped, "close by it is the same")
	local first = nil
	for _, stack in LootService.spawn("Bag", dropped.Position, { { uid = 1, id = "Bandage", n = 1 } }).items do
		first = first or stack
	end
	Check.equal(first.id:match("^Ammo") ~= nil, true, "with what was in it")
end
World.workspace.Bag.ProximityPrompt.Triggered.fire(a)
World.advance(1.5)
Check.equal(a.received.ContainerSync.items[1].n, 5, "the bag holds the part")
Check.that(request(a, "TakeLoot", a.received.ContainerSync.id, 0), "and it can be picked up")

-- Radiation and consumables ------------------------------------------------------------------------------
move(a, safeSpot())
local runA = Runs.get(a)
runA.rad = 50
local before = runA.rad
World.advance(10)
Check.near(runA.rad - before, 0.7, 0.05, "green zone with a 30 % mask for 10 s")
local pill
for _, stack in a.received.RunSync.items do
	if stack.id == "RadAway" then
		pill = stack
	end
end
Check.that(request(a, "UseConsumable", pill.uid), "take Rad-Away")
World.advance(3.5)
Check.near(runA.rad, 26, 1, "Rad-Away removes 25")
if count(runA.items, "RadAway") > 0 then
	Check.equal(select(2, request(a, "UseConsumable", pill.uid)), "Cooldown", "Rad-Away cooldown")
end
Check.that(request(a, "PingGeiger"), "ping")
Check.equal(select(2, request(a, "PingGeiger")), "Cooldown", "ping cooldown")
runA.rad = 80
World.advance(0.5)
Check.near(runA.humanoid.WalkSpeed, 14 * 0.9, 0.01, "sick players are slower")
runA.rad = 0

-- Teleporting --------------------------------------------------------------------------------------------
local home = runA.root.Position
World.advance(3)
runA.root.CFrame = CF.new(home + V3.new(200, 0, 0))
World.advance(0.5)
Check.near((runA.root.Position - home).Magnitude, 0, 0.1, "teleports are undone")

-- Bolts --------------------------------------------------------------------------------------------------
for _ = 1, 5 do
	Check.that(request(a, "ThrowBolt", V3.new(0, 0, 1)), "throw a bolt")
	World.advance(0.6)
end
Check.equal(select(2, request(a, "ThrowBolt", V3.new(0, 0, 1))), "NoBolts", "bolts run out")

-- Extraction ---------------------------------------------------------------------------------------------
local carried = {}
for _, stack in runA.items do
	if not stack.bound then
		carried[stack.id] = (carried[stack.id] or 0) + stack.n
	end
end
local exit = a.received.MatchSync.extractions[1]
move(a, V3.new(exit.position.X, 3, 235 * math.sign(exit.position.Z)))
move(a, exit.position)
World.advance(20)
Check.that(a.received.VitalsSync.extract and a.received.VitalsSync.extract < 12, "the extraction timer runs")
move(a, exit.position * V3.new(0.6, 0.5, 1))
Check.equal(a.received.VitalsSync.extract, nil, "leaving resets the timer")
move(a, exit.position)
Runs.get(a).rad = 85
World.advance(31)
Check.equal(a.received.RunSync, "nil", "the run is over")
Check.equal(a.received.RunEnded.outcome, "Extracted", "extracted")
Check.that(a.received.ProfileSync.radSickness, "leaving with more than 80 % radiation leaves a sickness")
for id, n in carried do
	if not id:match("^Blueprint") then
		Check.equal(count(a.received.ProfileSync.stash, id), n, `{id} came home`)
	end
end
for _, stack in a.received.ProfileSync.stash do
	Check.that(table.find(a.received.ProfileSync.loadout, stack.uid), `{stack.id} is still in the backpack`)
end
Check.equal(count(a.received.ProfileSync.stash, "BoltRifle"), carried.BoltRifle or 0, "free gear cannot be kept")

-- The block resets, and the next run starts with less health ----------------------------------------------
World.advance(7)
Check.equal(a.received.MatchSync.status, "Ready", "a new block is ready")
Check.equal(World.workspace.Bag, nil, "the ground is clean")
Check.that(request(a, "RequestDeploy", ROOKIE), "second run")
Check.equal(Runs.get(a).humanoid.MaxHealth, 80, "lasting sickness lowers max health")

-- Death: loot stays in the block for others ---------------------------------------------------------------
local b = join()
request(b, "ClientReady")
Check.that(request(b, "RequestDeploy", ROOKIE), "second player joins the same run")
local runB = Runs.get(b)
move(b, V3.new(0, 3, 190)) -- away from the edge, where the other player may still stand
local dataB = DataService.get(b)
local uidOf = {}
for _, id in { "GoldIcon", "MaskT2" } do
	local uid = runB.nextUid()
	uidOf[id] = uid
	table.insert(runB.items, { uid = uid, id = id, n = 1, dur = if id == "MaskT2" then 100 else nil })
end
Check.equal(select(2, request(b, "SetPouch", uidOf.GoldIcon)), "Locked", "the pouch needs level 5")
dataB.progression.level = 5
Check.equal(select(2, request(b, "SetPouch", uidOf.MaskT2)), "NotAllowed", "no gear in the pouch")
Check.that(request(b, "SetPouch", uidOf.GoldIcon), "pouch the icon")
runB.rad = 100
World.advance(19)
Check.that(Runs.get(b) ~= nil, "100 % radiation takes about 20 s to kill")
World.advance(3)
Check.equal(b.received.RunEnded.outcome, "Died", "radiation kills")
Check.equal(b.received.RunEnded.cause, "Radiation", "cause of death")
Check.equal(count(b.received.ProfileSync.stash, "GoldIcon"), 1, "the pouch saves one item")
Check.equal(count(b.received.ProfileSync.stash, "MaskT2"), 0, "the rest is lost")
local remains = World.workspace.Remains
Check.that(remains ~= nil, "and lies in the block")
remains.ProximityPrompt.Triggered.fire(a)
World.advance(1)
Check.that(Runs.get(a).channel == nil, "but not within reach of a player far away")

-- The body: a copy that stays, whatever happens to the player and to what is on it.
local body = World.workspace.Body
Check.that(body ~= nil and body:HasTag("DeadBody"), "the body lies there")
Check.equal(body:FindFirstChildOfClass("Humanoid"), nil, "it is only a thing now")
World.advance(120)
Check.that(remains.Parent and body.Parent, "it is still there two minutes later")
local function search(player, part)
	move(player, part.Position + V3.new(0, 2.4, 3))
	part.ProximityPrompt.Triggered.fire(player)
	World.advance(2.5)
	return player.received.ContainerSync
end
local third = join()
request(third, "ClientReady")
Check.that(request(third, "RequestDeploy", ROOKIE), "a third player joins")
local onBody = search(a, remains)
Check.equal(count(onBody.items, "MaskT2"), 1, "the mask is on the body")
Check.equal(count(onBody.items, "GoldIcon"), 0, "what the pouch saved is not")
for _, stack in onBody.items do
	Check.that(not stack.bound, `{stack.id} is not free gear`)
end
Check.equal(search(third, remains).id, onBody.id, "two can search it at once")
local maskUid
for _, stack in onBody.items do
	maskUid = if stack.id == "MaskT2" then stack.uid else maskUid
end
local masksBefore = count(Runs.get(a).items, "MaskT2") + count(Runs.get(third).items, "MaskT2")
Check.that(request(a, "TakeLoot", onBody.id, maskUid), "one takes the mask")
Check.equal(select(2, request(third, "TakeLoot", onBody.id, maskUid)), "NotOwned", "the other is too late")
Check.equal(count(Runs.get(a).items, "MaskT2") + count(Runs.get(third).items, "MaskT2"), masksBefore + 1, "there is one mask, not two")
request(a, "TakeLoot", onBody.id, 0)
Check.equal(#a.received.ContainerSync.items, 0, "the body is empty")
Check.that(remains.Parent and body.Parent, "and stays")
Check.that(remains.ProximityPrompt.ObjectText:find("empty"), "marked as searched")
Check.that(request(a, "DropItem", Inventory.ofCategory(Runs.get(a).items, "mask").uid), "a drops the mask")

-- Quitting leaves a body too, and nothing of it is kept or doubled.
table.insert(Runs.get(third).items, { uid = Runs.get(third).nextUid(), id = "GoldIcon", n = 1 })
local dataThird = DataService.get(third)
Runs.get(third).ground = Runs.get(third).root.Position
World.leave(third)
World.advance(1)
Check.equal(count(DataService.stash(dataThird) or {}, "GoldIcon"), 0, "who quits keeps nothing")
local bodies, icons = 0, 0
for _, part in World.workspace:GetChildren() do
	bodies += if part.Name == "Body" then 1 else 0
	if part.Name == "Remains" and part ~= remains then
		icons += count(search(a, part).items, "GoldIcon")
	end
end
Check.equal(bodies, 2, "two bodies lie in the block")
Check.equal(icons, 1, "the icon is on the second one")

-- Leaving during a run is a death; the save is written -----------------------------------------------------
Check.that(request(b, "RequestDeploy", ROOKIE), "b goes again")
local deaths = dataB.stats.deaths
World.leave(b)
World.advance(1)
Check.equal(dataB.stats.deaths, deaths + 1, "leaving counts as death")
Check.that(World.saves[tostring(b.UserId)]:find("GoldIcon"), "saved on leave")

-- Time runs out -------------------------------------------------------------------------------------------
move(a, safeSpot())
for _ = 1, 100 do
	if not Runs.get(a) then
		break
	end
	Runs.get(a).rad = 0
	World.advance(10)
end
Check.equal(a.received.RunEnded.cause, "TimeUp", "the clock ends the run")
World.advance(7)
Check.equal(World.workspace.Body, nil, "the next match starts without bodies")
Check.equal(World.workspace.Remains, nil, "and without what was on them")

-- Anomalies ----------------------------------------------------------------------------------------------
local hurt = false
for _ = 1, 3 do
	Check.that(request(a, "RequestDeploy", ROOKIE), "anomaly run")
	World.advance(3)
	local current = Runs.get(a)
	for _, spot in markers("Anomalies") do
		if hurt or not Runs.get(a) then
			break
		end
		move(a, V3.new(spot.Position.X, 3, 235 * math.sign(spot.Position.Z)))
		move(a, spot.Position)
		World.advance(1)
		if Runs.get(a) and a.received.AnomalySync and current.lastHit and current.lastHit.cause == "Anomaly" then
			hurt = true
			AnomalyService.throwBolt(current, V3.new(0, -1, 0))
			local health = current.humanoid.Health
			World.advance(1.5)
			Check.that(a.received.AnomalySync.triggered, "a bolt reveals the anomaly")
			Check.equal(current.humanoid.Health, health, "and makes it harmless for a moment")
		end
	end
	if hurt then
		break
	end
end
Check.that(hurt, "anomalies hurt")

-- Bad input ----------------------------------------------------------------------------------------------
World.advance(2)
for _, bad in { 0 / 0, -1, "x", {}, true } do
	for _, name in { "SellItems", "BuyItems", "TakeLoot", "DropItem", "UseConsumable", "SetPouch", "ThrowBolt", "RequestDeploy" } do
		Check.that(not request(a, name, bad, bad), `{name} rejects {bad}`)
	end
end

-- Server shutdown gives the gear back ----------------------------------------------------------------------
local c = join()
request(c, "ClientReady")
DataService.get(c).currencies.rubles = 1000
World.advance(1)
if not c.received.MatchSync.canDeploy then
	World.advance(20)
end
Check.that(request(c, "BuyItems", { { id = "MaskT1", n = 1 } }), "c buys a mask")
local own = c.received.ProfileSync.stash[1]
Check.that(request(c, "RequestDeploy", { rookie = true, items = { { uid = own.uid, n = 1 } } }), "c deploys")
Check.that(DataService.get(c).run ~= nil, "the gear is noted in the save")
-- A crash never settles the run: the save still holds it, and loading returns the gear.
DataService.saveNow(c)
local crashed = World.join(c.UserId)
World.enter(crashed)
World.advance(1)
Check.equal(count(crashed.received.ProfileSync.stash, "MaskT1"), 1, "a crash returns the gear")
World.shutdown()
World.advance(1)
Check.equal(count(c.received.ProfileSync.stash, "MaskT1"), 1, "a shutdown returns the gear")
Check.equal(DataService.get(c).run, nil, "and closes the run")

-- Splitting a stack in the depot ---------------------------------------------------------------------------
do
	local d = join()
	request(d, "ClientReady")
	World.advance(1)
	local data = DataService.get(d)
	DataService.store(data, { { uid = 0, id = "AmmoMedium", n = 40 } })
	DataService.sync(d)
	local function rounds()
		local list = {}
		for _, stack in DataService.stash(data) do
			if stack.id == "AmmoMedium" then
				table.insert(list, stack)
			end
		end
		return list
	end
	local uid = rounds()[1].uid
	Check.that(request(d, "SetLoadout", uid, true), "the rounds are packed")
	Check.equal(select(2, request(d, "SplitStash", uid, 40)), "NotAllowed", "all of it is not a split")
	World.advance(1)
	Check.that(request(d, "SplitStash", uid, 15), "split 15 off")
	local two = rounds()
	Check.that(#two == 2 and two[1].n + two[2].n == 40 and #data.loadout == 2, "two stacks, both still packed")
	Check.that(request(d, "SetLoadout", if two[1].n == 15 then two[1].uid else two[2].uid, false), "one half stays home")
	World.advance(1)
	local tabs = data.progression.stashTabs
	data.progression.stashTabs = -10
	local shelf = if two[1].n == 15 then two[1].uid else two[2].uid
	Check.equal(select(2, request(d, "SplitStash", shelf, 5)), "StashFull", "a split on the shelf needs a free slot")
	data.progression.stashTabs = tabs
	Check.equal(#rounds(), 2, "and nothing changed")

	-- A save from before every gun had its own ammunition.
	DataService.saveNow(d)
	World.saves["900"] = serde.encode("json", serde.decode("json", World.saves[tostring(d.UserId)]))
	local old = serde.decode("json", World.saves["900"])
	old.version = 1
	old.currencies.rubles = 100
	old.inventory = {
		weapons = { { uid = 1, id = "BoltRifle", n = 1, dur = 80 } },
		armor = {},
		consumables = { { uid = 2, id = "Ammo", n = 50 } },
		artifacts = {},
		misc = {},
	}
	old.loadout = { 1, 2 }
	old.nextUid = 3
	old.run = nil
	World.saves["900"] = serde.encode("json", old)
	local back = World.join(900)
	World.enter(back)
	World.advance(1)
	local now = DataService.get(back)
	Check.equal(now.version, 3, "the save is new")
	local ammo = now.inventory.consumables[1]
	Check.that(ammo.id == "AmmoMedium" and ammo.n == 25 and ammo.uid == 2, "its rounds fit its rifle")
	Check.equal(now.currencies.rubles, 100, "and nothing is left over")
	Check.that(table.find(now.loadout, 2), "and they are still packed")
end

Check.equal(RadiationService.levelAt(V3.new(0, 3, 10000)), "Green", "outside every zone is green")
for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("runs")
