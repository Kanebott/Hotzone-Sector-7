--!strict
-- Mutants exist on the server only as data: no parts, no humanoids. Clients get positions ten times a second
-- and draw pooled models. That keeps the server and phones fast, and makes every hit check plain arithmetic.
local PathfindingService = game:GetService("PathfindingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Mutants = require(Shared.Config.Mutants)
local Quests = require(Shared.Logic.Quests)
local Blocks = require(Shared.Config.Blocks)
local Danger = require(Shared.Config.Danger)
local Director = require(Shared.Logic.Director)
local MutantCodec = require(Shared.Net.MutantCodec)
local NetService = require(script.Parent.Parent.Services.NetService)
local ProgressionService = require(script.Parent.Parent.Services.ProgressionService)
local DataService = require(script.Parent.Parent.Services.DataService)
local BlockLoader = require(script.Parent.BlockLoader)
local DoorService = require(script.Parent.DoorService)
local NoiseService = require(script.Parent.NoiseService)
local MutantAbilities = require(script.Parent.MutantAbilities)
local MutantMinds = require(script.Parent.MutantMinds)
local StealthService = require(script.Parent.StealthService)
local RadiationService = require(script.Parent.RadiationService)
local Runs = require(script.Parent.Runs)

local METRE = Game.StudsPerMeter
local STEP_HEIGHT = 3.5 -- ground search starts this far above the feet, so stairs work and ceilings do not matter
local MAX_DROP = 4 -- a mutant that walks without a path stops before a deeper edge
local DETOUR = 8 -- seconds it then relies on pathfinding
local SPACING = 4
local REPATH = 1.5
local STUCK = 4 -- seconds without a way before a mutant gives up

export type Mutant = {
	id: number,
	admin: boolean?, -- spawned with the developer tools
	type: string,
	config: Mutants.Mutant,
	group: { Mutant },
	home: Vector3,
	position: Vector3, -- at the feet
	yaw: number,
	state: string,
	health: number,
	mode: string, -- what it is doing, per kind
	modeUntil: number,
	target: Runs.Run?,
	huntUntil: number, -- until then it knows where `prey` is
	prey: Runs.Run?,
	goal: Vector3?,
	heard: { position: Vector3, strength: number, at: number }?,
	nextAttack: number,
	hitAt: number?, -- when the attack that has started will land
	path: { Vector3 }?,
	pathing: boolean,
	nextPath: number,
	detourUntil: number,
	lostSince: number?,
}

local MutantService = {}
MutantService.scripted = false -- the training run: only TutorialService brings mutants

local mutants: { [number]: Mutant } = {}
type Spot = { position: Vector3, only: string? }
local spots: { Spot } = {}
local nests: { Spot } = {} -- inside houses, next to containers
local crowd = 1 -- times as many mutants, from the danger of the map
local lastId = 0
local nextDecision = 0
local calmUntil = 0
local generation = 0 -- paths that were requested in an old block are ignored

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function rayParams(): RaycastParams
	local characters: { Instance } = {}
	for _, run in Runs.all() do
		if run.spawned and run.root.Parent then
			table.insert(characters, run.root.Parent)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = characters
	return params
end
local params = rayParams()

local function findGround(position: Vector3): Vector3?
	local result = workspace:Raycast(position + Vector3.new(0, STEP_HEIGHT, 0), Vector3.new(0, -STEP_HEIGHT - 12, 0), params)
	return if result then result.Position else nil
end

local function ground(position: Vector3): Vector3
	return findGround(position) or position
end

-- False at an edge, a hole or outside the map.
local function safe(from: Vector3, to: Vector3): boolean
	local floor = findGround(to)
	return floor ~= nil and from.Y - floor.Y <= MAX_DROP
end

local function clear(from: Vector3, to: Vector3): boolean
	local eye = Vector3.new(0, 2.5, 0)
	return workspace:Raycast(from + eye, to - from, params) == nil
end

local function feet(run: Runs.Run): Vector3
	return run.root.Position - Vector3.new(0, if run.crouch then 3 - Game.CrouchDrop else 3, 0)
end

local function alive(run: Runs.Run?): boolean
	return run ~= nil and run.open and run.spawned and run.humanoid.Health > 0 and not run.ghost
end

local function nearestRun(position: Vector3, range: number): (Runs.Run?, number)
	local best: Runs.Run?
	local bestDistance = range
	for _, run in Runs.all() do
		if alive(run) then
			local distance = (feet(run) - position).Magnitude
			if distance <= bestDistance then
				best, bestDistance = run, distance
			end
		end
	end
	return best, bestDistance
end

-- The nearest player it can see. Crouched players are only seen from close by.
local function nearestSeen(position: Vector3, rules: { sight: number, sneakSight: number }): Runs.Run?
	local best: Runs.Run?
	local bestDistance = math.huge
	for _, run in Runs.all() do
		if alive(run) then
			local distance = (feet(run) - position).Magnitude
			local sight = (if run.crouch then rules.sneakSight else rules.sight) * METRE
			if distance <= sight and distance < bestDistance and clear(position, feet(run)) then
				best, bestDistance = run, distance
			end
		end
	end
	return best
end

-- Movement -----------------------------------------------------------------------------------------------

local function step(mutant: Mutant, to: Vector3, speed: number, dt: number): boolean
	local offset = flat(to - mutant.position)
	local distance = offset.Magnitude
	if distance < 0.5 then
		return true
	end
	local direction = offset.Unit
	mutant.yaw = math.atan2(-direction.X, -direction.Z)
	mutant.position = ground(mutant.position + direction * math.min(distance, speed * dt))
	return distance <= speed * dt
end

-- Walks to a point, around walls if needed. Returns true on arrival.
local function travel(mutant: Mutant, to: Vector3, speed: number, dt: number): boolean
	mutant.state = if speed > mutant.config.walk then "Run" else "Walk"
	local now = os.clock()
	if now >= mutant.detourUntil and math.abs(to.Y - mutant.position.Y) < 4 and clear(mutant.position, to) then
		local offset = flat(to - mutant.position)
		local distance = offset.Magnitude
		if distance < 0.5 or safe(mutant.position, mutant.position + offset.Unit * math.min(distance, speed * dt)) then
			mutant.path = nil
			mutant.lostSince = nil
			return step(mutant, to, speed, dt)
		end
		mutant.detourUntil = now + DETOUR
	end
	if now >= mutant.nextPath and not mutant.pathing then
		mutant.pathing = true
		mutant.nextPath = now + REPATH
		local current = generation
		task.spawn(function()
			local path = PathfindingService:CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = false })
			local ok = pcall(function()
				path:ComputeAsync(mutant.position, to)
			end)
			mutant.pathing = false
			if ok and current == generation and path.Status == Enum.PathStatus.Success then
				local points = {}
				for _, waypoint in path:GetWaypoints() do
					table.insert(points, waypoint.Position)
				end
				table.remove(points, 1) -- the start
				mutant.path = points
				mutant.lostSince = nil
			end
		end)
	end
	local path = mutant.path
	if not path or #path == 0 then
		mutant.state = "Idle"
		mutant.lostSince = mutant.lostSince or now
		return false
	end
	-- Paths lead through closed doors: a hunting mutant breaks them open, a strolling one turns back.
	local way = flat(path[1] - mutant.position)
	local door = if way.Magnitude > 0.1 then DoorService.closedAt(mutant.position + way.Unit * 1.5 + Vector3.new(0, 2, 0)) else nil
	if door then
		if speed > mutant.config.walk then
			DoorService.burst(door)
		else
			mutant.path = nil
			mutant.lostSince = now - STUCK - 1
		end
		mutant.state = "Idle"
		return false
	end
	if step(mutant, path[1], speed, dt) then
		table.remove(path, 1)
	end
	return false
