-- Weapons and mutants against the real server scripts.
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3, CF = roblox.Vector3, roblox.CFrame
World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local game = World.game
local Systems = game:GetService("ServerScriptService").Server.Systems
local Shared = game:GetService("ReplicatedStorage").Shared
local Runs = run(Systems.Runs)
local MutantService = run(Systems.MutantService)
local NoiseService = run(Systems.NoiseService)
local Inventory = run(Shared.Logic.Inventory)
local Codec = run(Shared.Net.MutantCodec)
local request = World.request

local think = MutantService.step
local seconds = 0
local directing = false
MutantService.step = function(dt)
	if directing then
		think(dt, seconds)
	else
		-- Without the director: it is asked again only after its interval.
		think(dt, 0)
	end
end
World.advance(1)

local function deploy()
	local player = World.join()
	World.enter(player)
	World.advance(1)
	Check.that(request(player, "RequestDeploy", { rookie = true, items = {} }), "deploy")
	return player, Runs.get(player)
end
local function calm()
	-- Removes what the director spawned and keeps it quiet for one interval.
	MutantService.clear()
	World.advance(0.15)
	for id in MutantService.all() do
		MutantService.all()[id] = nil
	end
end
local function only()
	local _, mutant = next(MutantService.all())
	return mutant
end

local a, runA = deploy()
World.advance(3)
local origin = V3.new(0, 3, 200)
runA.root.CFrame = CF.new(origin)
-- The guard would put the player back, so make this the known position.
local guard = run(Systems.MovementGuard)
local guardStep = guard.step
guard.step = function() end
runA.rad = 0

-- Weapon basics ------------------------------------------------------------------------------------------
Check.equal(Runs.held(runA).id, "BoltRifle", "the rookie rifle is in hand")
Check.equal(a.received.RunSync.magazine, 5, "and loaded")
Check.equal(a.received.RunSync.ammo, 15, "with rounds in the bag")
Check.that(a.Character:FindFirstChild("HeldWeapon"), "the weapon model is in the hand")
calm()
MutantService.spawn("BlindOne", V3.new(0, 0, 170), 1)
local blindOne = only()
local function aimAt(mutant)
	return mutant.position + V3.new(0, mutant.config.height, 0)
end
request(a, "Attack", aimAt(blindOne))
Check.equal(blindOne.health, 2, "a bolt rifle hit does 58")
request(a, "Attack", aimAt(blindOne))
Check.equal(blindOne.health, 2, "the next shot has to wait")
Check.equal(a.received.MagazineSync.magazine, 4, "one round used")
World.advance(1.4)
request(a, "Attack", aimAt(blindOne))
Check.equal(blindOne.state, "Dead", "two hits kill a Blind One")
Check.equal(runA.kills, 1, "the kill counts")
World.advance(5)
Check.equal(MutantService.all()[blindOne.id], nil, "the body disappears")

-- Walls
calm()
MutantService.spawn("BlindOne", V3.new(0, 0, 170), 1)
World.raycast = function(from, reach)
	if reach.Magnitude > 20 and math.abs(reach.Unit.Y) < 0.5 then
		return { Position = from + reach.Unit * 10 }
	end
	return nil
end
request(a, "Attack", aimAt(only()))
Check.equal(only().health, 60, "bullets do not go through walls")
World.raycast = nil

-- Reload keeps free rounds free
calm()
World.advance(1.5)
Check.that(request(a, "Reload"), "reload")
Check.equal(select(2, request(a, "Reload")), "Busy", "only one reload at a time")
World.advance(3.2)
Check.equal(a.received.RunSync.magazine, 5, "the magazine is full")
Check.equal(select(2, request(a, "Reload")), "Full", "no reload when full")
local bound, own = 0, 0
Runs.unload(runA)
for _, stack in runA.items do
	if stack.id == "AmmoMedium" then
		if stack.bound then
			bound += stack.n
		else
			own += stack.n
		end
	end
end
Check.equal(own, 0, "free rounds never turn into real ones")
Check.equal(bound, 17, "and none are lost")
Runs.load(runA, Runs.held(runA))

