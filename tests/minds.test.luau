-- The five kinds with one rule each, against the real server scripts.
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
local LootService = run(Systems.LootService)
local NoiseService = run(Systems.NoiseService)
local Inventory = run(Shared.Logic.Inventory)
local Codec = run(Shared.Net.MutantCodec)
local Mutants = run(Shared.Config.Mutants)
local Game = run(Shared.Config.Game)
local METRE = Game.StudsPerMeter
local request = World.request

local think = MutantService.step
MutantService.step = function(dt)
	think(dt, 0) -- the director is asked again only after its interval
end
World.advance(1)

local player = World.join()
World.enter(player)
World.advance(1)
Check.that(request(player, "RequestDeploy", { rookie = true, items = {} }), "deploy")
local me = Runs.get(player)
World.advance(3)
local guard = run(Systems.MovementGuard)
guard.step = function() end

local origin = V3.new(0, 3, 200)
local ground = V3.new(0, 0, 200)
-- Built from axes: some Lune versions turn CFrame.lookAt the wrong way round.
local function stand(at, looking)
	local back = -(looking or V3.new(0, 0, -1)).Unit
	local right = V3.new(0, 1, 0):Cross(back).Unit
	me.root.CFrame = CF.fromMatrix(at, right, back:Cross(right), back)
end
local function calm()
	MutantService.clear()
	World.advance(0.15)
	for id in MutantService.all() do
		MutantService.all()[id] = nil
	end
	me.humanoid.Health = 100
	me.stunnedUntil = 0
	me.rad = 0
	me.channel = nil
end
local function one(kind, at)
	calm()
	return MutantService.spawn(kind, at, 1)[1]
end
local function advance(seconds)
	for _ = 1, math.round(seconds / 0.1) do
		World.advance(0.1)
		me.humanoid.Health, me.rad = 100, 0
	end
end
local function metres(n)
	return V3.new(0, 0, -n * METRE)
end
local function off(mutant)
	return ((mutant.position - ground) * V3.new(1, 0, 1)).Magnitude
end

-- Still One ----------------------------------------------------------------------------------------------
stand(origin)
local still = one("StillOne", ground + metres(20))
advance(1)
Check.equal(still.state, "Still", "looked at, it is stone")
Check.near(off(still), 20 * METRE, 0.01, "and does not move")
local health = still.health
MutantService.hurt(still.id, 50, me)
Check.near(health - still.health, 20, 0.01, "stone takes 0.4 of a hit")
stand(origin, V3.new(0, 0, 1))
advance(0.5)
Check.equal(still.state, "Run", "unwatched, it runs")
Check.that(off(still) < 20 * METRE - 8, "towards the player")
health = still.health
MutantService.hurt(still.id, 10, me)
Check.near(health - still.health, 10, 0.01, "moving, it takes all of a hit")
stand(origin)
local there = still.position
advance(1)
Check.equal((still.position - there).Magnitude, 0, "faced again, it stops")
-- A blow that has started is cancelled by a look.
stand(origin, V3.new(0, 0, 1))
still.position = ground + metres(1)
still.nextAttack = 0
World.advance(0.1)
Check.equal(still.state, "Attack", "up close it strikes")
stand(origin)
World.advance(0.5)
Check.equal(me.humanoid.Health, 100, "a look cancels the blow")
Check.equal(still.state, "Still", "and holds it")
-- 50 degrees to the side is not looking at it.
still.position = ground + metres(10)
stand(origin, V3.new(math.sin(math.rad(50)), 0, -math.cos(math.rad(50))))
advance(0.3)
Check.equal(still.state, "Run", "outside the cone it moves")
World.raycast = function(from, reach)
	return if math.abs(reach.Y) < 1 then { Position = from + reach / 2 } else nil
end
stand(origin)
still.position = ground + metres(10)
advance(0.3)
Check.that(still.state ~= "Still", "behind a wall nobody is looking at it")
World.raycast = nil