end

local function lost(mutant: Mutant): boolean
	return mutant.lostSince ~= nil and os.clock() - mutant.lostSince > STUCK
end

local function setMode(mutant: Mutant, mode: string, seconds: number?)
	mutant.mode = mode
	mutant.modeUntil = os.clock() + (seconds or math.huge)
	mutant.goal = nil
	mutant.path = nil
	mutant.lostSince = nil
end

-- Strolls around home with pauses.
local function patrol(mutant: Mutant, range: number, dt: number)
	local now = os.clock()
	if mutant.goal and not lost(mutant) then
		if travel(mutant, mutant.goal, mutant.config.walk, dt) then
			setMode(mutant, "patrol", 2 + math.random() * 4)
			mutant.state = "Idle"
		end
	elseif now >= mutant.modeUntil or lost(mutant) or mutant.modeUntil == math.huge then
		setMode(mutant, "patrol")
		local angle = math.random() * 2 * math.pi
		mutant.goal = ground(mutant.home + Vector3.new(math.cos(angle), 0, math.sin(angle)) * math.random() * range)
	else
		mutant.state = "Idle"
	end
end

-- Attacks ------------------------------------------------------------------------------------------------

-- The victim's screen reacts to how it was hit.
local function struck(mutant: Mutant, victim: Runs.Run, move: string)
	NetService.send(victim.player, "Struck", { id = mutant.id % 65536, type = mutant.type, move = move })
