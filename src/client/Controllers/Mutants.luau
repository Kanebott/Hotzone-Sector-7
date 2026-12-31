--!strict
-- Draws the mutants the server reports: pooled models, smoothed positions, animation from code.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Game = require(ReplicatedStorage.Shared.Config.Game)
local Mutants = require(ReplicatedStorage.Shared.Config.Mutants)
local Net = require(ReplicatedStorage.Shared.Net)
local MutantCodec = require(ReplicatedStorage.Shared.Net.MutantCodec)
local Components = require("../UI/Components")
local Theme = require("../UI/Theme")
local Body = require("../Models/MutantBody")
local Models = require("../Models/MutantModels")
local Poses = require("../Models/MutantPoses")
local Rigs = require("../Models/MutantRigs")
local Particles = require("./Particles")
local State = require("./State")

type Actor = {
	id: number,
	type: string,
	body: Models.Figure,
	state: string,
	stateSince: number,
	position: Vector3,
	goal: Vector3,
	yaw: number,
	goalYaw: number,
	health: number,
	phase: number,
	speed: number,
	seen: number,
	nextDust: number,
	beats: number, -- how many of the timed effects of this state were shown
	pose: Poses.Pose,
	fadeFrom: Poses.Pose?,
	hurtAt: number,
	attacks: number, -- how many swings it has started: left and right take turns
	hurtSide: number,
	skipped: number,
}
type Wave = {
	from: Vector3,
	start: number,
	speed: number,
	range: number,
	effect: string,
	count: number,
	steps: number,
}

local Abilities = Mutants.Abilities
local SMOOTH = 12 -- higher follows the server faster
local FADE = 0.14 -- seconds from one state's pose to the next
local FLINCH = 0.35
local FLINCH_BONES: { [string]: number } = { chest = 0.6, head = 1 }
-- The server moves on as soon as the blow has landed; the swing is drawn to its end.
local SWING: { [string]: number } = {
	BlindOne = 1.1, PackHunter = 0.8, Ripper = 0.9, Burrower = 0.85,
	StillOne = 0.7, Moth = 0.8, Snatcher = 0.7, Crier = 0.5, Brute = 1.4,
}
local AFTER_SWING = { Idle = true, Walk = true, Run = true, Flee = true } -- a Snatcher runs as soon as it has hit
local FORGET = 0.6 -- seconds without news until a mutant is hidden
local FAR = 110 -- studs from the camera: beyond it only every third frame is animated
local WAVE_STEP = 4.5 -- studs between two rings of a wave
local HOWL_TOAST = "A pack is howling nearby"
local LISTEN_TOAST = "It is listening. Don't move!"
local CRIER_TOAST = "A Crier has seen you! Silence it."
local CRIER_SIGHT = Mutants.Crier.sight * Game.StudsPerMeter
local CRIER_CALL = Mutants.Crier.range * Game.StudsPerMeter
local SMASH = Vector3.new(0, 0, -2.6) -- where the claws of a Burrower come down

local Controller = {}

local actors: { [number]: Actor } = {}
local pools: { [string]: { Models.Figure } } = {}
local waves: { Wave } = {}
local folder: Folder

local function take(type: string): Models.Figure
	local pool = pools[type]
	local body = if pool then table.remove(pool) else nil
	local ready = body or Models.build(type)
	ready.model.Parent = folder
	return ready
end

local function release(actor: Actor)
	actors[actor.id] = nil
	actor.body.model.Parent = nil
	pools[actor.type] = pools[actor.type] or {}
	table.insert(pools[actor.type], actor.body)
end

-- Shakes the screen, weaker the farther away it happens.
local function shake(position: Vector3, range: number, seconds: number)
	local root = State.root()
	local distance = if root then (root.Position - position).Magnitude else math.huge
	if distance < range then
		State.set("rumble", seconds * (1 - 0.7 * distance / range))
	end
end

local function wave(from: Vector3, speed: number, range: number, effect: string, count: number)
	table.insert(waves, {
		from = from,
		start = os.clock(),
		speed = speed,
		range = range,
		effect = effect,
		count = count,
		steps = 0,
	})
end