-- Moth ---------------------------------------------------------------------------------------------------
stand(origin, V3.new(0, 0, 1))
local rifle = Runs.held(me)
local moth = one("Moth", ground + metres(15))
rifle.mods = nil
NoiseService.emit(origin, 40)
advance(2)
Check.equal(moth.mode, "patrol", "a Moth does not hear")
rifle.mods = { Tactical = "Flashlight" }
moth.position = ground + metres(30)
advance(0.3)
Check.equal(moth.mode, "chase", "it sees a torch")
me.lightOff = true
local lastSeen = ground
stand(origin + V3.new(60, 0, 0))
NoiseService.emit(me.root.Position, 40)
for _ = 1, 60 do
	advance(0.1)
	if moth.mode == "circle" then
		break
	end
end
Check.equal(moth.mode, "circle", "torch off: on to the last light, and circles")
Check.that((moth.position - lastSeen).Magnitude < 8, "where the light was")
advance(3.5)
Check.equal(moth.mode, "patrol", "then it forgets")
-- Touch does not matter to it.
stand(origin)
moth.position, moth.nextAttack = ground + metres(1), 0
advance(2)
Check.equal(me.lastHit, nil, "it does not bite in the dark")
me.lightOff = false
moth.position = ground + metres(1)
World.advance(1.2)
Check.that(me.humanoid.Health < 100, "it bites whoever has the light")
-- Muzzle flashes
rifle.mods = nil
moth = one("Moth", ground + metres(25))
World.advance(1.5)
request(player, "Attack", origin + V3.new(60, 0, 0))
advance(0.3)
Check.equal(moth.mode, "flash", "a shot lights it up")
advance(4.2)
Check.that(moth.mode ~= "flash", "remembered for 4 s")
moth = one("Moth", ground + metres(25))
rifle.mods = { Muzzle = "Suppressor" }
World.advance(1.5)
Runs.load(me, rifle)
request(player, "Attack", origin + V3.new(60, 0, 0))
advance(0.3)
Check.equal(moth.mode, "patrol", "a silenced shot shows nothing")
rifle.mods = nil