end

local function bite(mutant: Mutant, victim: Runs.Run)
	calmUntil = os.clock() + Mutants.Director.calm
	Runs.hurt(victim, mutant.config.damage, mutant.type, mutant.position)
	struck(mutant, victim, mutant.state)
	MutantMinds.bitten(mutant, victim)
end

-- Starts an attack when the target is close. The hit lands after the windup, so stepping back avoids it.
local function tryAttack(mutant: Mutant, target: Runs.Run): boolean
	local now = os.clock()
	local offset = feet(target) - mutant.position
	if now < mutant.nextAttack or offset.Magnitude > mutant.config.reach then
		return false
	end
	mutant.nextAttack = now + mutant.config.every
	mutant.hitAt = now + mutant.config.windup
	mutant.target = target
	mutant.yaw = math.atan2(-offset.X, -offset.Z)
	mutant.state = "Attack"
	return true
end

-- Returns true while an attack is under way.
local function finishAttack(mutant: Mutant): boolean
	local hitAt = mutant.hitAt
	if not hitAt then
		return false
	end
	if os.clock() >= hitAt then
		mutant.hitAt = nil
		local target = mutant.target
		if target and alive(target) and (feet(target) - mutant.position).Magnitude <= mutant.config.reach * 1.25 then
			bite(mutant, target)
		end
		return false
	end
	return true
end

-- Kinds --------------------------------------------------------------------------------------------------

-- The player this mutant was sent after by a rush.
local function hunted(mutant: Mutant): Runs.Run?
	local prey = mutant.prey
	return if prey and os.clock() < mutant.huntUntil and alive(prey) then prey else nil
end

-- Blind: only knows where the last noise was. Standing still is safe, unless it walks into you.
local function thinkBlindOne(mutant: Mutant, dt: number)
	local rules = Mutants.BlindOne
	local touching, distance = nearestRun(mutant.position, rules.touch)
	if touching and touching.crouch and distance > rules.sneakTouch then
		touching = nil
	end
	local heard = mutant.heard
	local prey = hunted(mutant)
	if prey then
		if mutant.mode ~= "chase" then
			setMode(mutant, "chase")
		end
		mutant.heard = nil
		mutant.goal = feet(prey)
	elseif heard then
		mutant.heard = nil
		if mutant.mode ~= "chase" then
			setMode(mutant, "chase")
		end
		mutant.goal = heard.position
	end
	local close = if mutant.mode == "chase" then nearestRun(mutant.position, mutant.config.reach) else touching
	if close and tryAttack(mutant, close) then
		return
	end
	if mutant.mode == "chase" and mutant.goal then
		if travel(mutant, mutant.goal, mutant.config.run, dt) or lost(mutant) then
			-- It stays around the place where it last heard something.
			mutant.home = mutant.position
			setMode(mutant, "search", rules.search)
		end
	elseif mutant.mode == "search" and os.clock() < mutant.modeUntil then
		mutant.state = "Idle"
	else
		if mutant.mode ~= "patrol" then
			setMode(mutant, "patrol")
		end
		patrol(mutant, rules.patrol * METRE, dt)
	end
end

