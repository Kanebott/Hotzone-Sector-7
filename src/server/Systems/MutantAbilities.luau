--!strict
-- Special abilities of the mutants. MutantService asks once per tick and mutant, before its normal behaviour.
-- Every ability shows itself before it hurts, so a player who watches can avoid it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Mutants = require(ReplicatedStorage.Shared.Config.Mutants)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

local Rules = Mutants.Abilities

-- What MutantService lends to the abilities.
export type Tools = {
	travel: (mutant: any, to: Vector3, speed: number, dt: number) -> boolean,
	clear: (from: Vector3, to: Vector3) -> boolean,
	feet: (run: Runs.Run) -> Vector3,
	bite: (mutant: any, victim: Runs.Run) -> (),
	struck: (mutant: any, victim: Runs.Run, move: string) -> (),
	nearestRun: (position: Vector3, range: number) -> (Runs.Run?, number),
}
-- What a mutant is doing. It lives apart from the mutant, and goes away with it.
type Act = {
	readyAt: number,
	lastMode: string,
	phase: string?,
	since: number,
	target: Runs.Run?,
	to: Vector3,
	heading: Vector3,
	speed: number,
	locked: boolean,
	reach: number, -- how far the wave has come
	places: { [Runs.Run]: Vector3 },
}

local MutantAbilities = {}

local tools: Tools
local acts: { [any]: Act } = setmetatable({}, { __mode = "k" }) :: any

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function alive(run: Runs.Run?): boolean
	return run ~= nil and run.open and run.spawned and run.humanoid.Health > 0 and not run.ghost
end

local function face(mutant: any, to: Vector3)
	local offset = flat(to - mutant.position)
	if offset.Magnitude > 0.1 then
		mutant.yaw = math.atan2(-offset.X, -offset.Z)
	end
end

local function enter(act: Act, phase: string?)
	act.phase = phase
	act.since = os.clock()
end

local function stop(act: Act, cooldown: number)
	enter(act, nil)
	act.target = nil
	table.clear(act.places)
	act.readyAt = os.clock() + cooldown * (0.8 + 0.4 * math.random())
end

-- Kinds: each returns true while the ability has the mutant ------------------------------------------------

local function blindOne(mutant: any, act: Act): boolean
	local rules = Rules.BlindOne
	local now = os.clock()
	local time = now - act.since
	if not act.phase then
		local lostIt = mutant.mode == "search" and act.lastMode == "chase"
		if lostIt and now >= act.readyAt and not mutant.hitAt then
			if math.random() < rules.chance then
				enter(act, "gasp")
				mutant.state = "Shriek"
				return true
			end
			act.readyAt = now + 2
		end
		return false
	end
	mutant.state = "Shriek"
	if act.phase == "gasp" and time >= rules.windup then
		enter(act, "warn") -- the scream; time to stop moving before it listens
	elseif act.phase == "warn" and time >= rules.warn then
		enter(act, "echo")
		for _, run in Runs.all() do
			if alive(run) and (tools.feet(run) - mutant.position).Magnitude <= rules.range then
				act.places[run] = run.root.Position
			end
		end
	elseif act.phase == "echo" and time >= rules.listen then
		enter(act, "fade")
		for run, place in act.places do
			if alive(run) and (run.root.Position - place).Magnitude > rules.moved then
				NoiseService.emit(tools.feet(run), rules.noise)
			end
		end
	elseif act.phase == "fade" and time >= rules.length - rules.windup - rules.warn - rules.listen then
		stop(act, rules.cooldown)
		return false
	end
	return true
end

local function packHunter(mutant: any, act: Act, target: Runs.Run?, dt: number): boolean
	local rules = Rules.PackHunter
	local now = os.clock()
	local time = now - act.since
	if not act.phase then
		if not target or not alive(target) or now < act.readyAt or mutant.hitAt then
			return false
		end
		if mutant.mode ~= "lunge" and mutant.mode ~= "circle" then
			return false
		end
		local to = tools.feet(target)
		local distance = (to - mutant.position).Magnitude
		if
			distance < rules.near
			or distance > rules.far
			or math.abs(to.Y - mutant.position.Y) > 4
			or not tools.clear(mutant.position, to)
		then
			return false
		end
		act.target = target
		enter(act, "crouch")
		mutant.state = "Pounce"
		face(mutant, to)
		return true
	end
	mutant.state = "Pounce"
	local prey = act.target
	if act.phase == "crouch" then
		if prey and alive(prey) and (tools.feet(prey) - mutant.position).Magnitude < rules.far * 1.5 then
			face(mutant, tools.feet(prey))
			if time >= rules.windup then
				act.to = tools.feet(prey)
				act.speed = flat(act.to - mutant.position).Magnitude / rules.leap
				enter(act, "leap")
			end
		else
			stop(act, 1)
			return false
		end
	elseif act.phase == "leap" then
		local there = tools.travel(mutant, act.to, math.max(act.speed, mutant.config.run + 1), dt)
		local blocked = mutant.state == "Idle"
		mutant.state = "Pounce"
		if there or blocked or time >= rules.leap then
			if prey and alive(prey) and (tools.feet(prey) - mutant.position).Magnitude <= rules.hit then
				prey.stunnedUntil = math.max(prey.stunnedUntil, now + rules.stun)
				tools.bite(mutant, prey)
			end
			enter(act, "land")
		end
	elseif time >= rules.land then
		mutant.nextAttack = math.max(mutant.nextAttack, now + 0.3)
		stop(act, rules.cooldown)
		return false
	end
	return true
end