-- Snatcher -----------------------------------------------------------------------------------------------
local function give()
	me.items, me.magazines, me.pouch = {}, {}, {}
	Inventory.add(me.items, me.nextUid, "BoltRifle", 1)
	me.weapon = me.items[1].uid
	Inventory.add(me.items, me.nextUid, "VestHeavy", 1)
	Inventory.add(me.items, me.nextUid, "Knife", 1, nil, true) -- bound
	Inventory.add(me.items, me.nextUid, "Axe", 1) -- goes into the pouch
	table.insert(me.pouch, me.items[#me.items].uid)
	Inventory.add(me.items, me.nextUid, "ServicePistol", 1) -- insured
	me.insured = me.items[#me.items].uid
	Inventory.add(me.items, me.nextUid, "Revolver", 1, 55)
end
-- Every item there is, wherever it is.
local function count(extra)
	local total = {}
	local function add(list)
		for _, stack in list do
			total[stack.id] = (total[stack.id] or 0) + stack.n
		end
	end
	add(me.items)
	add(extra or {})
	return total
end
local function bags()
	local list = {}
	for _, object in World.workspace:GetDescendants() do
		if object.Name == "Bag" then
			table.insert(list, object)
		end
	end
	return list
end
local spawned = {}
local spawnBag = LootService.spawn
LootService.spawn = function(kind, position, items)
	local container = spawnBag(kind, position, items)
	table.insert(spawned, { kind = kind, position = position, items = Inventory.copy(items), container = container })
	return container
end
local function robbed(snatch)
	for _ = 1, 40 do
		advance(0.1)
		if snatch.state == "Flee" then
			return true
		end
	end
	return false
end

stand(origin)
give()
local before = count()
local snatch = one("Snatcher", ground + metres(3))
player.received.Notice = nil
Check.that(robbed(snatch), "it takes and runs")
Check.equal(#me.items, 5, "one stack is gone")
Check.equal(count().Revolver, nil, "the only thing it may take")
Check.equal(player.received.Notice, "Snatched:Revolver", "the victim is told")
advance(3)
Check.that((snatch.position - ground).Magnitude > 30, "it flees")
Check.equal(#me.items, 5, "and takes nothing more")
MutantService.hurt(snatch.id, 1000, me)
Check.equal(#spawned, 1, "killed, it drops one bag")
local bag = spawned[1]
Check.that((bag.position - snatch.position).Magnitude < 2, "at its feet")
Check.equal(#bag.items, 1, "with one stack")
Check.equal(bag.items[1].id, "Revolver", "the stolen one")
Check.equal(bag.items[1].dur, 55, "as worn as it was")
for id, n in before do
	Check.equal(count(bag.items)[id], n, `{id}: nothing lost or doubled`)
end
MutantService.hurt(snatch.id, 1000, me)
Check.equal(#spawned, 1, "and only once")

-- Protected things are never taken, however often it tries.
for _ = 1, 30 do
	give()
	table.remove(me.items) -- nothing but protected things
	before = count()
	stand(origin)
	snatch = one("Snatcher", ground + metres(1))
	snatch.nextAttack = 0
	World.advance(0.2)
	World.advance(0.4)
	Check.equal(#me.items, 5, "bound, pouch, insured, worn and held stay")
	Check.near(100 - me.humanoid.Health, 8 * (1 - 0.3), 0.01, "it only scratches")
end
Check.equal(#spawned, 1, "nothing appeared from nowhere")
for _ = 1, 100 do
	give()
	snatch = one("Snatcher", ground + metres(1))
	snatch.nextAttack = 0
	World.advance(0.6)
	Check.equal(count().Revolver, nil, "always the one unprotected stack")
	Check.equal(#me.items, 5, "exactly one stack")
end
-- A stolen gun leaves its rounds behind, and keeps its parts.
give()
local revolver = me.items[#me.items]
revolver.mods = { Optic = "RedDot" }
me.magazines[revolver.uid] = { own = 6, bound = 0, ammo = "AmmoRevolver" }
snatch = one("Snatcher", ground + metres(1))
snatch.nextAttack = 0
World.advance(0.6)
Check.equal(count().AmmoRevolver, 6, "the rounds stay with the player")
MutantService.hurt(snatch.id, 1000, me)
Check.equal(spawned[#spawned].items[1].mods.Optic, "RedDot", "the parts stay on the gun")

-- Escape
give()
stand(origin)
snatch = one("Snatcher", ground + metres(1))
snatch.nextAttack = 0
World.advance(0.6)
local drops = #spawned
stand(origin + V3.new(0, 0, 500))
advance(28)
Check.that(MutantService.all()[snatch.id], "still there before 30 s")
advance(3)
Check.equal(MutantService.all()[snatch.id], nil, "after 30 s alone it is gone")
Check.equal(#spawned, drops, "with the item")
-- With a player close it cannot vanish.
give()
stand(origin)
snatch = one("Snatcher", ground + metres(1))
snatch.nextAttack = 0
World.advance(0.6)
for _ = 1, 350 do
	stand(snatch.position + V3.new(0, 3, 10))
	advance(0.1)
end
Check.that(MutantService.all()[snatch.id], "it stays while somebody is near")
-- In a dead end it still does not stand about.
World.raycast = function(from, reach)
	return if math.abs(reach.Y) < 1 then { Position = from + reach / 2 } else nil
end
World.path = function(from, to)
	return { from, to }
end
local longest, rest = 0, 0
for _ = 1, 100 do
	local at = snatch.position
	stand(snatch.position + V3.new(0, 3, 20))
	advance(0.1)
	rest = if (snatch.position - at).Magnitude < 0.1 then rest + 0.1 else 0
	longest = math.max(longest, rest)
end
Check.that(longest <= 1.2, `it never stands still for long, got {longest}`)
World.raycast, World.path = nil, nil
LootService.spawn = spawnBag

-- Crier --------------------------------------------------------------------------------------------------
stand(origin)
rifle = me.items[1]
local function choir()
	local crier = one("Crier", ground + metres(20))
	local other = MutantService.spawn("BlindOne", ground + metres(20) + V3.new(100, 0, 0), 1)[1]
	other.modeUntil = World.now() + 1000
	return crier, other
end
local crier, other = choir()
advance(0.3)
Check.equal(crier.state, "Shriek", "it wails on sight")
advance(0.5)
MutantService.hurt(crier.id, 100, me)
advance(2)
Check.equal(other.prey, nil, "killed mid-wail, it calls nobody")
crier, other = choir()
advance(2)
Check.equal(other.prey, me, "otherwise its neighbours come")
local start = (crier.position - ground).Magnitude
advance(0.5)
Check.equal(crier.state, "Flee", "then it runs")
Check.that((crier.position - ground).Magnitude > start, "away")
advance(1.5)
Check.that((crier.position - ground).Magnitude > start, "and stays away")
Check.equal(me.lastHit and me.lastHit.cause == "Crier", false, "it never attacks")
crier = one("Crier", ground + metres(5))
advance(1.8)
World.raycast = function(from, reach)
	return if math.abs(reach.Y) < 1 then { Position = from + reach / 2 } else nil
end
stand(crier.position + V3.new(0, 3, 10))
advance(0.5)
Check.equal(crier.state, "Cower", "cornered, it cowers")
World.raycast = nil
stand(crier.position + V3.new(0, 3, 500))
advance(0.5)
Check.that(crier.state ~= "Cower", "until the player leaves")

-- Brute --------------------------------------------------------------------------------------------------
stand(origin)
local brute = one("Brute", ground + metres(5))
request(player, "SetCrouch", true)
NoiseService.emit(origin + metres(30), 60)
advance(3)
Check.equal(brute.state, "Sleep", "it sleeps through a sneaking player at 5 m")
request(player, "SetCrouch", false)
brute = one("Brute", ground + metres(7))
World.advance(0.2)
Check.equal(brute.state, "Shriek", "standing at 7 m wakes it")
advance(1.2)
Check.near((brute.position - ground).Magnitude, 7 * METRE, 0.01, "it roars first")
advance(3)
Check.equal(me.lastHit.cause, "Brute", "then it charges and swings")
-- Away from its ground: home and to sleep.
local home = brute.home
stand(home + V3.new(0, 3, 40 * METRE))
advance(12)
Check.near((brute.position - home).Magnitude, 0, 1, "it goes home")
Check.equal(brute.state, "Sleep", "and sleeps")
-- It never goes farther than 36 m.
stand(home + V3.new(0, 3, 6 * METRE))
advance(2)
local farthest = 0
for i = 1, 100 do
	stand(home + V3.new(0, 3, math.min(31 * METRE, i * 3)))
	advance(0.1)
	farthest = math.max(farthest, (brute.position - home).Magnitude)
end
Check.that(farthest <= 36 * METRE, "it stays near home")
-- Armour
brute = one("Brute", ground + metres(20))
brute.yaw = math.pi -- towards +Z, where the player stands
stand(origin)
MutantService.hurt(brute.id, 100, me)
Check.near(320 - brute.health, 30, 0.01, "0.3 from the front")
brute.yaw = 0
health = brute.health
MutantService.hurt(brute.id, 100, me)
Check.near(health - brute.health, 160, 0.01, "1.6 from behind")
advance(0.2)
Check.equal(brute.state, "Shriek", "a shot wakes it")
-- A noise at its home does too.
brute = one("Brute", ground + metres(30))
NoiseService.emit(brute.home + V3.new(8 * METRE, 0, 0), 20)
World.advance(0.2)
Check.equal(brute.state, "Shriek", "so does a noise close to home")

-- Wire format --------------------------------------------------------------------------------------------
for _, kind in Mutants.Order do
	for _, state in Mutants.States do
		local view = Codec.unpack(Codec.pack({ { id = 1, type = kind, state = state, health = 1, position = ground, yaw = 0 } }))[1]
		Check.that(view.type == kind and view.state == state, `{kind} {state} survives the wire`)
	end
end

-- Director: at most two Brutes, well apart
calm()
World.raycast = function(from, reach)
	return if reach.Magnitude > 40 and math.abs(reach.Unit.Y) < 0.5 then { Position = from + reach.Unit * 40 } else nil
end
MutantService.step = function(dt)
	think(dt, 900)
end
stand(V3.new(0, 3, 65))
for _ = 1, 80 do
	World.advance(2)
	me.humanoid.Health, me.rad = 100, 0
	local brutes = {}
	for _, mutant in MutantService.all() do
		if mutant.type == "Brute" and mutant.health > 0 then
			table.insert(brutes, mutant)
		end
	end
	Check.that(#brutes <= 2, "never more than two Brutes")
	if #brutes == 2 then
		Check.that((brutes[1].home - brutes[2].home).Magnitude >= 60, "and apart")
	end
end

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("minds")