-- Follows underground, unseen and unhurt. It has to stop to break through, and that can be heard and seen.
local function thinkBurrower(mutant: Mutant, dt: number)
	local rules = Mutants.Burrower
	local now = os.clock()
	if mutant.mode == "emerge" then
		mutant.state = "Emerge"
		if now >= mutant.modeUntil then
			for _, run in Runs.all() do
				if alive(run) and (feet(run) - mutant.position).Magnitude <= mutant.config.reach then
					run.stunnedUntil = now + rules.stun
					bite(mutant, run)
				end
			end
			setMode(mutant, "surface", rules.surfaced)
			mutant.state = "Attack"
		end
	elseif mutant.mode == "surface" then
		if now >= mutant.modeUntil then
			setMode(mutant, "buried")
			mutant.nextAttack = now + mutant.config.every
		elseif now > mutant.modeUntil - rules.surfaced + 0.6 then
			mutant.state = "Idle"
		end
	else
		mutant.state = "Walk"
		mutant.heard = nil
		local prey: Runs.Run?
		local distance = math.huge
		for _, run in Runs.all() do
			if alive(run) then
				local reach = if hunted(mutant) == run
					then Mutants.Rush.far
					else math.clamp(
						StealthService.loudness(run) * rules.hearing,
						if run.crouch then rules.sneakSense else rules.sense,
						rules.far
					)
				local away = (feet(run) - mutant.position).Magnitude
				if away <= reach * METRE and away < distance then
					prey, distance = run, away
				end
			end
		end
		if prey and math.abs(feet(prey).Y - mutant.position.Y) < 6 then
			-- It comes up on the floor its prey stands on: underground it may have run into a platform or a raised floor.
			local spot = if distance <= mutant.config.reach * 0.6 and now >= mutant.nextAttack
				then findGround(Vector3.new(mutant.position.X, feet(prey).Y, mutant.position.Z))
				else nil
			if spot and clear(spot, feet(prey)) then
				mutant.position = spot
				setMode(mutant, "emerge", mutant.config.windup)
			else
				step(mutant, feet(prey), mutant.config.run, dt) -- through the ground, so walls do not matter
			end
		end
	end
end

local function packAttackers(mutant: Mutant, target: Runs.Run): number
	local count = 0
	for _, other in mutant.group do
		if other ~= mutant and other.health > 0 and other.target == target and other.mode == "lunge" then
			count += 1
		end
	end
	return count
end

local function alertPack(leader: Mutant, target: Runs.Run)
	for _, other in mutants do
		if other.type == "PackHunter" and other.health > 0 and (other.mode == "patrol" or other.mode == "investigate") then
			if other.group == leader.group or (other.position - leader.position).Magnitude <= Mutants.PackHunter.howlRange * METRE then
				other.target = target
				setMode(other, "howl", Mutants.PackHunter.howl)
			end
		end
	end
	leader.target = target
	setMode(leader, "howl", Mutants.PackHunter.howl)
end

-- One howls, then the whole pack circles the target while two at a time attack.
local function thinkPackHunter(mutant: Mutant, dt: number)
	local rules = Mutants.PackHunter
	local now = os.clock()
	if mutant.mode == "patrol" or mutant.mode == "investigate" then
		local seen = hunted(mutant) or nearestSeen(mutant.position, rules)
		if seen then
			alertPack(mutant, seen)
		elseif mutant.heard then
			setMode(mutant, "investigate")
			mutant.goal = mutant.heard.position
			mutant.home = mutant.heard.position
		elseif mutant.mode == "investigate" and mutant.goal then
			if travel(mutant, mutant.goal, mutant.config.run, dt) or lost(mutant) then
				setMode(mutant, "patrol", 2)
			end
		else
			patrol(mutant, 20 * METRE, dt)
		end
		mutant.heard = nil
		return
	end
	local target = mutant.target
	if not target or not alive(target) or (feet(target) - mutant.position).Magnitude > rules.giveUp * METRE or lost(mutant) then
		mutant.target = nil
		mutant.home = mutant.position
		setMode(mutant, "patrol", 2)
		return
	end
	if mutant.mode == "howl" then
		local offset = feet(target) - mutant.position
		mutant.yaw = math.atan2(-offset.X, -offset.Z)
		mutant.state = if mutant == mutant.group[1] or mutant.group[1].health <= 0 then "Howl" else "Idle"
		if now >= mutant.modeUntil then
			setMode(mutant, "circle")
		end
		return
	end
	if tryAttack(mutant, target) then
		return
	end
	if packAttackers(mutant, target) < rules.attackers then
		mutant.mode = "lunge"
		travel(mutant, feet(target), mutant.config.run, dt)
	else
		mutant.mode = "circle"
		local index = table.find(mutant.group, mutant) or 1
		local angle = index / #mutant.group * 2 * math.pi + now * 0.4
		travel(mutant, feet(target) + Vector3.new(math.cos(angle), 0, math.sin(angle)) * rules.circle, mutant.config.run, dt)
	end
