--!strict
-- The kinds that each have one rule a player can learn: Still One, Moth, Snatcher, Crier and Brute.
-- MutantService does the walking and the hitting; here is only what they decide.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Mutants = require(Shared.Config.Mutants)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local LootService = require(script.Parent.LootService)
local Runs = require(script.Parent.Runs)

local METRE = Game.StudsPerMeter
local STUCK_SECONDS = 0.8 -- a fleeing mutant that has not moved for this long takes another way
local TURNS = { 0, 35, -35, 70, -70, 110, -110, 150, -150, 180 } -- degrees off the way straight out

-- What MutantService lends to these kinds.
export type Tools = {
	travel: (mutant: any, to: Vector3, speed: number, dt: number) -> boolean,
	patrol: (mutant: any, range: number, dt: number) -> (),
	setMode: (mutant: any, mode: string, seconds: number?) -> (),
	lost: (mutant: any) -> boolean,
	tryAttack: (mutant: any, target: Runs.Run) -> boolean,
	clear: (from: Vector3, to: Vector3) -> boolean,
	safe: (from: Vector3, to: Vector3) -> boolean,
	floor: (position: Vector3) -> Vector3?,
	feet: (run: Runs.Run) -> Vector3,
	hunted: (mutant: any) -> Runs.Run?,
	nearestRun: (position: Vector3, range: number) -> (Runs.Run?, number),
	nearestSeen: (position: Vector3, rules: { sight: number, sneakSight: number }) -> Runs.Run?,
	summon: (mutant: any, run: Runs.Run, seconds: number) -> boolean,
	all: () -> { [number]: any },
	remove: (mutant: any) -> (),
}
-- What one of them remembers. It lives apart from the mutant, and goes away with it.
type Mind = {
	phase: string?,
	since: number,
	readyAt: number,
	target: Runs.Run?, -- who it wails at, or who woke it
	light: Vector3?, -- where a Moth last saw light
	flashUntil: number,
	flashAt: number,
	flashBy: Runs.Run?,
	loot: Types.Stack?, -- what a Snatcher carries: the only copy there is
	takenAt: number,
	shyUntil: number,
	to: Vector3?, -- where it is fleeing to
	at: Vector3, -- where it was when it last moved
	movedAt: number,
}

local MutantMinds = {}

local tools: Tools
local minds: { [any]: Mind } = setmetatable({}, { __mode = "k" }) :: any

local function mindOf(mutant: any): Mind
	local mind = minds[mutant]
	if not mind then
		local made: Mind = {
			since = 0,
			readyAt = 0,
			flashUntil = 0,
			flashAt = -math.huge,
			takenAt = 0,
			shyUntil = 0,
			at = mutant.position,
			movedAt = os.clock(),
		}
		minds[mutant] = made
		return made
	end
	return mind
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function alive(run: Runs.Run?): boolean
	return run ~= nil and run.open and run.spawned and run.humanoid.Health > 0 and not run.ghost
end

local function forward(yaw: number): Vector3
	return Vector3.new(-math.sin(yaw), 0, -math.cos(yaw))
end

local function face(mutant: any, to: Vector3)
	local offset = flat(to - mutant.position)
	if offset.Magnitude > 0.1 then
		mutant.yaw = math.atan2(-offset.X, -offset.Z)
	end
end

-- The torch on the gun in hand is on.
function MutantMinds.lit(run: Runs.Run): boolean
	local held = Runs.held(run)
	return held ~= nil and held.mods ~= nil and held.mods.Tactical == "Flashlight" and not run.lightOff
end

-- Still One ----------------------------------------------------------------------------------------------

-- Somebody is looking at it: the body turns with the eyes, so where a player faces is where they look.
local function watched(mutant: any): boolean
	local rules = Mutants.StillOne
	local narrowest = math.cos(math.rad(rules.cone))
	for _, run in Runs.all() do
		if alive(run) then
			local offset = mutant.position - run.root.Position
			if offset.Magnitude <= rules.watch * METRE then
				local to, look = flat(offset), flat(run.root.CFrame.LookVector)
				local ahead = to.Magnitude < 0.5 or look.Unit:Dot(to.Unit) >= narrowest
				if ahead and tools.clear(tools.feet(run), mutant.position) then
					return true
				end
			end
		end
	end
	return false
end

