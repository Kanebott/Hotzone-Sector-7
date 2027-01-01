-- What is heard: every sound the code asks for exists, loudness follows the noise, doors, and the floors of the real maps.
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
local shared = World.game:GetService("ReplicatedStorage").Shared
local Runs = run(server.Systems.Runs)
local DoorService = run(server.Systems.DoorService)
local NoiseService = run(server.Systems.NoiseService)
local MutantService = run(server.Systems.MutantService)
local thinkForReal = MutantService.step
MutantService.step = function() end
World.advance(1)

local player = World.join()
World.localPlayer = player
World.game:GetService("Players").LocalPlayer = player
local client = World.side(false)
local scripts = World.game:GetService("StarterPlayer").StarterPlayerScripts.Client
local Regions = client(shared.Config.SfxRegions)
local Noise = client(shared.Config.Noise)
for sheet in client(shared.Config.Sfx).Ids do
	client(shared.Config.Sfx).Ids[sheet] = 1 -- as if uploaded
end
client(scripts.Main)
local State = client(scripts.Controllers.State)
World.enter(player)
World.advance(1)

local function wait(seconds)
	for _ = 1, math.ceil(seconds / 0.05 - 1e-6) do
		World.advance(0.05)
		World.frame(0.05)
	end
end
local function heard(name)
	local list = {}
	local region = Regions[name]
	for _, entry in World.played do
		for _, take in region.takes do
			if entry.sheet == region.sheet and entry.from == take[1] then
				table.insert(list, entry)
			end
		end
	end
	return list
end

-- Names in the code
local used = 0
for _, file in { "Sounds", "Doors", "WeaponFx", "Geiger", "Combat" } do
	local source = fs.readFile(`src/client/Controllers/{file}.luau`)
	for call in source:gmatch("Sfx%.play(%b())") do
		for name in call:gmatch('"([%a]+)"') do
			if name:match("^%u") and not ({ Sprint = 1, Crouch = 1, Electric = 1, Walk = 1, Step = 1, Shot = 1, Tired = 1, GeigerClick = 1 })[name] then
				used += 1
				Check.that(Regions[name], `{file} plays {name}, which is in no sound file`)
			end
		end
	end
end
Check.that(used > 25, `sound names found in the code: {used}`)
for _, name in { "StepHard", "StepWood", "StepSoft", "StepGround", "StepMetal", "StepWater", "ShotPistol", "ShotRifle", "ShotHeavy" } do
	Check.that(Regions[name], `{name} exists`)
end

-- Every gun has its own shot, and one more for every muzzle part it takes
local Weapons, Attachments = client(shared.Config.Weapons).Types, client(shared.Config.Attachments)
local shotNames, shotCount = {}, 0
for gun, weapon in Weapons do
	if weapon.magazine then
		shotNames["Shot" .. gun] = true
		for _, part in Attachments.Guns[gun] or {} do
			if Attachments.Types[part].slot == "Muzzle" then
				shotNames[`Shot{gun}{part}`] = true
			end
		end
	end