end

-- Any other kind: alone, by sight and sound.
local function thinkHunter(mutant: Mutant, dt: number)
	local rules = Mutants.Hunter
	local seen = hunted(mutant) or nearestSeen(mutant.position, rules)
	local heard = mutant.heard
	mutant.heard = nil
	if seen then
		mutant.target = seen
		if mutant.mode ~= "chase" then
			setMode(mutant, "chase")
		end
		mutant.goal = feet(seen)
	elseif heard then
		if mutant.mode ~= "chase" then
			setMode(mutant, "chase")
		end
		mutant.goal = heard.position
	end
	local close = nearestRun(mutant.position, mutant.config.reach)
	if close and (seen or not close.crouch) and tryAttack(mutant, close) then
		return
	end
	if mutant.mode == "chase" and mutant.goal then
		if travel(mutant, mutant.goal, mutant.config.run, dt) or lost(mutant) then
			mutant.home = mutant.position
			mutant.target = nil
			setMode(mutant, "search", rules.search)
		end
	elseif mutant.mode == "search" and os.clock() < mutant.modeUntil then
		mutant.state = "Idle"
	else
		if mutant.mode ~= "patrol" then
			setMode(mutant, "patrol")
		end
		patrol(mutant, rules.patrol * METRE, dt)
	end
end

local THINK: { [string]: (Mutant, number) -> () } =
	{ BlindOne = thinkBlindOne, Burrower = thinkBurrower, PackHunter = thinkPackHunter }
for kind, think in MutantMinds.Think do
	THINK[kind] = think
end

local function keepApart(mutant: Mutant)
	for _, other in mutant.group do
		local offset = flat(mutant.position - other.position)
		if other ~= mutant and other.health > 0 and offset.Magnitude < SPACING and offset.Magnitude > 0.01 then
			local pushed = mutant.position + offset.Unit * 0.3
			if clear(mutant.position, pushed) and safe(mutant.position, pushed) then
				mutant.position = pushed
			end
			return
		end
	end
end

-- Director -----------------------------------------------------------------------------------------------

function MutantService.spawn(type: string, at: Vector3, size: number): { Mutant }
	local config = Mutants.Types[type]
	local group: { Mutant } = {}
	for index = 1, size do
		lastId = lastId % 65535 + 1
		local angle = index / size * 2 * math.pi
		local offset = if size > 1 then Vector3.new(math.cos(angle), 0, math.sin(angle)) * SPACING else Vector3.zero
		local position = if clear(at, at + offset) and safe(at, at + offset) then at + offset else at
		local mutant: Mutant = {
			id = lastId,
			type = type,
			config = config,
			group = group,
			home = at,
			position = ground(position),
			yaw = math.random() * 2 * math.pi,
			state = if type == "Brute" then "Sleep" else "Idle",
			health = config.health,
			mode = if type == "Burrower" then "buried" elseif type == "Brute" then "sleep" else "patrol",
			modeUntil = os.clock() + math.random() * 3,
			nextAttack = 0,
			pathing = false,
			nextPath = 0,
			detourUntil = 0,
			huntUntil = 0,
		}
		table.insert(group, mutant)
		mutants[lastId] = mutant
	end
	return group
end

-- For developers: what a Snatcher took still drops.
function MutantService.killAll(): number
	local count = 0
	for _, mutant in mutants do
		if mutant.health > 0 then
			mutant.health, mutant.state, mutant.mode = 0, "Dead", "dead"
			mutant.modeUntil = os.clock() + Mutants.CorpseSeconds
			MutantMinds.died(mutant)
			count += 1
		end
	end
	return count
end