-- Once it has seen somebody it knows where they are, until they are far away.
local function mark(mutant: any): Runs.Run?
	local rules = Mutants.StillOne
	local target: Runs.Run? = mutant.target
	if target and (not alive(target) or (tools.feet(target) - mutant.position).Magnitude > rules.giveUp * METRE) then
		target = nil
	end
	target = tools.hunted(mutant) or target or tools.nearestSeen(mutant.position, rules)
	mutant.target = target
	return target
end

local function stillOne(mutant: any, dt: number)
	local target = mark(mutant)
	if not target then
		tools.patrol(mutant, Mutants.StillOne.patrol * METRE, dt)
	elseif not tools.tryAttack(mutant, target) then
		local to = tools.feet(target)
		if flat(to - mutant.position).Magnitude > mutant.config.reach * 0.7 then
			tools.travel(mutant, to, mutant.config.run, dt)
		else
			face(mutant, to)
			mutant.state = "Run"
		end
	end
end

-- Moth ---------------------------------------------------------------------------------------------------

-- The nearest torch it can see. A rush or a call tells it where one burns, walls or not.
local function torch(mutant: any): Runs.Run?
	local prey = tools.hunted(mutant)
	if prey and MutantMinds.lit(prey) then
		return prey
	end
	local best: Runs.Run?
	local nearest = Mutants.Moth.torch * METRE
	for _, run in Runs.all() do
		if alive(run) and MutantMinds.lit(run) then
			local distance = (tools.feet(run) - mutant.position).Magnitude
			if distance <= nearest and tools.clear(mutant.position, tools.feet(run)) then
				best, nearest = run, distance
			end
		end
	end
	return best
end

local function moth(mutant: any, dt: number)
	local rules = Mutants.Moth
	local mind = mindOf(mutant)
	local now = os.clock()
	local seen = torch(mutant)
	local bite = seen
	if seen then
		mind.light = tools.feet(seen)
		if mutant.mode ~= "chase" then
			tools.setMode(mutant, "chase")
		end
	else
		if now < mind.flashUntil then
			if mutant.mode ~= "flash" then
				tools.setMode(mutant, "flash")
			end
			if now - mind.flashAt < rules.fresh and alive(mind.flashBy) then
				bite = mind.flashBy
			end
		elseif mutant.mode == "flash" then
			tools.setMode(mutant, "patrol")
		end
	end
	if bite and tools.tryAttack(mutant, bite) then
		return
	end
	local light = mind.light
	if mutant.mode == "chase" and light then
		local there = flat(light - mutant.position).Magnitude < 3
		if not there then
			there = tools.travel(mutant, light, mutant.config.run, dt)
		else
			mutant.state = "Idle"
		end
		if not seen and (there or tools.lost(mutant)) then
			tools.setMode(mutant, "circle", rules.circle)
		end
	elseif (mutant.mode == "flash" or (mutant.mode == "circle" and now < mutant.modeUntil)) and light then
		local angle = now * 3 + mutant.id
		tools.travel(mutant, light + Vector3.new(math.cos(angle), 0, math.sin(angle)) * 4, mutant.config.run, dt)
	else
		if mutant.mode ~= "patrol" then
			mind.light = nil
			tools.setMode(mutant, "patrol")
		end
		tools.patrol(mutant, rules.patrol * METRE, dt)
	end
end

-- A shot lights up the place it was fired from.
function MutantMinds.flash(mutants: { [number]: any }, run: Runs.Run)
	local rules = Mutants.Moth
	local place = tools.feet(run)
	local now = os.clock()
	for _, mutant in mutants do
		if
			mutant.type == "Moth"
			and mutant.health > 0
			and (mutant.position - place).Magnitude <= rules.flash * METRE
			and tools.clear(mutant.position, place)
		then
			local mind = mindOf(mutant)
			mind.light, mind.flashBy = place, run
			mind.flashAt, mind.flashUntil = now, now + rules.remember
		end
	end
end

-- Running away -------------------------------------------------------------------------------------------

local function turned(way: Vector3, degrees: number): Vector3
	local angle = math.atan2(way.X, way.Z) + math.rad(degrees)
	return Vector3.new(math.sin(angle), 0, math.cos(angle))
end

-- A point in that direction it can walk to in a straight line.
local function open(from: Vector3, way: Vector3, distance: number): Vector3?
	local floor = tools.floor(from + way * distance)
	if floor and math.abs(floor.Y - from.Y) <= 4 and tools.clear(from, floor) and tools.safe(from, floor) then
		return floor
	end
	return nil
end