local function head(actor: Actor): Vector3
	local frame = actor.body.frames.head
	local place = CFrame.new(actor.position) * CFrame.Angles(0, actor.yaw, 0)
	return if frame then (place * frame).Position else actor.position + Vector3.new(0, 3, 0)
end

local function forward(actor: Actor): Vector3
	return Vector3.new(-math.sin(actor.yaw), 0, -math.cos(actor.yaw))
end

-- Says so to whoever stands within reach of a Blind One's ears. It stays up until the listening is over.
local function listening(actor: Actor)
	local rules = Abilities.BlindOne
	local root = State.root()
	if root and (root.Position - actor.position).Magnitude < rules.range then
		Components.toast(LISTEN_TOAST, Theme.Red, rules.warn + rules.listen)
	end
end

-- Effects that belong to a moment within a state: { seconds, what happens }.
local BEATS: { [string]: { [string]: { { at: number, play: (Actor) -> () } } } } = {
	BlindOne = {
		Shriek = {
			{
				at = Abilities.BlindOne.windup,
				play = function(actor)
					Particles.play("Spit", head(actor), forward(actor), 14)
					wave(actor.position, 60, Abilities.BlindOne.range, "Echo", 3)
					shake(actor.position, Abilities.BlindOne.range, 0.5)
					listening(actor)
				end,
			},
			{
				-- Now it listens: a second ring, and the warning for whoever has come near since the scream.
				at = Abilities.BlindOne.windup + Abilities.BlindOne.warn,
				play = function(actor)
					wave(actor.position, 90, Abilities.BlindOne.range, "Echo", 1)
					listening(actor)
				end,
			},
		},
	},
	PackHunter = {
		Pounce = {
			{
				at = Abilities.PackHunter.windup,
				play = function(actor)
					Particles.play("Dust", actor.position, Vector3.yAxis, 12)
				end,
			},
			{
				at = Abilities.PackHunter.windup + Abilities.PackHunter.leap,
				play = function(actor)
					Particles.play("Dust", actor.position, Vector3.yAxis, 20)
					shake(actor.position, 18, 0.25)
				end,
			},
		},
	},
	Ripper = {
		Shriek = {
			{
				at = 0.2,
				play = function(actor)
					Particles.play("Spit", head(actor), (forward(actor) + Vector3.yAxis * 0.5).Unit, 16)
					shake(actor.position, 60, 0.3)
				end,
			},
		},
		Sprint = {
			{
				at = 0,
				play = function(actor)
					Particles.play("Dust", actor.position, (Vector3.yAxis - forward(actor)).Unit, 26)
				end,
			},
		},
	},
	Crier = {
		Shriek = {
			{
				at = 0,
				play = function(actor)
					wave(actor.position, 90, CRIER_CALL, "Echo", 2)
					shake(actor.position, CRIER_CALL, 0.4)
				end,
			},
		},
	},
	Brute = {
		Shriek = {
			{
				at = 0.2,
				play = function(actor)
					Particles.play("Dust", actor.position, Vector3.yAxis, 30)
					shake(actor.position, 70, 0.6)
				end,
			},
		},
		Attack = {
			{
				at = Mutants.Types.Brute.windup,
				play = function(actor)
					Particles.play("Dust", actor.position + forward(actor) * 4, Vector3.yAxis, 30)
					shake(actor.position, 40, 0.5)
				end,
			},
		},
	},
	Burrower = {
		Pounce = {
			{
				at = Abilities.Burrower.impact,
				play = function(actor)
					local place = CFrame.new(actor.position) * CFrame.Angles(0, actor.yaw, 0) * SMASH
					Particles.play("Dirt", place, Vector3.yAxis, 55)
					wave(actor.position, Abilities.Burrower.speed, Abilities.Burrower.range, "Dirt", 5)
					shake(actor.position, 50, 0.7)
				end,
			},
		},
	},
}

