--!strict
-- Draws the mutants the server reports: pooled models, smoothed positions, animation from code.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Mutants = require(ReplicatedStorage.Shared.Config.Mutants)
local Net = require(ReplicatedStorage.Shared.Net)
local MutantCodec = require(ReplicatedStorage.Shared.Net.MutantCodec)
local Components = require("../UI/Components")
local Theme = require("../UI/Theme")
local Poses = require("../Models/MutantPoses")
local Rigs = require("../Models/MutantRigs")
local Particles = require("./Particles")
local State = require("./State")

type Body = { model: Instance, parts: { BasePart }, offsets: { CFrame }, bones: { [string]: CFrame } }
type Actor = {
	id: number,
	type: string,
	body: Body,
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
}

local SMOOTH = 12 -- higher follows the server faster
local STRIDE = 2.2 -- radians of gait per stud walked, divided by the leg length in studs
local FORGET = 0.6 -- seconds without news until a mutant is hidden
local HOWL_TOAST = "A pack is howling nearby"

local Controller = {}

local actors: { [number]: Actor } = {}
local pools: { [string]: { Body } } = {}
local folder: Folder

local function build(type: string): Body
	local rig = Rigs[type]
	local model = Instance.new("Model")
	model.Name = type
	local body: Body = { model = model, parts = {}, offsets = {}, bones = {} }
	for index, piece in rig.pieces do
		local part = Instance.new("Part")
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.Size = piece.size
		part.Color = piece.color
		part.Material = if piece.glow then Enum.Material.Neon else Enum.Material.Leather
		part.CastShadow = piece.size.Magnitude > 1.2 -- small pieces would only cost time on phones
		local mesh = Instance.new("SpecialMesh")
		if piece.shape == "Spike" then
			-- A sphere stretched and sunk into the body reads as a thorn.
			mesh.MeshType = Enum.MeshType.Sphere
			mesh.Scale = Vector3.new(0.8, 1.25, 0.8)
		else
			mesh.MeshType = Enum.MeshType.Sphere
		end
		mesh.Parent = part
		part.Parent = model
		local turn = piece.turn or Vector3.zero
		body.parts[index] = part
		body.offsets[index] = CFrame.new(piece.at)
			* CFrame.Angles(math.rad(turn.X), math.rad(turn.Y), math.rad(turn.Z))
	end
	return body
end

local function take(type: string): Body
	local pool = pools[type]
	local body = if pool then table.remove(pool) else nil
	local ready = body or build(type)
	ready.model.Parent = folder
	return ready
end

local function release(actor: Actor)
	actors[actor.id] = nil
	actor.body.model.Parent = nil
	pools[actor.type] = pools[actor.type] or {}
	table.insert(pools[actor.type], actor.body)
end

local function enter(actor: Actor, state: string)
	local before = actor.state
	actor.state = state
	actor.stateSince = os.clock()
	State.set("mutantState", { mutant = actor, before = before })
	if state == "Howl" then
		Components.toast(HOWL_TOAST, Theme.Red)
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
			}
			actors[view.id] = actor
		end
		actor.goal = view.position
		actor.goalYaw = view.yaw
		actor.health = view.health
		actor.seen = now
		if view.state ~= actor.state then
			enter(actor, view.state)
		end
	end
end

local parts: { BasePart } = {}
local frames: { CFrame } = {}

local function pose(actor: Actor, dt: number, now: number)
	local blend = 1 - math.exp(-SMOOTH * dt)
	local before = actor.position
	actor.position = before:Lerp(actor.goal, blend)
	actor.yaw += ((actor.goalYaw - actor.yaw + math.pi) % (2 * math.pi) - math.pi) * blend
	local moved = (actor.position - before) * Vector3.new(1, 0, 1)
	local config = Mutants.Types[actor.type]
	actor.phase += moved.Magnitude * STRIDE / math.max(1, config.height * 0.8)
	local pace = math.clamp(moved.Magnitude / math.max(dt, 1e-3) / config.walk, 0, 1)
	actor.speed += (pace - actor.speed) * blend

	local rotations, body = Poses[actor.type]({
		state = actor.state,
		phase = actor.phase,
		speed = actor.speed,
		time = now - actor.stateSince,
		clock = now + actor.id * 0.7, -- so a group does not breathe in step
	})
	local root = CFrame.new(actor.position + Vector3.new(0, body.Y, 0))
		* CFrame.Angles(0, actor.yaw, 0)
		* CFrame.Angles(math.rad(body.X), 0, math.rad(body.Z))
	if actor.state == "Dead" then
		local fall = math.clamp((now - actor.stateSince) / 0.5, 0, 1)
		root = CFrame.new(actor.position)
			* CFrame.Angles(0, actor.yaw, 0)
			* CFrame.new(0, 0.5 * fall, 0)
			* CFrame.Angles(0, 0, math.rad(86) * fall * fall)
	end

	local bones = actor.body.bones
	for _, entry in Rigs[actor.type].bones do
		local turn = rotations[entry.name] or Vector3.zero
		local parent = if entry.bone.parent then bones[entry.bone.parent] else root
		bones[entry.name] = parent
			* CFrame.new(entry.bone.at)
			* CFrame.Angles(math.rad(turn.X), math.rad(turn.Y), math.rad(turn.Z))
	end
	for index, piece in Rigs[actor.type].pieces do
		table.insert(parts, actor.body.parts[index])
		table.insert(frames, bones[piece.bone] * actor.body.offsets[index])
	end
end

-- Living mutants in sight, for aim assist.
function Controller.targets(): { { position: Vector3 } }
	local list = {}
	for _, actor in actors do
		if actor.state ~= "Dead" then
			table.insert(list, { position = actor.position + Vector3.new(0, Mutants.Types[actor.type].height, 0) })
		end
	end
	return list
end

function Controller.update(dt: number)
	local now = os.clock()
	table.clear(parts)
	table.clear(frames)
	for _, actor in actors do
		if now - actor.seen > FORGET then
			release(actor)
			continue
		end
		pose(actor, dt, now)
		if actor.state == "Emerge" and now >= actor.nextDust then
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
	State.changed("run", function(run)
		if not run then
			for _, actor in actors do
				release(actor)
			end
		end
	end)
end

return Controller