local function hidden(position: Vector3): boolean
	for _, run in Runs.all() do
		if alive(run) and clear(position, feet(run)) then
			return false
		end
	end
	return true
end

-- Places to stand under a roof, next to a container.
local function findNests(containers: { Instance })
	table.clear(nests)
	for _, marker in containers do
		local part = if marker:IsA("Model") then marker.PrimaryPart else marker
		if not part or not part:IsA("BasePart") then
			continue
		end
		local from = part.Position + Vector3.new(0, part.Size.Y / 2 + 0.5, 0)
		local first = math.random(8)
		for turn = 1, 8 do
			local angle = (first + turn) / 8 * 2 * math.pi
			local way = Vector3.new(math.cos(angle), 0, math.sin(angle)) * 6
			local floor = if workspace:Raycast(from, way, params) then nil else findGround(from + way - Vector3.new(0, 2, 0))
			if floor and math.abs(floor.Y - part.Position.Y) < 5 then
				local above = workspace:Raycast(floor + Vector3.new(0, 0.2, 0), Vector3.new(0, 30, 0), params)
				if above and above.Position.Y - floor.Y > 6 then
					table.insert(nests, { position = floor, only = "BlindOne" })
					break
				end
			end
		end
	end
end

local function sum(): number
	local used = 0
	for _, mutant in mutants do
		used += if mutant.health > 0 then mutant.config.cost else 0
	end
	return used
end

-- Sends a mutant after a player it may not see: a rush, or the call of a Crier.
local function summon(mutant: Mutant, run: Runs.Run, seconds: number): boolean
	-- A Brute only minds its own ground, and a Moth only follows light.
	if mutant.type == "Brute" or (mutant.type == "Moth" and not MutantMinds.lit(run)) then
		return false
	end
	mutant.prey = run
	mutant.huntUntil = os.clock() + seconds
	return true
end

-- Too loud: everything nearby runs to the player, and a new group comes out of the nearest hiding place.
local function rush(run: Runs.Run): boolean
	local rules = Mutants.Rush
	local place = feet(run)
	local coming = false
	local function send(mutant: Mutant)
		coming = summon(mutant, run, rules.seconds) or coming
	end
	for _, mutant in mutants do
		if mutant.health > 0 and (mutant.position - place).Magnitude <= rules.range * METRE then
			send(mutant)
		end
	end
	local best: Spot?
	local bestDistance = rules.far * METRE
	for _, list in { spots, nests } do
		for _, spot in list do
			local distance = (spot.position - place).Magnitude
			local wrongLevel = math.abs(spot.position.Y - place.Y) > 25
			if distance > rules.near * METRE and distance < bestDistance and not wrongLevel and hidden(spot.position) then
				best, bestDistance = spot, distance
			end
		end
	end
	local room = Mutants.Director.cap + rules.overCap - sum()
	if best and room >= rules.extra and not MutantService.scripted then
		for _, mutant in MutantService.spawn("BlindOne", best.position, rules.extra) do
			send(mutant)
		end
	end
	return coming
end

local function roomForBrute(at: Vector3): boolean
	local config = Mutants.Director
	local count = 0
	for _, mutant in mutants do
		if mutant.type == "Brute" and mutant.health > 0 then
			count += 1
			if (mutant.home - at).Magnitude < config.bruteApart then
				return false
			end
		end
	end
	return count < config.brutes
end

local met: { [string]: number } = {} -- when the director last sent each kind
local nextDebut = 0