-- Wear, jams, repair
local rifle = Runs.held(runA)
rifle.dur = 0
local jams = 0
for _ = 1, 40 do
	World.advance(1.5)
	runA.rad = 0
	Runs.load(runA, rifle)
	runA.magazines[rifle.uid].own = 5
	request(a, "Attack", origin + V3.new(0, 0, -50))
	jams += if a.received.ShotFx.jam then 1 else 0
end
Check.that(jams > 8 and jams < 32, `a broken weapon jams about half the time, got {jams} of 40`)
Inventory.add(runA.items, runA.nextUid, "RepairKit", 1)
local kit = Inventory.ofCategory(runA.items, "tool")
World.advance(2)
Check.that(request(a, "UseConsumable", kit.uid), "use a repair kit")
World.advance(5.5)
Check.equal(rifle.dur, 50, "a repair kit restores 50 %")

-- Melee and switching
Inventory.add(runA.items, runA.nextUid, "Axe", 1)
local axe = runA.items[#runA.items]
Check.that(request(a, "EquipWeapon", axe.uid), "switch to the axe")
calm()
MutantService.spawn("Burrower", origin - V3.new(0, 3, 7), 1)
local burrower = only()
request(a, "Attack", aimAt(burrower))
Check.equal(burrower.health, 130, "a buried Burrower cannot be hit")
burrower.mode = "surface"
burrower.modeUntil = math.huge
World.advance(1.2)
request(a, "Attack", aimAt(burrower))
Check.equal(burrower.health, 88, "an axe hit does 42")
Check.that(request(a, "DropItem", axe.uid), "drop the axe")
Check.equal(Runs.held(runA).id, "BoltRifle", "the rifle is back in hand")

-- Blind Ones hear, they do not see ---------------------------------------------------------------------------
calm()
MutantService.spawn("BlindOne", V3.new(0, 0, 170), 1)
blindOne = only()
blindOne.modeUntil = World.now() + 1000 -- no strolling
runA.humanoid.Health = 100
World.advance(5)
Check.equal(runA.humanoid.Health, 100, "a silent player is not noticed")
Check.equal(blindOne.mode, "patrol", "the Blind One stays calm")
NoiseService.emit(origin, 20)
World.advance(0.2)
Check.equal(blindOne.mode, "chase", "a noise draws it")
World.advance(5)
Check.that(runA.humanoid.Health < 100, "it attacks at the place of the noise")
Check.equal(runA.lastHit.cause, "BlindOne", "for the right reason")
NoiseService.emit(origin + V3.new(60, 0, 0), 25)
World.advance(6)
Check.that((blindOne.position - origin).Magnitude > 30, "a bolt far away lures it off")

-- Stepping back avoids the hit
calm()
runA.humanoid.Health = 100
MutantService.spawn("BlindOne", origin - V3.new(0, 3, 4), 1)
World.advance(0.2)
Check.equal(only().state, "Attack", "the attack is announced")
runA.root.CFrame = CF.new(origin + V3.new(0, 0, 20))
World.advance(0.6)
Check.equal(runA.humanoid.Health, 100, "moving away during the windup works")
runA.root.CFrame = CF.new(origin)

-- Burrower -----------------------------------------------------------------------------------------------
calm()
MutantService.spawn("Burrower", V3.new(0, 0, 160), 1)
burrower = only()
runA.humanoid.Health = 100
World.advance(5)
Check.equal((burrower.position - V3.new(0, 0, 160)).Magnitude, 0, "a Burrower does not feel someone who stands still")
local warned = 0
for _ = 1, 100 do
	NoiseService.emit(origin, 9) -- walking about
	World.advance(0.1)
	if burrower.mode == "emerge" then
		warned += 0.1
	end
	if burrower.mode == "surface" then
		break
	end
end
Check.near(warned, 1.4, 0.25, "it needs 1.4 s to break through")
Check.near(runA.humanoid.Health, 70, 1, "the ambush does 30")
Check.that(Runs.stunned(runA), "and stuns")
World.advance(0.3)
Check.equal(runA.humanoid.WalkSpeed, 0, "stunned players cannot move")
Check.that(a.received.VitalsSync.stunned, "the client knows")
World.advance(2)
Check.that(runA.humanoid.WalkSpeed > 0, "the stun ends after 2 s")

-- Pack Hunters -------------------------------------------------------------------------------------------
calm()
runA.humanoid.Health = 100
request(a, "SetCrouch", true)
Check.equal(runA.humanoid.WalkSpeed, 7, "crouched is slow")
Check.equal(runA.root.Parent:GetAttribute("Crouch"), true, "others can see it")
MutantService.spawn("PackHunter", V3.new(0, 0, 110), 4)
World.advance(1)
Check.equal(only().mode, "patrol", "a pack does not see a crouched player from 25 m")
request(a, "SetCrouch", false)
World.advance(0.3)
local pack = {}
local howling = 0
for _, mutant in MutantService.all() do
	table.insert(pack, mutant)
	howling += if mutant.state == "Howl" then 1 else 0
end
Check.equal(howling, 1, "one howls first")
World.advance(2)
Check.equal(runA.humanoid.Health, 100, "nobody attacks during the howl")
local most, pounced = 0, false
for _ = 1, 60 do
	World.advance(0.1)
	runA.humanoid.Health = math.max(runA.humanoid.Health, 60)
	local lunging = 0
	for _, mutant in pack do
		pounced = pounced or mutant.state == "Pounce"
		lunging += if mutant.mode == "lunge" then 1 else 0
	end
	most = math.max(most, lunging)
end
Check.equal(runA.lastHit.cause, "PackHunter", "then the pack attacks")
Check.that(most >= 1 and most <= 2, `at most two attack at once, got {most}`)
Check.that(pounced, "they also leap from farther away")
runA.root.CFrame = CF.new(origin + V3.new(0, 0, 400))
World.advance(2) -- a leap is finished first
for _, mutant in pack do
	Check.equal(mutant.mode, "patrol", "far away prey is given up")
end
runA.root.CFrame = CF.new(origin)

-- Around a wall
calm()
MutantService.spawn("BlindOne", V3.new(0, 0, 170), 1)
blindOne = only()
World.raycast = function(from, reach)
	-- A wall at z = 185 from x = -20 to 20.
	local to = from + reach
	if math.abs(reach.Y) < 1 and (from.Z - 185) * (to.Z - 185) < 0 then
		local x = from.X + (to.X - from.X) * (185 - from.Z) / (to.Z - from.Z)
		return if math.abs(x) < 20 then { Position = V3.new(x, from.Y, 185) } else nil
	end
	return nil
end
World.path = function(from, to)
	return { from, V3.new(26, 0, 180), V3.new(26, 0, 190), to }
end
runA.humanoid.Health = 100
for _ = 1, 16 do
	NoiseService.emit(origin, 20)
	World.advance(0.5)
end
Check.that(runA.humanoid.Health < 100, "mutants find the way around a wall")
World.raycast, World.path = nil, nil

-- Abilities ----------------------------------------------------------------------------------------------
local Abilities = run(Shared.Config.Mutants).Abilities

-- The Ripper warns, runs very fast, and is out of breath
calm()
runA.root.CFrame = CF.new(origin)
runA.humanoid.Health = 100
MutantService.spawn("Ripper", origin + V3.new(0, -3, -100), 1)
local ripper = only()
local order, fastest = {}, 0
for _ = 1, 120 do
	local before = ripper.position
	World.advance(0.1)
	runA.humanoid.Health = math.max(runA.humanoid.Health, 60)
	fastest = math.max(fastest, (ripper.position - before).Magnitude / 0.1)
	if order[#order] ~= ripper.state then
		table.insert(order, ripper.state)
	end
	if ripper.state == "Tired" then
		break
	end
end
local names = table.concat(order, " ")
Check.that(names:find("Shriek Sprint Tired"), `a Ripper warns, sprints and tires, got {names}`)
Check.near(fastest, Abilities.Ripper.speed, 5, "it is faster than anyone can run")
Check.equal(runA.lastHit.cause, "Ripper", "it hits someone who stands still")
local resting = ripper.position
World.advance(1.5)
Check.equal((ripper.position - resting).Magnitude, 0, "then it stands still for a while")

-- The wave of a Burrower goes under someone who jumps
local function slam(height)
	calm()
	runA.root.CFrame = CF.new(origin)
	runA.stunnedUntil = 0
	MutantService.spawn("Burrower", origin + V3.new(0, -3, -15), 1)
	local mutant = only()
	World.advance(0.1)
	runA.humanoid.Health = 100
	mutant.mode, mutant.modeUntil = "surface", World.now() + 4
	World.advance(1)
	Check.equal(mutant.state, "Shriek", "it rears up first")
	runA.root.CFrame = CF.new(origin + V3.new(0, height, 0))
	World.advance(2)
	return 100 - runA.humanoid.Health
end
Check.near(slam(0), Abilities.Burrower.damage, 1, "the wave hurts who stands on the ground")
Check.near(slam(4), 0, 1, "but not who jumps")

-- After a Blind One lost someone it screams, and hears who moves
calm()
runA.root.CFrame = CF.new(origin)
MutantService.spawn("BlindOne", origin + V3.new(0, -3, -40), 1)
blindOne = only()
local screamed = false
for _ = 1, 150 do
	if blindOne.mode ~= "chase" and blindOne.state ~= "Shriek" then
		NoiseService.emit(blindOne.position + V3.new(0, 0, -6), 10)
	end
	World.advance(0.1)
	blindOne.modeUntil = math.min(blindOne.modeUntil, World.now() + 0.5)
	if blindOne.state == "Shriek" then
		screamed = true
		break
	end
end
if not screamed then
	-- It does so in 7 of 10 cases, at most every few seconds.
	print("    note: no scream in 15 s")
else
	-- There is time to stop after the scream: moving until it listens costs nothing.
	World.advance(1.5)
	runA.root.CFrame = CF.new(origin + V3.new(4, 0, 0))
	World.advance(1.6)
	Check.that(blindOne.mode ~= "chase", "moving before it listens is safe")
	World.advance(0.6)
	runA.root.CFrame = CF.new(origin + V3.new(8, 0, 0))
	World.advance(1.4)
	Check.equal(blindOne.mode, "chase", "whoever moves while it listens is found")
end
runA.root.CFrame = CF.new(origin)
runA.humanoid.Health = 100

-- PvP ----------------------------------------------------------------------------------------------------
calm()
local b, runB = deploy()
runB.root.CFrame = CF.new(origin + V3.new(0, 0, -30))
Runs.equip(runA, rifle.uid)
rifle.dur = 100
local function shootB()
	World.advance(1.5)
	runA.rad, runB.rad = 0, 0
	calm()
	runA.magazines[rifle.uid] = { own = 5, bound = 0 }
	local before = runB.humanoid.Health
	request(a, "Attack", runB.root.Position)
	return before - runB.humanoid.Health
end
Check.equal(shootB(), 0, "new players are protected")
runB.startedAt -= 60
runA.startedAt -= 60
Check.near(shootB(), 58, 1, "after that players can fight")
Inventory.add(runB.items, runB.nextUid, "VestHeavy", 1)
runB.humanoid.Health = 100
Check.near(shootB(), 58 * 0.7, 1, "armor helps")

-- A hit limps and bleeds; squad mates cannot hit each other; snipers hit hardest.
local HitGame = run(Shared.Config.Game)
runB.humanoid.Health = 100
a.received.HitFx = nil
shootB()
Check.equal(a.received.HitFx and a.received.HitFx.userId, b.UserId, "everybody hears who bleeds")
World.advance(0.3)
Check.near(runB.humanoid.WalkSpeed, HitGame.WalkSpeed * HitGame.Hurt.Speed, 0.01, "a hit player limps")
World.advance(3)
Check.near(runB.humanoid.WalkSpeed, HitGame.WalkSpeed, 0.01, "and then walks again")
runA.squad, runB.squad = "s", "s"
a.received.HitFx = nil
Check.equal(shootB(), 0, "squad mates cannot hurt each other")
Check.equal(a.received.HitFx, nil, "and do not bleed")
runA.squad, runB.squad = nil, nil
local Guns = run(Shared.Config.Weapons).Types
local hardest = 0
for id, gun in Guns do
	if not (id:match("Sniper") or id:match("MarksmanRifle") or id == "RangerRifle" or id == "FiftyCal") then
		hardest = math.max(hardest, gun.damage * (gun.pellets or 1))
	end
end
Check.that(Guns.SniperRifle.damage > hardest and Guns.HeavySniper.damage > hardest and Guns.FiftyCal.damage > Guns.HeavySniper.damage, "snipers hit hardest")
local Scope = run(Shared.Logic.Scope)
Check.equal(Scope.magnification("ScopeLong", 1), 5, "the long scope starts at 5x")
Check.equal(Scope.magnification("ScopeLong", Scope.step("ScopeLong", 4, 1)), 25, "and stops at 25x")
Check.equal(Scope.magnification("Scope", 1), nil, "the old scope is fixed")
Check.that(Scope.fov(25) < Scope.fov(4), "more magnification, narrower view")
runB.humanoid.Health = 100
local exit = a.received.MatchSync and a.received.MatchSync.extractions[1]
	or (request(a, "ClientReady") and nil)
	or a.received.MatchSync.extractions[1]
runB.humanoid.Health = 100
runB.root.CFrame = CF.new(exit.position + V3.new(exit.size.X / 2 + 20, 0, 0))
runA.root.CFrame = CF.new(runB.root.Position + V3.new(60, 0, 0))
Check.equal(shootB(), 0, "no fighting around extraction points")
runB.root.CFrame = CF.new(origin + V3.new(0, 0, -30))
runA.root.CFrame = CF.new(origin)
runB.humanoid.Health = 20
shootB()
World.advance(0.5)
Check.equal(b.received.RunEnded.cause, "Stalker", "killed by a player")

-- Director -----------------------------------------------------------------------------------------------
directing = true
seconds = 100
World.raycast = function(from, reach)
	-- Fog: nobody sees farther than 40 studs, so mutants can appear unseen.
	return if reach.Magnitude > 40 and math.abs(reach.Unit.Y) < 0.5 then { Position = from + reach.Unit * 40 } else nil
end
MutantService.clear()
runA.root.CFrame = CF.new(0, 3, 65)
local highest, hunters = 0, 0
for _ = 1, 60 do
	World.advance(2)
	runA.humanoid.Health = 100
	runA.rad = 0
	local cost = 0
	for _, mutant in MutantService.all() do
		cost += if mutant.health > 0 then mutant.config.cost else 0
		hunters += if mutant.type == "PackHunter" then 1 else 0
	end
	highest = math.max(highest, cost)
end
Check.that(highest > 0, "the director sends mutants")
-- The budget, plus what a kind that has not come for a while may add on top of it.
Check.that(highest <= 8 + 5 + 0.8 * 1.5 * 100 / 60 + run(Shared.Config.Mutants).Director.debutExtra, `but not too many, got {highest}`)
Check.equal(hunters, 0, "and no Pack Hunters in the first three minutes")
directing = false

-- Stealth ------------------------------------------------------------------------------------------------
local Noise = run(Shared.Config.Noise)
local crates = World.workspace.Placeholder.Markers.Containers:GetChildren()
local function search(number, crouch)
	calm()
	runA.channel = nil
	World.advance(30) -- the alert meter runs empty
	request(a, "SetCrouch", crouch)
	local part = crates[number].PrimaryPart
	runA.root.CFrame = CF.new(part.Position + V3.new(0, 1, 5))
	runA.humanoid.Health = 100
	calm()
	part.ProximityPrompt.Triggered.fire(a)
	local duration = a.received.ChannelSync.seconds
	local quiet = a.received.ChannelSync.quiet
	local loudest, alert = 0, 0
	for _ = 1, 80 do
		World.advance(0.1)
		runA.humanoid.Health, runA.rad = 100, 0
		local view = a.received.StealthSync
		loudest = math.max(loudest, view.noise)
		alert = math.max(alert, view.alert)
	end
	return duration, quiet, loudest, alert
end
local fast, fastQuiet, loud, alarm = search(1, false)
local slow, slowQuiet, soft, still = search(1, true)
Check.near(slow / fast, Noise.QuietSearchTime, 0.01, "a crouched search takes longer")
Check.that(slowQuiet and not fastQuiet, "the client knows which one it is")
Check.near(loud, Noise.SearchLoud, 0.1, "searching while standing is loud")
Check.near(soft, Noise.SearchQuiet, 0.1, "searching while crouched is quiet")
Check.that(alarm > 0.5 and still == 0, `only the loud one alarms, got {alarm} and {still}`)

-- Too loud
calm()
request(a, "SetCrouch", false)
runA.root.CFrame = CF.new(0, 3, 65)
runA.humanoid.Health = 100
World.advance(40)
calm()
MutantService.spawn("BlindOne", V3.new(100, 0, 65), 1)
local sleeper = only()
sleeper.modeUntil = World.now() + 1000
NoiseService.emit(runA.root.Position, 80)
NoiseService.emit(runA.root.Position, 80)
World.advance(0.1)
Check.equal(a.received.StealthSync.rush, true, "the client hears about the rush")
Check.equal(sleeper.mode, "chase", "a mutant nearby runs to the player")
local count = 0
for _ in MutantService.all() do
	count += 1
end
Check.that(count >= 3, `and more join in, got {count}`)
runA.root.CFrame = CF.new(0, 3, 85) -- without a sound
World.advance(0.3)
Check.near(sleeper.goal.Z, 85, 0.1, "during the hunt they know where the player goes")
NoiseService.emit(runA.root.Position, 80)
NoiseService.emit(runA.root.Position, 80)
runA.humanoid.Health = 100
World.advance(0.3)
Check.that(not a.received.StealthSync.rush, "the next rush takes a while")
World.raycast = nil
calm()

-- hits
local Hit = run(Shared.Logic.Hit)
local ahead = V3.new(0, 0, -1)
local crowd = {
	{ position = V3.new(0, 0, -30), radius = 2 },
	{ position = V3.new(1, 0, -10), radius = 2 },
	{ position = V3.new(0, 0, 5), radius = 2 },
}
Check.equal(Hit.ray(V3.zero, ahead, 100, crowd), 2, "the nearest target in the line is hit")
Check.equal(Hit.ray(V3.zero, ahead, 5, crowd), nil, "a wall or the range stops the shot")
Check.equal(Hit.ray(V3.zero, V3.new(1, 0, 0), 100, crowd), nil, "a miss")
Check.equal(Hit.swing(V3.zero, ahead, 9, crowd), 2, "melee reaches what is in front")
Check.equal(Hit.swing(V3.zero, ahead, 4, { crowd[3] }), nil, "but not what is behind")
for _ = 1, 200 do
	local angle = math.deg(math.acos(math.min(1, Hit.spread(ahead, 5, math.random):Dot(ahead))))
	Check.that(angle <= 5.01, "spread stays inside its cone")
end

-- Wire format --------------------------------------------------------------------------------------------
local packed = Codec.pack({
	{ id = 7, type = "Burrower", state = "Emerge", health = 0.5, position = V3.new(-712.34, 6.2, 80), yaw = -1 },
})
local view = Codec.unpack(packed)[1]
Check.that(view.id == 7 and view.type == "Burrower" and view.state == "Emerge", "mutants survive the wire")
Check.that((view.position - V3.new(-712.34, 6.2, 80)).Magnitude < 0.1, "with their position")
Check.near(view.yaw, 2 * math.pi - 1, 0.03, "and direction")
Check.that(buffer.len(Codec.pack(table.create(100, view))) < 1000, "never more than an unreliable remote can carry")

-- Two guns, few rounds: both come loaded, and switching never changes what is in them ----------------------
do
	local c, runC = deploy()
	runC.items = {}
	runC.magazines = {}
	Inventory.add(runC.items, runC.nextUid, "AssaultRifle", 1)
	Inventory.add(runC.items, runC.nextUid, "ServicePistol", 1)
	Inventory.add(runC.items, runC.nextUid, "AmmoMedium", 12)
	Inventory.add(runC.items, runC.nextUid, "AmmoLight", 8)
	local rifle, pistol = runC.items[1], runC.items[2]
	Runs.loadAll(runC)
	Check.equal(runC.magazines[rifle.uid].own, 12, "the rifle takes its own rounds")
	Check.equal(runC.magazines[pistol.uid].own, 8, "the pistol is not empty")
	for _, gun in { rifle, pistol, rifle, pistol } do
		World.advance(1.1)
		Check.that(request(c, "EquipWeapon", gun.uid), "switch")
		Check.equal(c.received.RunSync.magazine, if gun == rifle then 12 else 8, "with its own rounds")
	end

	-- Squad mates are sent to each other; leaning is only for those down the sights.
	runC.squad, runA.squad = "s", "s"
	runA.humanoid.Health = 100
	World.advance(0.6)
	Check.equal(#c.received.MateSync, 1, "one mate")
	Check.equal(c.received.MateSync[1].position, runA.root.Position, "where they stand")
	Check.equal(c.received.MateSync[1].userId, a.UserId, "and who they are")
	World.game:GetService("ReplicatedStorage").Shared.Remotes.SetLean.OnServerEvent.fire(c, 1)
	Check.equal(runC.lean, -1, "leaning left")
	World.game:GetService("ReplicatedStorage").Shared.Remotes.SetAim.OnServerEvent.fire(c, false)
	Check.equal(runC.lean, nil, "standing up with the sights down")
end

-- Laser sight, night vision goggles, day and night --------------------------------------------------------
do
	local DayNight = run(Shared.Logic.DayNight)
	Check.equal(select(2, DayNight.at(0, nil)), 0, "the cycle starts by day")
	Check.equal(select(2, DayNight.at(run(Shared.Config.DayNight).CycleSeconds * 0.7, nil)), 1, "and has a night")
	Check.equal(select(2, DayNight.at(0, "Night")), 1, "night can be forced")

	local d, runD = deploy()
	World.advance(3)
	local from = V3.new(0, 3, 400)
	runD.root.CFrame = CF.new(from)
	calm()
	local Remotes = Shared.Remotes
	local function point(aim)
		World.advance(0.2)
		Remotes.LaserAim.OnServerEvent.fire(d, aim)
		return d.Character:GetAttribute("Laser")
	end
	local ahead = from + V3.new(0, 1.5, -20)
	Check.equal(point(ahead), nil, "no laser on the gun, no line")
	Runs.held(runD).mods = { Tactical = "Laser" }
	local far = point(ahead)
	Check.that(far and (far - from).Magnitude > 40, "with nothing in the way the line runs to the gun's range")
	World.raycast = function(start, reach)
		return { Position = start + reach.Unit * 10 }
	end
	Check.near((point(ahead) - (from + V3.new(0, 1.5, 0))).Magnitude, 10, 0.01, "it stops at a wall")
	World.raycast = nil
	MutantService.spawn("BlindOne", V3.new(0, 0, 390), 1)
	local mutant = only()
	local hit = point(aimAt(mutant))
	Check.that(hit and (hit - aimAt(mutant)).Magnitude <= mutant.config.radius + 0.01, "it stops on what would be hit")
	Check.equal(point(V3.new(0, -9999, 0)), nil, "a point far below switches it off")
	Check.that(point(ahead), "on again")
	Remotes.SetTactical.OnServerEvent.fire(d, false)
	Check.equal(d.Character:GetAttribute("Laser"), nil, "F switches it off")
	calm()

	Check.equal(d.Character:FindFirstChild("NightVisionGoggles"), nil, "no goggles without any")
	if not d.Character:FindFirstChild("Head") then
		local head = World.new("Part")
		head.Name, head.Parent = "Head", d.Character
	end
	Inventory.add(runD.items, runD.nextUid, "NightVision", 1)
	Runs.sync(runD)
	Check.that(d.Character:FindFirstChild("NightVisionGoggles"), "goggles in the bag are worn on the head")
end

guard.step = guardStep
for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("fights")
