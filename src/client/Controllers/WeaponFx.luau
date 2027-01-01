--!strict
-- What everybody sees of a fight: raised arms, muzzle flash, tracers, impacts and shot sounds.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Rigs = require(ReplicatedStorage.Shared.Config.WeaponRigs)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local Spring = require(ReplicatedStorage.Shared.Logic.Spring)
local SurvivorPose = require("../Models/SurvivorPose")
local Particles = require("./Particles")
local Sfx = require("./Sfx")
local Viewmodel = require("./Viewmodel")

local TRACER_SECONDS = 0.05
local TRACERS = 24
local TRACER_COLOR = Color3.fromRGB(255, 206, 130)
local SWING_SECONDS = 0.35
local HEARD = 600 -- studs

-- Built-in sounds, pitched per class, until the files in Config/Sfx are uploaded.
local SHOT_SOUND = "rbxasset://sounds/impact_explosion_03.mp3"
local SWING_SOUND = "rbxasset://sounds/swordlunge.wav"
local HIT_SOUND = "rbxasset://sounds/hit.wav"
local JAM_SOUND = "rbxasset://sounds/clickfast.wav"
local PITCH: { [string]: number } = { Pistol = 2.6, Rifle = 1.9, Heavy = 1.4 }

type Tracer = { beam: Beam, from: Attachment, to: Attachment, light: PointLight }

local DUCK_RATE = 11 -- as fast as the root part sinks (Movement)
local STRIDE = 1.5 -- radians of the step cycle per stud

local WeaponFx = {}

local random = Random.new()
local tracers: { Tracer } = {}
local nextTracer = 0
local swings: { [Player]: number } = {}

local function buildTracers()
	local part = Instance.new("Part")
	part.Name = "HotzoneTracers"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Transparency = 1
	part.Size = Vector3.one
	part.CFrame = CFrame.new()
	part.Parent = workspace
	for index = 1, TRACERS do
		local from, to = Instance.new("Attachment"), Instance.new("Attachment")
		from.Parent = part
		to.Parent = part
		local beam = Instance.new("Beam")
		beam.Attachment0 = from
		beam.Attachment1 = to
		beam.FaceCamera = true
		beam.Color = ColorSequence.new(TRACER_COLOR)
		beam.Transparency = NumberSequence.new(0.9, 0.25)
		beam.LightEmission = 1
		beam.Width0 = 0.04
		beam.Width1 = 0.12
		beam.Enabled = false
		beam.Parent = part
		local light = Instance.new("PointLight")
		light.Color = TRACER_COLOR
		light.Range = 14
		light.Brightness = 4
		light.Enabled = false
		light.Parent = from
		tracers[index] = { beam = beam, from = from, to = to, light = light }
	end
end

local function tracer(from: Vector3, to: Vector3, lit: boolean)
	nextTracer = nextTracer % TRACERS + 1
	local entry = tracers[nextTracer]
	entry.from.Position = from
	entry.to.Position = to
	entry.beam.Enabled = true
	entry.light.Enabled = lit
	task.delay(TRACER_SECONDS, function()
		entry.beam.Enabled = false
		entry.light.Enabled = false
	end)
end

local function play(parent: Instance, id: string, volume: number, pitch: number)
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.Volume = volume
	sound.PlaybackSpeed = pitch * random:NextNumber(0.94, 1.06)
	sound.RollOffMaxDistance = HEARD
	sound.PlayOnRemove = false
	sound.Parent = parent
	sound:Play()
	task.delay(3, function()
		sound:Destroy()
	end)
end

local function show(shot: Types.Shot)
	local shooter = Players:GetPlayerByUserId(shot.shooter)
	local character = shooter and shooter.Character
	local held = character and character:FindFirstChild("HeldWeapon")
	local muzzle = held and held:FindFirstChild("Muzzle", true)
	if not shooter or not muzzle or not muzzle:IsA("Attachment") then
		return -- not streamed in
	end
	local parent = muzzle.Parent :: Instance
	if shot.jam then
		if not Sfx.play("Jam", { at = parent, metres = 12 }) then
			play(parent, JAM_SOUND, 0.6, 0.5)
		end
		return
	end
	local own = if shooter == Players.LocalPlayer then Viewmodel.muzzle() else nil
	local from = own or muzzle.WorldPosition
	local weapon = Weapons.Types[shot.weapon]
	local melee = weapon.class == "Melee"
	if melee then
		swings[shooter] = os.clock()
		if not Sfx.play("Swing", { at = parent, metres = 12 }) then
			play(parent, if shot.hits[1] == "flesh" then HIT_SOUND else SWING_SOUND, 0.5, 0.9)
		end
	else
		local aim = shot.to[1] - from
		if aim.Magnitude > 0.1 then
			Particles.play("Muzzle", from, aim.Unit, 12)
		end
		-- A shot is heard as far as mutants hear it, and a little beyond.
		-- Every gun has its own sound, and another one for every muzzle part it takes. One per class until those files are uploaded.
		local heard: Sfx.Options = { at = parent, metres = shot.noise or weapon.noise }
		local gun = "Shot" .. shot.weapon
		if (shot.muzzle and Sfx.play(gun .. shot.muzzle, heard)) or Sfx.play(gun, heard) or Sfx.play("Shot" .. weapon.class, heard) then
			task.delay(0.45, function()
				if parent.Parent then
					Sfx.play("Casing", { at = parent, metres = 8 })
				end
			end)
		else
			play(parent, SHOT_SOUND, 0.8, PITCH[weapon.class])
		end
	end
	for index, point in shot.to do
		local path = point - from
		if path.Magnitude < 0.1 then
			continue
		end
		if not melee then
			tracer(from, point, index == 1)
		end
		local hit = shot.hits[index]
		if hit == "flesh" then
			Particles.play("Blood", point, -path.Unit, 8)
			if index == 1 then
				Sfx.play("HitFlesh", { at = point, metres = 14 })
			end
		elseif hit == "wall" then
			Particles.play("Wall", point, -path.Unit, 8)
			if index == 1 then
				Sfx.play("HitWall", { at = point, metres = 14 })
			end
		end
	end