local function direct(seconds: number)
	local config = Mutants.Director
	local now = os.clock()
	if now < nextDecision then
		return
	end
	nextDecision = now + config.every

	local used = 0
	for id, mutant in mutants do
		if mutant.health > 0 then
			-- A Snatcher with loot is not taken away before its time is up.
			if MutantMinds.carrying(mutant) or nearestRun(mutant.position, config.despawn * METRE) then
				used += mutant.config.cost
			else
				mutants[id] = nil
			end
		end
	end
	local room = Director.wanted(Runs.count(), seconds, RadiationService.redShare(), crowd) - used
	local debut = seconds >= config.debutFrom and now >= nextDebut and used < config.cap
	if (room < 1 and not debut) or now < calmUntil then
		return
	end

	local first = {}
	local options = {}
	for _, spot in spots do
		local _, distance = nearestRun(spot.position, config.far * METRE)
		if distance > config.near * METRE and distance < config.far * METRE and hidden(spot.position) then
			for _, type in Director.allowed(RadiationService.levelAt(spot.position + Vector3.new(0, 2, 0)), seconds, spot.only) do
				if type ~= "Brute" or roomForBrute(spot.position) then
					local kind = Mutants.Types[type]
					if
						debut
						and now - (met[type] or -math.huge) >= config.debutAgain
						and room + config.debutExtra >= kind.cost * kind.group.min
					then
						table.insert(first, { type = type, size = kind.group.min, position = spot.position })
					end
					local size = Director.groupSize(type, room, math.random)
					if size > 0 then
						table.insert(options, { type = type, size = size, position = spot.position })
					end
				end
			end
		end
	end
	-- A kind nobody has met yet goes first; otherwise some groups wait indoors.
	if #first == 0 and #nests > 0 and math.random() < config.indoors then
		local waiting = {}
		for _, spot in nests do
			local _, distance = nearestRun(spot.position, config.far * METRE)
			local taken = false
			for _, mutant in mutants do
				taken = taken or (mutant.position - spot.position).Magnitude < 25
			end
			if not taken and distance > config.nearIndoors * METRE and distance < config.far * METRE and hidden(spot.position) then
				table.insert(waiting, { type = "BlindOne", size = math.min(math.floor(room), math.random(config.lurkers)), position = spot.position })
			end
		end
		if #waiting > 0 then
			options = waiting
		end
	end
	if #first > 0 then
		options = first
		nextDebut = now + config.debutEvery
	end
	if #options > 0 then
		local choice = options[math.random(#options)]
		met[choice.type] = now
		MutantService.spawn(choice.type, choice.position, choice.size)
	end
end

-- Interface ----------------------------------------------------------------------------------------------

function MutantService.setup(markers: BlockLoader.Markers)
	MutantService.clear()
	table.clear(spots)
	params = rayParams()
	findNests(markers.Containers or {})
	crowd = Danger.Levels[Blocks.dangerOf((markers.MutantSpawns or markers.RadZones or {})[1])].mutants
	local list: { Instance } = markers.MutantSpawns or {}
	if #list == 0 then
		list = markers.RadZones or {}
	end
	for _, marker in list do
		if marker:IsA("BasePart") then
			local type = marker:GetAttribute("Type")
			if type ~= nil and not Mutants.Types[type :: string] then
				warn(`{marker:GetFullName()} has unknown mutant Type "{type}", the zone decides instead`)
				type = nil
			end
			local position = marker.Position - Vector3.new(0, marker.Size.Y / 2, 0)
			table.insert(spots, { position = position, only = type :: any })
		end
	end
end

function MutantService.clear()
	table.clear(mutants)
	generation += 1
	nextDecision = 0
	calmUntil = 0
	table.clear(met)
	nextDebut = 0
end

function MutantService.all(): { [number]: Mutant }
	return mutants
end

-- What weapons can hit. Buried mutants are out of reach.
function MutantService.targets(): { { position: Vector3, radius: number, mutant: number } }
	local list = {}
	for id, mutant in mutants do
		if mutant.health > 0 and mutant.mode ~= "buried" then
			table.insert(list, {
				position = mutant.position + Vector3.new(0, mutant.config.height, 0),
				radius = mutant.config.radius,
				mutant = id,
			})
		end
	end
	return list
end

function MutantService.hurt(id: number, amount: number, by: Runs.Run)
	local mutant = mutants[id]
	if not mutant or mutant.health <= 0 then
		return
	end
	mutant.health -= amount * MutantMinds.armour(mutant, by)
	if mutant.health > 0 then
		if mutant.type == "PackHunter" and mutant.mode == "patrol" then
			alertPack(mutant, by)
		elseif mutant.type == "BlindOne" then
			mutant.heard = { position = feet(by), strength = math.huge, at = os.clock() }
		else
			MutantMinds.hurt(mutant, by)
		end
		return
	end
	mutant.state = "Dead"
	mutant.mode = "dead"
	mutant.modeUntil = os.clock() + Mutants.CorpseSeconds
	MutantMinds.died(mutant)
	if mutant.admin then
		return -- spawned by a developer: no XP, no quests, no season kills
	end
	by.kills += 1
	local data = DataService.get(by.player)
	if data and not by.test then
		Quests.record(data.quests, os.time(), "kill", 1, mutant.type)
	end
	local _, added = ProgressionService.addXp(by.player, mutant.config.xp)
	by.xp += added
	DataService.sync(by.player)
end

-- A shot without a silencer can be seen.
function MutantService.flash(run: Runs.Run)
	MutantMinds.flash(mutants, run)
end

local function send()
	for player, run in Runs.all() do
		if run.spawned then
			local views = {}
			for _, mutant in mutants do
				if mutant.mode ~= "buried" and (mutant.position - run.root.Position).Magnitude <= Mutants.ShowRange * METRE then
					table.insert(views, {
						id = mutant.id,
						type = mutant.type,
						state = mutant.state,
						health = math.max(0, mutant.health) / mutant.config.health,
						position = mutant.position,
						yaw = mutant.yaw,
					})
				end
			end
			NetService.send(player, "MutantSync", MutantCodec.pack(views))
		end
	end
end

-- For the server command line (F9): print(game.ServerStorage:GetAttribute("Enemies")). Command lines cannot reach into
-- this module, and ServerStorage is not sent to players.
local nextReport = 0
local function report()
	local now = os.clock()
	if now < nextReport then
		return
	end
	nextReport = now + 2
	local count: { [string]: number } = {}
	local lines = {}
	for _, mutant in mutants do
		if mutant.health > 0 then
			count[mutant.type] = (count[mutant.type] or 0) + 1
			local at = mutant.position
			local where = string.format("%.0f, %.0f, %.0f", at.X, at.Y, at.Z)
			table.insert(lines, `{mutant.type} at {where}{if mutant.mode == "buried" then " (underground)" else ""}`)
		end
	end
	table.sort(lines)
	local totals = {}
	for kind, number in count do
		table.insert(totals, `{kind} {number}`)
	end
	table.sort(totals)
	table.insert(lines, `{#lines} alive: {table.concat(totals, ", ")}`)
	ServerStorage:SetAttribute("Enemies", table.concat(lines, "\n"))
end

function MutantService.step(dt: number, seconds: number)
	params = rayParams()
	StealthService.step(dt, rush)
	if not MutantService.scripted then
		direct(seconds)
	end
	for id, mutant in mutants do
		if mutant.health <= 0 then
			if os.clock() >= mutant.modeUntil then
				mutants[id] = nil
			end
		elseif
			not MutantAbilities.step(mutant, mutant.target or hunted(mutant), dt)
			and not MutantMinds.holds(mutant)
			and not finishAttack(mutant)
		then
			(THINK[mutant.type] or thinkHunter)(mutant, dt)
			if mutant.mode ~= "buried" then
				keepApart(mutant)
			end
		end
	end
	send()
	report()
end

function MutantService.start()
	StealthService.start()
	local abilities: any = MutantAbilities
	if abilities.setup then
		abilities.setup({ travel = travel, clear = clear, feet = feet, bite = bite, struck = struck, nearestRun = nearestRun })
	end
	MutantMinds.setup({
		travel = travel,
		patrol = patrol,
		setMode = setMode,
		lost = lost,
		tryAttack = tryAttack,
		clear = clear,
		safe = safe,
		floor = findGround,
		feet = feet,
		hunted = hunted,
		nearestRun = nearestRun,
		nearestSeen = nearestSeen,
		summon = summon,
		all = function()
			return mutants
		end,
		remove = function(mutant)
			mutants[mutant.id] = nil
		end,
	})
	NoiseService.listen(function(position, studs)
		local now = os.clock()
		for _, mutant in mutants do
			local strength = studs - (position - mutant.position).Magnitude
			if strength > 0 and mutant.health > 0 then
				-- A louder noise wins for two seconds, so a bolt can draw a Blind One away from footsteps.
				local old = mutant.heard
				if not old or strength > old.strength or now - old.at > 2 then
					mutant.heard = { position = position, strength = strength, at = now }
				end
			end
		end
	end)
end

return MutantService