local function enter(actor: Actor, state: string)
	local before = actor.state
	actor.state = state
	actor.stateSince = os.clock()
	actor.beats = 0
	if state == "Attack" then
		actor.attacks += 1
	end
	actor.fadeFrom = if before ~= "" then actor.pose else nil
	State.set("mutantState", { mutant = actor, before = before })
	if state == "Howl" then
		Components.toast(HOWL_TOAST, Theme.Red)
	elseif state == "Shriek" and actor.type == "Crier" then
		local root = State.root()
		if root and (root.Position - actor.position).Magnitude < CRIER_SIGHT then
			Components.toast(CRIER_TOAST, Theme.Red)
		end
	elseif state == "Attack" and actor.type == "Burrower" then
		Particles.play("Dirt", actor.goal, Vector3.yAxis, 45)
	elseif state == "Dead" then
		Particles.play("Blood", actor.position + Vector3.new(0, 1.5, 0), Vector3.yAxis, 14)
	end
end

local function receive(data: buffer)
	local now = os.clock()
	for _, view in MutantCodec.unpack(data) do
		local actor = actors[view.id]
		if actor and actor.type ~= view.type then
			release(actor)
			actor = nil :: any
		end
		if not actor then
			actor = {
				id = view.id,
				type = view.type,
				body = take(view.type),
				state = "",
				stateSince = now,
				position = view.position,
				goal = view.position,
				yaw = view.yaw,
				goalYaw = view.yaw,
				health = view.health,
				phase = 0,
				speed = 0,
				seen = now,
				nextDust = 0,
				beats = 0,
				pose = {},
				hurtAt = 0,
				attacks = view.id,
				hurtSide = 1,
				skipped = 0,
			}
			actors[view.id] = actor
		end
		actor.goal = view.position
		actor.goalYaw = view.yaw
		if view.health < actor.health - 0.01 then
			actor.hurtAt = now
			actor.hurtSide = -actor.hurtSide
		end
		actor.health = view.health
		actor.seen = now
		local swinging = actor.state == "Attack"
			and AFTER_SWING[view.state]
			and now - actor.stateSince < SWING[actor.type]
		if view.state ~= actor.state and not swinging then
			enter(actor, view.state)
		end
	end
end

-- A blow on the player: the head goes the way the swing went.
local function struck(hit: { id: number, type: string, move: string })
	local actor = actors[hit.id]
	local variant = if actor then actor.attacks % 2 else 0
	local side = 0 -- which side of the view the blow comes from: -1 left, 1 right
	local camera = workspace.CurrentCamera
	if actor and camera then
		local offset = actor.position - camera.CFrame.Position
		side = math.clamp(offset:Dot(camera.CFrame.RightVector) / math.max(1, offset.Magnitude) * 2, -1, 1)
	end
	State.set("struck", { key = `{hit.type}:{hit.move}`, variant = variant, side = side })
end

local parts: { BasePart } = {}
local frames: { CFrame } = {}

local function pose(actor: Actor, dt: number, now: number, camera: Camera?)
	local blend = 1 - math.exp(-SMOOTH * dt)
	local before = actor.position
	actor.position = before:Lerp(actor.goal, blend)
	actor.yaw += ((actor.goalYaw - actor.yaw + math.pi) % (2 * math.pi) - math.pi) * blend
	local moved = (actor.position - before) * Vector3.new(1, 0, 1)
	local config = Mutants.Types[actor.type]
	local stride = Rigs[actor.type].stride
	actor.phase += moved.Magnitude * 2 * math.pi / (stride[actor.state] or stride.Walk)
	local pace = math.clamp(moved.Magnitude / math.max(dt, 1e-3) / config.walk, 0, 1)
	actor.speed += (pace - actor.speed) * blend

	local time = now - actor.stateSince
	local states = BEATS[actor.type]
	local beats = states and states[actor.state]
	while beats and beats[actor.beats + 1] and time >= beats[actor.beats + 1].at do
		actor.beats += 1
		beats[actor.beats].play(actor)
	end

	local body = actor.body
	local place = CFrame.new(actor.position) * CFrame.Angles(0, actor.yaw, 0)
	local skip = false
	if camera and next(body.frames) then
		local offset = actor.position - camera.CFrame.Position
		local behind = offset:Dot(camera.CFrame.LookVector) < -12
		skip = (behind or offset.Magnitude > FAR) and actor.skipped < 2
	end
	actor.skipped = if skip then actor.skipped + 1 else 0
	if not skip then
		local turns, whole, grounded = Poses[actor.type]({
			state = actor.state,
			phase = actor.phase,
			speed = actor.speed,
			time = time,
			clock = now + actor.id * 0.7, -- so a group does not breathe in step
			variant = actor.attacks % 2,
		})
		if actor.fadeFrom then
			if time < FADE then
				turns = Body.mix(actor.fadeFrom, turns, time / FADE)
			else
				actor.fadeFrom = nil
			end
		end
		if not actor.fadeFrom then
			actor.pose = turns
		end
		local hurt = 1 - (now - actor.hurtAt) / FLINCH
		if hurt > 0 and actor.state ~= "Dead" then
			-- A hit throws the head and the shoulders back.
			turns = table.clone(turns)
			local kick = hurt * hurt * 22
			for name, share in FLINCH_BONES do
				turns[name] = (turns[name] or Vector3.zero)
					+ Vector3.new(kick, kick * actor.hurtSide, 0) * share
			end
		end
		local dead = if actor.state == "Dead" then math.clamp(time / 0.6, 0, 1) else 0
		Body.solve(actor.type, turns, whole, grounded, dead * dead, body.frames, body.turns)
		Models.bend(body)
	end
	for index, part in body.parts do
		local holder = body.holders[index]
		table.insert(parts, part)
		table.insert(
			frames,
			(if holder == "" then place else place * body.frames[holder]) * body.offsets[index]
		)
	end