-- From point to point, away from `threat`. Without a straight way it asks for a path; standing still it tries another.
local function flee(mutant: any, mind: Mind, threat: Runs.Run?, speed: number, near: number, far: number, dt: number)
	local now = os.clock()
	if (mutant.position - mind.at).Magnitude > 1 then
		mind.at, mind.movedAt = mutant.position, now
	end
	local stuck = now - mind.movedAt > STUCK_SECONDS
	local from = if threat then tools.feet(threat) else nil
	local to = mind.to
	if
		not to
		or stuck
		or flat(to - mutant.position).Magnitude < 2
		or (from and flat(to - from).Magnitude < near)
	then
		local out = if from then flat(mutant.position - from) else forward(mutant.yaw)
		out = if out.Magnitude > 0.1 then out.Unit else forward(mutant.yaw)
		-- The first way that leads farther from the threat; without one, the way that keeps the most distance.
		local gone = if from then flat(mutant.position - from).Magnitude else 0
		local found: Vector3?, best: number = nil, math.min(near, gone)
		local shift = if stuck then math.random(#TURNS) else 0
		for _, distance in { near + math.random() * (far - near), near * 0.4 } do
			for index = 1, #TURNS do
				local spot = open(mutant.position, turned(out, TURNS[(index - 1 + shift) % #TURNS + 1]), distance)
				local reach = if spot and from then flat(spot - from).Magnitude else math.huge
				if spot and reach > best then
					found, best = spot, reach
				end
				if found and best >= gone then
					break -- it ends farther away than it stands
				end
			end
			if found then
				break
			end
		end
		to = found or mutant.position + turned(out, math.random(-180, 180)) * far
		mind.to, mind.movedAt = to, now
		mutant.path, mutant.lostSince = nil, nil
		mutant.detourUntil, mutant.nextPath = 0, 0 -- a new goal may well be in a straight line, or need a path at once
	end
	tools.travel(mutant, to :: Vector3, speed, dt)
	mutant.state = "Flee"
end

-- Snatcher -----------------------------------------------------------------------------------------------

-- One stack out of the bag, the valuable ones more likely. Never what is safe or in use.
local function pick(run: Runs.Run): Types.Stack?
	local worn: { [Types.Stack]: boolean } = {}
	for _, category in { "backpack", "mask", "armor" } do
		local stack = Inventory.ofCategory(run.items, category)
		if stack then
			worn[stack] = true
		end
	end
	local choices: { Types.Stack } = {}
	local total = 0
	for _, stack in run.items do
		-- The insured gun stays: taken, the policy would pay for nothing.
		if not stack.bound and not worn[stack] and stack.uid ~= run.weapon and stack.uid ~= run.insured and not table.find(run.pouch, stack.uid) then
			table.insert(choices, stack)
			total += math.max(1, Inventory.worth(stack) * stack.n)
		end
	end
	local at = math.random() * total
	for _, stack in choices do
		at -= math.max(1, Inventory.worth(stack) * stack.n)
		if at <= 0 then
			return stack
		end
	end
	return choices[#choices]
end

-- Moves the stack from the bag to the Snatcher. It is in one of the two, never both.
local function steal(mutant: any, victim: Runs.Run)
	local rules = Mutants.Snatcher
	local mind = mindOf(mutant)
	-- Whoever just died has left everything on the ground already.
	if mind.loot or not alive(victim) then
		return
	end
	local stack = pick(victim)
	if not stack then
		mind.shyUntil = os.clock() + rules.shy
		Runs.hurt(victim, rules.scratch - mutant.config.damage, mutant.type, mutant.position)
		return
	end
	Runs.unload(victim, stack.uid) -- the rounds in a gun stay with the player
	mind.loot = Inventory.take(victim.items, stack.uid, stack.n)
	mind.takenAt = os.clock()
	mind.to = nil
	Runs.sync(victim)
	NetService.send(victim.player, "Notice", `Snatched:{stack.id}`)
end

local function snatcher(mutant: any, dt: number)
	local rules = Mutants.Snatcher
	local mind = mindOf(mutant)
	local now = os.clock()
	if mind.loot or now < mind.shyUntil then
		if mind.loot and now - mind.takenAt >= rules.escape and not tools.nearestRun(mutant.position, rules.clearance * METRE) then
			mind.loot = nil -- got away with it
			tools.remove(mutant)
			return
		end
		local threat = tools.nearestRun(mutant.position, math.huge)
		flee(mutant, mind, threat, rules.flee, rules.near, rules.far, dt)
		return
	end
	local seen = tools.hunted(mutant) or tools.nearestSeen(mutant.position, rules)
	if seen then
		if mutant.mode ~= "chase" then
			tools.setMode(mutant, "chase")
		end
		mutant.goal = tools.feet(seen)
		if tools.tryAttack(mutant, seen) then
			return
		end
	end
	if mutant.mode == "chase" and mutant.goal then
		if tools.travel(mutant, mutant.goal, mutant.config.run, dt) or tools.lost(mutant) then
			mutant.home = mutant.position
			tools.setMode(mutant, "patrol", 2)
		end
	else
		tools.patrol(mutant, rules.patrol * METRE, dt)
	end
end

-- Still carrying, and its time to get away is not over.
function MutantMinds.carrying(mutant: any): boolean
	local mind = minds[mutant]
	return mind ~= nil and mind.loot ~= nil and os.clock() - mind.takenAt < Mutants.Snatcher.escape
end

-- Crier --------------------------------------------------------------------------------------------------

-- No way out that does not lead towards the player.
local function cornered(mutant: any, threat: Runs.Run): boolean
	local out = flat(mutant.position - tools.feet(threat))
	for _, turn in TURNS do
		if math.abs(turn) <= 110 and out.Magnitude > 0.1 and open(mutant.position, turned(out.Unit, turn), 8) then
			return false
		end
	end
	return true
end

local function crier(mutant: any, dt: number)
	local rules = Mutants.Crier
	local mind = mindOf(mutant)
	local now = os.clock()
	local threat, distance = tools.nearestRun(mutant.position, math.huge)
	if mind.phase == "wail" then
		local prey = mind.target
		if not prey or not alive(prey) then
			mind.phase = nil
			return
		end
		face(mutant, tools.feet(prey))
		mutant.state = "Shriek"
		if now - mind.since >= mutant.config.windup then
			mind.phase, mind.to = nil, nil
			mind.readyAt = now + rules.again
			for _, other in tools.all() do
				if other ~= mutant and other.health > 0 and (other.position - mutant.position).Magnitude <= rules.range * METRE then
					tools.summon(other, prey, rules.hunt)
				end
			end
		end
		return
	end
	local close = threat ~= nil and distance <= rules.cornered * METRE
	if mind.phase == "cower" then
		if close then
			mutant.state = "Cower"
			return
		end
		mind.phase = nil
	end
	local seen = tools.hunted(mutant) or tools.nearestSeen(mutant.position, rules)
	if seen and now >= mind.readyAt then
		mind.phase, mind.since, mind.target = "wail", now, seen
		face(mutant, tools.feet(seen))
		mutant.state = "Shriek"
		return
	end
	-- It keeps away from whoever it sees, and after a wail from whoever is near.
	if threat and distance < rules.keep * METRE and (seen or now < mind.readyAt) then
		if close and cornered(mutant, threat) then
			mind.phase = "cower"
			mutant.state = "Cower"
			return
		end
		local keep = rules.keep * METRE
		flee(mutant, mind, threat, mutant.config.run, keep * 0.3, keep * 0.5, dt)
	else
		mind.to = nil
		tools.patrol(mutant, rules.patrol * METRE, dt)
	end
end

-- Brute --------------------------------------------------------------------------------------------------

-- Who has come too close, or woke it from afar.
local function intruder(mutant: any, mind: Mind): Runs.Run?
	local rules = Mutants.Brute
	local shot = mind.target
	if shot then
		mind.target = nil
		return shot
	end
	for _, run in Runs.all() do
		if alive(run) then
			local offset = tools.feet(run) - mutant.position
			local near = if run.crouch then rules.sneakWake else rules.wake
			if offset.Magnitude <= near * METRE and math.abs(offset.Y) < 8 then
				return run
			end
		end
	end
	return nil
end

local function brute(mutant: any, dt: number)
	local rules = Mutants.Brute
	local mind = mindOf(mutant)
	local now = os.clock()
	local heard = mutant.heard
	mutant.heard = nil
	local noisy = heard ~= nil and (heard.position - mutant.home).Magnitude <= rules.noise * METRE
	if mutant.mode == "wake" then
		mind.target = nil
		local threat = tools.nearestRun(mutant.position, rules.territory * METRE)
		if threat then
			face(mutant, tools.feet(threat))
		end
		mutant.state = "Shriek"
		if now >= mutant.modeUntil then
			tools.setMode(mutant, "charge")
		end
		return
	end
	if mutant.mode ~= "charge" then
		local who = intruder(mutant, mind)
		if mutant.mode == "sleep" then
			if who or noisy then
				tools.setMode(mutant, "wake", rules.rouse)
				mutant.state = "Shriek"
			else
				mutant.state = "Sleep"
			end
			return
		end
		if not who and not noisy then
			if mutant.mode == "home" then
				if tools.travel(mutant, mutant.home, mutant.config.walk, dt) or tools.lost(mutant) then
					tools.setMode(mutant, "rest", rules.rest)
					mutant.state = "Idle"
				end
			elseif now >= mutant.modeUntil then
				tools.setMode(mutant, "sleep")
				mutant.state = "Sleep"
			else
				mutant.state = "Idle"
			end
			return
		end
		tools.setMode(mutant, "charge") -- already awake, so no second warning
	end
	mind.target = nil
	-- The nearest player on its ground. It is the ground around home that counts, not around the Brute.
	local prey: Runs.Run?
	local nearest = math.huge
	for _, run in Runs.all() do
		if alive(run) and (tools.feet(run) - mutant.home).Magnitude <= rules.territory * METRE then
			local distance = (tools.feet(run) - mutant.position).Magnitude
			if distance < nearest then
				prey, nearest = run, distance
			end
		end
	end
	local leash = rules.leash * METRE
	if not prey or (mutant.position - mutant.home).Magnitude > leash then
		tools.setMode(mutant, "home")
		mutant.state = "Walk"
		return
	end
	if tools.tryAttack(mutant, prey) then
		return
	end
	local goal = tools.feet(prey)
	local away = goal - mutant.home
	if away.Magnitude > leash then
		goal = mutant.home + away.Unit * leash
	end
	if flat(goal - mutant.position).Magnitude > mutant.config.reach * 0.7 then
		tools.travel(mutant, goal, mutant.config.run, dt)
		if tools.lost(mutant) then
			tools.setMode(mutant, "home")
		end
	else
		face(mutant, tools.feet(prey))
		mutant.state = "Idle"
	end
end

-- Hooks --------------------------------------------------------------------------------------------------

MutantMinds.Think = { StillOne = stillOne, Moth = moth, Snatcher = snatcher, Crier = crier, Brute = brute } :: { [string]: (any, number) -> () }

function MutantMinds.setup(given: Tools)
	tools = given
end

-- True while it must not do anything at all: a Still One that is looked at, even in the middle of a blow.
function MutantMinds.holds(mutant: any): boolean
	if mutant.type ~= "StillOne" then
		return false
	end
	mark(mutant) -- it sees even while it cannot move
	if not watched(mutant) then
		return false
	end
	mutant.hitAt = nil
	mutant.path = nil
	mutant.state = "Still"
	return true
end

-- The share of a hit that gets through.
function MutantMinds.armour(mutant: any, by: Runs.Run): number
	if mutant.type == "StillOne" then
		return if watched(mutant) then Mutants.StillOne.stone else 1
	elseif mutant.type == "Brute" then
		local rules = Mutants.Brute
		local offset = flat(by.root.Position - mutant.position)
		if offset.Magnitude > 0.1 then
			local facing = forward(mutant.yaw):Dot(offset.Unit)
			local edge = math.cos(math.rad(rules.angle))
			return if facing >= edge then rules.front elseif facing <= -edge then rules.back else 1
		end
	end
	return 1
end

function MutantMinds.hurt(mutant: any, by: Runs.Run)
	if mutant.type == "Brute" then
		mindOf(mutant).target = by
	elseif mutant.type == "StillOne" then
		mutant.target = by
	elseif mutant.type == "Snatcher" and not mindOf(mutant).loot then
		tools.setMode(mutant, "chase")
		mutant.goal = tools.feet(by)
	end
end

function MutantMinds.bitten(mutant: any, victim: Runs.Run)
	if mutant.type == "Snatcher" then
		steal(mutant, victim)
	elseif mutant.type == "Brute" then
		victim.stunnedUntil = math.max(victim.stunnedUntil, os.clock() + Mutants.Brute.stun)
	end
end

-- A dead Snatcher drops what it took at its feet.
function MutantMinds.died(mutant: any)
	local mind = minds[mutant]
	local loot = mind and mind.loot
	if mind and loot then
		mind.loot = nil
		LootService.spawn("Bag", mutant.position + Vector3.new(0, 0.6, 0), { loot })
	end
end

return MutantMinds