end

-- What a character was last drawn with, so that ducking eases in and steps carry on evenly.
type Stance = { low: number, stride: number }
local stances: { [Model]: Stance } = setmetatable({}, { __mode = "k" }) :: any

local function jointsOf(character: Model): ({ [string]: SurvivorPose.Joint }, { [string]: Motor6D })
	local joints, motors = {}, {}
	for _, limb in character:GetChildren() do
		for _, motor in limb:GetChildren() do
			if motor:IsA("Motor6D") then
				joints[motor.Name] = { C0 = motor.C0, C1 = motor.C1 }
				motors[motor.Name] = motor
			end
		end
	end
	-- The server tips the waist to show a lean; that is not part of the rig's shape.
	local rest = motors.Waist and motors.Waist:GetAttribute("Rest")
	local waist = joints.Waist
	if rest and waist then
		waist.C0 = rest :: CFrame
	end
	return joints, motors
end

local LEGS = { Root = true, RightHip = true, LeftHip = true, RightKnee = true, LeftKnee = true, RightAnkle = true, LeftAnkle = true }

-- Other players: both hands on the gun, on one knee when ducked. Runs after the animations of each frame.
local function pose(dt: number)
	for _, player in Players:GetPlayers() do
		local character = player.Character
		if not character or player == Players.LocalPlayer then
			continue -- nobody sees their own body in first person
		end
		local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		if not root or not humanoid or humanoid.Health <= 0 then
			continue
		end
		local stance = stances[character]
		if not stance then
			stance = { low = 0, stride = 0 }
			stances[character] = stance
		end
		local velocity = root.AssemblyLinearVelocity
		local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
		local goal = if character:GetAttribute("Crouch") then 1 else 0
		stance.low = Spring.ease(stance.low, goal, DUCK_RATE, dt)
		if math.abs(stance.low - goal) < 0.005 then
			stance.low = goal
		end
		stance.stride += speed * dt * STRIDE

		local held = character:FindFirstChild("HeldWeapon")
		local rig = if held then Rigs[held:GetAttribute("Weapon") :: string] else nil
		if not rig and stance.low == 0 then
			continue
		end
		local joints, motors = jointsOf(character)
		local hand = character:FindFirstChild("RightHand")
		local palm = hand and hand:GetAttribute("Palm")
		local since = os.clock() - (swings[player] or -10)
		local turns = SurvivorPose.solve({
			joints = joints,
			-- The owner sinks the root part; the hip height seen here stays that of a standing body.
			floor = -(root.Size.Y / 2 + humanoid.HipHeight - Game.CrouchDrop * stance.low),
			low = stance.low,
			speed = speed,
			stride = stance.stride,
			clock = os.clock(),
			hold = if rig then rig.grip else nil,
			left = if rig then rig.left else nil,
			leftAt = if rig then rig.leftAt else nil,
			palm = if typeof(palm) == "Vector3" then palm else Vector3.new(0, -0.3, -0.1),
			swing = if since < SWING_SECONDS then since / SWING_SECONDS else nil,
		})
		for name, turn in turns do
			local motor = motors[name]
			if motor then
				motor.Transform = if LEGS[name] then motor.Transform:Lerp(turn, stance.low) else turn
			end
		end
	end
end

-- Somebody was hit, by anyone or anything. BloodFx draws it.
local function bleed(hit: Types.HitView)
	local player = Players:GetPlayerByUserId(hit.userId)
	local character = player and player.Character
	local module = script.Parent:FindFirstChild("BloodFx")
	if character and module then
		(require :: any)(module).hit(character, hit.point, hit.direction, hit.damage)
	end
end

function WeaponFx.start()
	buildTracers()
	Net.event("HitFx").OnClientEvent:Connect(bleed)
	Net.event("ShotFx").OnClientEvent:Connect(show)
	RunService.PreSimulation:Connect(pose)
	Players.PlayerRemoving:Connect(function(player)
		swings[player] = nil
	end)
end

return WeaponFx