end

-- A ring of dust that runs outwards over the ground.
local function runWaves(now: number)
	for index = #waves, 1, -1 do
		local one = waves[index]
		local reach = (now - one.start) * one.speed
		while one.steps * WAVE_STEP <= math.min(reach, one.range) do
			one.steps += 1
			local radius = one.steps * WAVE_STEP
			for point = 1, 8 do
				local angle = (point + (one.steps % 2) * 0.5) / 8 * 2 * math.pi
				local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
				Particles.play(
					one.effect,
					one.from + out * radius,
					(Vector3.yAxis + out * 0.5).Unit,
					one.count
				)
			end
		end
		if reach > one.range then
			table.remove(waves, index)
		end
	end
end

-- Living mutants in sight, for aim assist.
function Controller.targets(): { { position: Vector3, radius: number } }
	local list = {}
	for _, actor in actors do
		if actor.state ~= "Dead" then
			table.insert(
				list,
				{
					position = actor.position + Vector3.new(0, Mutants.Types[actor.type].height, 0),
					radius = Mutants.Types[actor.type].radius,
				}
			)
		end
	end
	return list
end

function Controller.update(dt: number)
	local now = os.clock()
	table.clear(parts)
	table.clear(frames)
	local camera = workspace.CurrentCamera
	runWaves(now)
	for _, actor in actors do
		if now - actor.seen > FORGET then
			release(actor)
			continue
		end
		pose(actor, dt, now, camera)
		if actor.state == "Sprint" and now >= actor.nextDust then
			actor.nextDust = now + 0.09
			Particles.play("Dust", actor.position, (Vector3.yAxis - forward(actor)).Unit, 4)
			shake(actor.position, 45, 0.12)
		elseif actor.type == "Brute" and actor.state == "Run" and now >= actor.nextDust then
			actor.nextDust = now + 0.35 -- every step of its charge can be felt
			Particles.play("Dust", actor.position, Vector3.yAxis, 8)
			shake(actor.position, 45, 0.15)
		elseif actor.state == "Emerge" and now >= actor.nextDust then
			-- The warning before a Burrower strikes: dirt bubbles up and the ground shakes.
			actor.nextDust = now + 0.12
			Particles.play("Dirt", actor.goal, Vector3.yAxis, 5)
			local root = State.root()
			if root and (root.Position - actor.goal).Magnitude < 40 then
				State.set("rumble", 0.15)
			end
		end
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

function Controller.start()
	folder = Instance.new("Folder")
	folder.Name = "Mutants"
	folder.Parent = workspace
	Net.event("MutantSync").OnClientEvent:Connect(receive)
	Net.event("Struck").OnClientEvent:Connect(struck)
	State.changed("run", function(run)
		if not run then
			for _, actor in actors do
				release(actor)
			end
		end
	end)
end

return Controller