end
for name in shotNames do
	shotCount += 1
	Check.that(Regions[name] and #Regions[name].takes >= 2, `{name} exists, in more than one take`)
end
for name, region in Regions do
	if region.sheet == "Shots" or region.sheet == "Hushed" then
		Check.that(shotNames[name], `{name} is a sound for a gun and part that do not go together`)
	end
end
Check.that(shotCount > 50, `shots: {shotCount}`)

local voices = fs.readFile("src/client/Controllers/Sounds.luau"):split("local VOICES")[2]:split("\n}\n")[1]
for name in voices:gmatch('"(%a+)"') do
	Check.that(Regions[name], `voice {name} exists`)
end

-- In a run
local ok = World.request(player, "RequestDeploy", { rookie = true, items = {} })
Check.that(ok, "deployed")
wait(1)
local current = Runs.get(player)
local root = current.root
root.Size = V3.new(2, 2, 1)
current.humanoid.HipHeight = 2

local function go(position) -- small steps, or the movement guard puts the player back
	while (root.Position - position).Magnitude > 0.1 do
		local offset = position - root.Position
		root.CFrame = CF.new(root.Position + offset.Unit * math.min(offset.Magnitude, 5))
		wait(0.25)
		current.rad = 0
		current.humanoid.Health = 100
	end
	wait(0.5)
end
local function walk(speed, seconds)
	World.played = {}
	for _ = 1, seconds / 0.05 do
		root.CFrame += V3.new(speed * 0.05, 0, 0)
		wait(0.05)
	end
	return heard("StepHard")
end
go(V3.new(0, 3, 235))
local walking = walk(14, 5)
go(V3.new(0, 3, 235))
local sprinting = walk(20, 5)
go(V3.new(0, 3, 235))
current.humanoid.Parent:SetAttribute("Crouch", true)
local sneaking = walk(7, 2)
current.humanoid.Parent:SetAttribute("Crouch", nil)
Check.that(#walking >= 12 and #walking <= 14, `steps in 5 s of walking: {#walking}`)
Check.that(#sprinting > #walking, `sprinting has more steps: {#sprinting}`)
Check.that(sneaking[1].volume < walking[1].volume and walking[1].volume < sprinting[1].volume, "sneaking < walking < sprinting")
Check.near(walking[1].range, Noise.Walk * 3.57 * 1.25, 0.1, "steps carry as far as the noise, a little farther for players")

-- Shots: the gun's own, the one of its muzzle part, and the class sound while the files are not uploaded
do
	local sheets = client(shared.Config.Sfx).Ids
	local Inventory = run(shared.Logic.Inventory)
	for _, case in {
		{ gun = "AssaultRifle", name = "ShotAssaultRifle" },
		{ gun = "AssaultRifle", muzzle = "Suppressor", name = "ShotAssaultRifleSuppressor" },
		{ gun = "AssaultRifle", muzzle = "Brake", name = "ShotAssaultRifleBrake" },
		{ gun = "Shotgun", muzzle = "Choke", name = "ShotShotgunChoke" },
		{ gun = "Whisper", name = "ShotWhisper" },
		{ gun = "Revolver", name = "ShotRevolver" },
		{ gun = "AssaultRifle", muzzle = "Suppressor", name = "ShotRifle", missing = true },
	} do
		sheets.Shots, sheets.Hushed = if case.missing then 0 else 1, if case.missing then 0 else 1
		Inventory.add(current.items, current.nextUid, case.gun, 1)
		local stack = current.items[#current.items]
		stack.mods = if case.muzzle then { Muzzle = case.muzzle } else nil
		stack.dur = 100
		World.advance(3)
		local equipped, why = World.request(player, "EquipWeapon", stack.uid)
		Check.that(equipped, `{case.gun} in the hands: {why}`)
		World.advance(3)
		current.magazines[stack.uid] = { own = 2, bound = 0 }
		World.played = {}
		World.request(player, "Attack", root.Position + V3.new(0, 0, -50))
		wait(0.2)
		Check.equal(#heard(case.name), 1, `{case.name} is heard`)
		Inventory.take(current.items, stack.uid, 1)
	end
	sheets.Shots, sheets.Hushed = 1, 1
end

-- The Geiger counter
local function clicks(zone, seconds)
	World.played = {}
	for _ = 1, seconds / 0.05 do
		local vitals = table.clone(State.vitals)
		vitals.zone = zone
		State.vitals = vitals
		wait(0.05)
	end
	local list = {}
	for _, entry in World.played do
		if entry.sheet == "GeigerClick" then
			table.insert(list, entry)
		end
	end
	return list
end
local vitalsBefore = State.vitals
local green, yellow, red = clicks("Green", 60), clicks("Yellow", 30), clicks("Red", 30)
Check.that(#green < 45 and #yellow > 60 and #red > 2 * #yellow, `clicks per zone: {#green} in 60 s, {#yellow} and {#red} in 30 s`)
Check.that(yellow[1].volume < red[1].volume and red[1].volume <= 0.25, "louder in a worse zone, but always quiet")
local running = State.run
State.run = nil
Check.equal(#clicks("Red", 5), 0, "no clicks outside a run")
State.run, State.vitals = running, vitalsBefore

World.played = {}
wait(3)
Check.equal(#heard("Exhale") + #heard("ExhaleFresh"), 0, "a rested player is not heard breathing")
-- Sprinting until nothing is left, then a rest: without a mask, with one, and without one while the fresh file is not uploaded.
local Movement = client(scripts.Controllers.Movement)
local Inventory = run(shared.Logic.Inventory)
local ids = client(shared.Config.Sfx).Ids
local ahead = World.workspace.CurrentCamera.CFrame.LookVector * V3.new(1, 0, 1)
for _, case in { { out = "ExhaleFresh", into = "InhaleFresh", other = "Exhale" }, { out = "Exhale", into = "Inhale", other = "ExhaleFresh", mask = true }, { out = "Exhale", into = "Inhale", other = "ExhaleFresh", missing = true } } do
	ids.Fresh = if case.missing then 0 else 1
	if case.mask then
		Inventory.add(current.items, current.nextUid, "MaskT2", 1, 1130)
	else
		local mask = Inventory.ofCategory(current.items, "mask")
		if mask then
			Inventory.take(current.items, mask.uid, 1)
		end
	end
	wait(10.5)
	current.humanoid.MoveDirection, root.AssemblyLinearVelocity = ahead.Unit, ahead.Unit * 20
	Movement.sprint(true)
	wait(8.5)
	Check.equal(State.exhausted, true, "sprinting for 8.5 s empties the bar")
	Movement.sprint(false)
	current.humanoid.MoveDirection, root.AssemblyLinearVelocity = V3.zero, V3.zero
	World.played = {}
	wait(5)
	local tired = #heard(case.out)
	Check.that(tired >= 3 and tired <= 6, `{case.out} in 5 s when exhausted: {tired}`)
	Check.that(math.abs(#heard(case.into) - tired) <= 1, "in and out take turns")
	Check.equal(#heard(case.other), 0, `no {case.other} with it`)
	for _, entry in heard(case.out) do
		Check.equal(entry.high > 0, case.missing == true, "only a stand-in for a fresh sound is brightened")
	end
end
ids.Fresh = 1
for _, name in { "Exhale", "Inhale", "Gasp", "SearchQuiet", "SearchLoud", "SearchMetal", "OpenWood", "OpenMetal", "Take" } do
	Check.that(Regions[name .. "Fresh"], `{name} has a fresh recording`)
end
wait(10)
World.played = {}
wait(3)
Check.equal(#heard("Exhale") + #heard("ExhaleFresh"), 0, "after a rest the breathing stops")

-- Another player opens something
local friend = World.join()
World.enter(friend)
World.advance(1)
Check.that(World.request(friend, "RequestDeploy", { rookie = true, items = {} }), "the friend deployed")
wait(1)
local theirs = Runs.get(friend)
local ammo
for _, marker in World.workspace.Placeholder.Markers.Containers:GetChildren() do
	ammo = if marker:GetAttribute("Type") == "AmmoBox" then marker else ammo
end
local beside = ammo.PrimaryPart.Position + V3.new(0, 1, 5)
local function friendGoes(position) -- small steps here too
	while (theirs.root.Position - position).Magnitude > 0.1 do
		local offset = position - theirs.root.Position
		theirs.root.CFrame = CF.new(theirs.root.Position + offset.Unit * math.min(offset.Magnitude, 5))
		wait(0.25)
		theirs.rad, theirs.humanoid.Health = 0, 100
	end
end
friendGoes(beside)
local function search(crouch, seconds)
	theirs.crouch = crouch
	World.played = {}
	ammo.PrimaryPart.ProximityPrompt.Triggered.fire(friend)
	wait(seconds)
end
search(false, 3)
local lid = heard("OpenAmmo")
Check.equal(#lid, 1, "a friend's ammo box is heard opening, once")
Check.near(lid[1] and lid[1].range or 0, Noise.SearchLoud * 3.57 * 1.25, 0.1, "as far as the noise carries")
Check.that(#heard("SearchMetal") >= 1, "then hands inside")
wait(3)
Check.equal(theirs.root.Parent:GetAttribute("Search"), nil, "the search is over")
World.played = {}
wait(3)
Check.equal(#heard("SearchMetal"), 0, "and silent")
search(true, 4)
lid = heard("OpenAmmo")
Check.near(lid[1] and lid[1].range or 0, Noise.SearchQuiet * 3.57 * 1.25, 0.1, "crouched it carries only a few steps")
Check.that(#heard("SearchQuiet") >= 1 and #heard("SearchMetal") == 0, "and the hands are quiet too")
friendGoes(beside + V3.new(0, 0, 20))
wait(0.5)
World.played = {}
wait(3)
Check.equal(#heard("SearchQuiet"), 0, "walking away ends it")
-- The friend extracts: an alarm for everybody else, nothing for the mutants
local Extraction = client(shared.Config.Extraction)
local exit = State.match.extractions[1]
friendGoes(V3.new(exit.position.X, 3, 235 * math.sign(exit.position.Z)))
friendGoes(exit.position)
local emitted = {}
NoiseService.listen(function(position)
	table.insert(emitted, position)
end)
World.played = {}
friend.received.ExtractionAlarm = nil
wait(10)
local alarms = heard("Alarm")
Check.that(#alarms >= 2 and #alarms <= 3, `alarms in 10 s of extracting: {#alarms}`)
Check.near(alarms[1] and alarms[1].range or 0, Extraction.AlarmMetres * 3.57 * 1.25, 0.1, "heard across the map")
Check.that(Regions.Alarm.takes[1][2] / 0.95 < Extraction.AlarmEvery, "one alarm ends before the next")
Check.equal(friend.received.ExtractionAlarm, nil, "who extracts does not hear the own alarm")
Check.equal(#emitted, 0, "no mutant hears any of it")
friendGoes(exit.position * V3.new(0.5, 1, 1))
wait(2)
World.played = {}
wait(6)
Check.equal(#heard("Alarm"), 0, "it stops when nobody is extracting")
World.leave(friend)
wait(1)
World.played = {}
World.game:GetService("ReplicatedStorage").Shared.Remotes.StashOpened:FireAllClients(ammo.PrimaryPart)
Check.equal(#heard("OpenStash"), 1, "the stash of the lobby has a sound")

-- Doors
local noises = {}
NoiseService.listen(function(_, studs)
	table.insert(noises, studs)
end)
local model = World.workspace.Placeholder.Markers.Doors:GetChildren()[1]
local leaf = model.PrimaryPart
local prompt = leaf:FindFirstChild("ProximityPrompt")
local shut = leaf.CFrame
local function press()
	noises = {}
	World.played = {}
	World.game:GetService("ProximityPromptService").PromptTriggered.fire(prompt, player)
end
press()
Check.equal(#noises, 0, "a door out of reach does not move")
go((shut * CF.new(0, 0, 3)).Position * V3.new(1, 0, 1) + V3.new(0, 3, 0))
press()
Check.near(noises[1] or 0, Noise.DoorFast * 3.57, 0.1, "thrown open: loud")
local loud = heard("DoorFast")[1]
wait(0.6)
Check.that((leaf.CFrame.Position - shut.Position).Magnitude > 2, "the door is open")
Check.near((leaf.CFrame * V3.new(-3, 0, 0) - shut * V3.new(-3, 0, 0)).Magnitude, 0, 0.01, "it turns round its hinge")
press()
wait(0.6)
Check.near((leaf.CFrame.Position - shut.Position).Magnitude, 0, 0.01, "and closes again")
current.crouch = true
press()
Check.near(noises[1] or 0, Noise.DoorSlow * 3.57, 0.1, "opened crouched: quiet")
Check.that(heard("DoorSlow")[1] and heard("DoorSlow")[1].range < loud.range, "and quieter to the ear")
Check.equal(leaf.CanCollide, false, "a moving door blocks nobody")
wait(1)
press()
Check.equal(#noises, 0, "a moving door cannot be used")
wait(2)
Check.equal(leaf.CanCollide, true, "it is solid again")
press()
wait(2.5)
current.crouch = false
Check.equal(DoorService.closedAt(shut.Position + V3.new(0, 0, 1)) ~= nil, true, "a mutant finds the closed door in its way")

-- A hunter comes through it, a stroller does not.
World.raycast = function(from, reach)
	-- The closed door as a wall across the whole house front.
	local z = shut.Position.Z
	if model.PrimaryPart.CanQuery and (leaf.CFrame.Position - shut.Position).Magnitude < 0.1 and reach.Z ~= 0 then
		local t = (z - from.Z) / reach.Z
		return if t >= 0 and t <= 1 then { Position = from + reach * t } else nil
	end
	return nil
end
World.path = function(from, to)
	return { from, V3.new(shut.Position.X, 0, shut.Position.Z), to }
end
go(V3.new(shut.Position.X, 3, shut.Position.Z + 12))
MutantService.step = function(dt)
	thinkForReal(dt, 0)
end
MutantService.spawn("BlindOne", V3.new(shut.Position.X, 0, shut.Position.Z - 14), 1)
World.played = {}
for _ = 1, 8 do
	NoiseService.emit(root.Position, 60)
	wait(0.5)
end
Check.that((leaf.CFrame.Position - shut.Position).Magnitude > 2, "a hunting mutant throws the door open")
Check.that(#heard("DoorFast") >= 1, "which is heard")
Check.that(#heard("BlindAlert") + #heard("BlindAttack") + #heard("BlindIdle") > 0, "the mutant has a voice")
MutantService.clear()
MutantService.step = function() end
World.raycast = nil

-- Floors of the real maps, at the places where players start and search
local Floors = client(scripts.Controllers.Floors)
for _, file in fs.readDir("assets/blocks") do
	local id = file:match("^(.+)%.rbxm$")
	if id then
		local block = roblox.deserializeModel(fs.readFile(`assets/blocks/{file}`))[1]
		Floors.clear()
		for _, mesh in block.Geometry:GetDescendants() do
			if mesh.ClassName == "MeshPart" then
				Floors.add(mesh.Name, mesh.CFrame, mesh.Size)
			end
		end
		local found, total, kinds = 0, 0, {}
		for _, name in { "PlayerSpawns", "MutantSpawns", "Containers" } do
			local folder = block.Markers:FindFirstChild(name)
			for _, marker in if folder then folder:GetChildren() else {} do
				local part = if marker.ClassName == "Model" then marker.PrimaryPart else marker
				local surface = Floors.at(part.CFrame.Position - V3.new(0, part.Size.Y / 2, 0))
				total += 1
				if surface then
					found += 1
					kinds[surface] = (kinds[surface] or 0) + 1
				end
			end
		end
		local text = ""
		for kind, n in kinds do
			text ..= ` {kind} {n}`
		end
		if process.env.SHOW_FLOORS then
			print(`  {id}: {found} of {total} known,{text}`)
		end
		-- The sewers are mostly bare concrete, which is the default anyway.
		Check.that(found >= total * (if id == "Sewers" then 0.35 else 0.8), `{id}: only {found} of {total} floors known`)
	end
end

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("sound")