local function burrower(mutant: any, act: Act): boolean
	local rules = Rules.Burrower
	local now = os.clock()
	local time = now - act.since
	if not act.phase then
		if mutant.mode ~= "surface" then
			act.readyAt = math.huge -- once each time it comes up, `rest` seconds after the strike
			return false
		end
		if act.lastMode ~= "surface" then
			act.readyAt = now + rules.rest
		end
		if now < act.readyAt then
			return false
		end
		act.readyAt = math.huge
		local prey, distance = tools.nearestRun(mutant.position, rules.range)
		if not prey or distance < rules.near then
			return false
		end
		mutant.modeUntil += rules.windup + rules.slam
		face(mutant, tools.feet(prey))
		enter(act, "rear")
		mutant.state = "Shriek"
		return true
	end
	if act.phase == "rear" then
		mutant.state = "Shriek"
		if time >= rules.windup then
			enter(act, "slam")
			act.reach = 0
			mutant.state = "Pounce"
		end
		return true
	end
	-- The wave runs outwards. It passes under whoever is in the air.
	mutant.state = "Pounce"
	local before = act.reach
	act.reach = math.clamp((time - rules.impact) * rules.speed, 0, rules.range)
	if act.reach > before then
		for _, run in Runs.all() do
			if alive(run) then
				local offset = tools.feet(run) - mutant.position
				local distance = flat(offset).Magnitude
				local onGround = offset.Y < rules.jump and offset.Y > -rules.height
				if onGround and distance > before and distance <= act.reach then
					run.stunnedUntil = math.max(run.stunnedUntil, now + rules.stun)
					Runs.hurt(run, rules.damage, mutant.type, mutant.position)
					tools.struck(mutant, run, "Wave")
				end
			end
		end
	end
	if time >= rules.slam and act.reach >= rules.range then
		enter(act, nil)
		return false
	end
	return true
end

local function ripper(mutant: any, act: Act, target: Runs.Run?, dt: number): boolean
	local rules = Rules.Ripper
	local now = os.clock()
	local time = now - act.since
	if not act.phase then
		if not target or not alive(target) or now < act.readyAt or mutant.hitAt or mutant.mode ~= "chase" then
			return false
		end
		local to = tools.feet(target)
		local distance = (to - mutant.position).Magnitude
		if distance < rules.near or distance > rules.far or not tools.clear(mutant.position, to) then
			return false
		end
		act.target = target
		enter(act, "warn")
		face(mutant, to)
		mutant.state = "Shriek"
		return true
	end
	local prey = act.target
	if act.phase == "warn" then
		mutant.state = "Shriek"
		if not prey or not alive(prey) then
			stop(act, 1)
			return false
		end
		face(mutant, tools.feet(prey))
		if time >= rules.windup then
			act.heading = Vector3.new(-math.sin(mutant.yaw), 0, -math.cos(mutant.yaw))
			act.locked = false
			enter(act, "sprint")
		end
		return true
	elseif act.phase == "sprint" then
		local finished = time >= rules.longest or not prey or not alive(prey)
		if prey and not finished then
			local offset = flat(tools.feet(prey) - mutant.position)
			if
				offset.Magnitude <= mutant.config.reach
				and math.abs(tools.feet(prey).Y - mutant.position.Y) < 6
			then
				tools.bite(mutant, prey)
				finished = true
			elseif not act.locked then
				-- Bends its course by at most `bend` degrees a second, so a sidestep at the right moment works.
				local want = math.atan2(offset.X, offset.Z)
				local have = math.atan2(act.heading.X, act.heading.Z)
				local most = math.rad(rules.bend) * dt
				local turn = math.clamp((want - have + math.pi) % (2 * math.pi) - math.pi, -most, most)
				act.heading = Vector3.new(math.sin(have + turn), 0, math.cos(have + turn))
				if offset.Magnitude <= rules.lock then
					act.locked = true
					act.to = mutant.position + act.heading * (offset.Magnitude + rules.past)
				end
			end
		end
		if not finished then
			local goal = if act.locked
				then act.to
				else mutant.position + act.heading * math.max(6, rules.speed * dt * 2)
			-- A wall ends it. travel() would look for a way around.
			local there = not tools.clear(mutant.position, goal)
				or tools.travel(mutant, goal, rules.speed, dt)
			finished = (there and (act.locked or not tools.clear(mutant.position, goal)))
				or mutant.state == "Idle"
		end
		mutant.state = "Sprint"
		if finished then
			mutant.path = nil
			enter(act, "tired")
			mutant.state = "Tired"
		end
		return true
	end
	mutant.state = "Tired"
	if time >= rules.tired then
		stop(act, rules.cooldown)
		return false
	end
	return true
end

local KINDS: { [string]: (any, Act, Runs.Run?, number) -> boolean } =
	{ BlindOne = blindOne, PackHunter = packHunter, Burrower = burrower, Ripper = ripper }

function MutantAbilities.setup(given: Tools)
	tools = given
end

-- Returns true while an ability controls the mutant; it then does nothing else in this tick.
function MutantAbilities.step(mutant: any, target: Runs.Run?, dt: number): boolean
	local kind = KINDS[mutant.type]
	if not kind or not tools then
		return false
	end
	local act = acts[mutant]
	if not act then
		act = {
			readyAt = os.clock() + math.random() * 3,
			lastMode = mutant.mode,
			since = 0,
			to = Vector3.zero,
			heading = Vector3.zero,
			speed = 0,
			locked = false,
			reach = 0,
			places = {},
		}
		acts[mutant] = act
	end
	local busy = kind(mutant, act, target, dt)
	act.lastMode = mutant.mode
	return busy
end

return MutantAbilities
