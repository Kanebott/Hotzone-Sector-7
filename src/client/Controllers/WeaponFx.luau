--!strict
-- What everybody sees of a fight: raised arms, muzzle flash, tracers, impacts and shot sounds.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Particles = require("./Particles")
local Sfx = require("./Sfx")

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
	local from = muzzle.WorldPosition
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
		if Sfx.play("Shot" .. weapon.class, { at = parent, metres = weapon.noise }) then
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

-- Weapons are held along the arm, so the arm has to point forward. Runs after the animations of each frame.
local function poseArms()
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local arm = character and character:FindFirstChild("RightUpperArm")
		local shoulder = arm and arm:FindFirstChild("RightShoulder")
		if character and shoulder and shoulder:IsA("Motor6D") and character:FindFirstChild("HeldWeapon") then
			local angle = 90
			local since = os.clock() - (swings[player] or -10)
			if since < SWING_SECONDS then
				angle = 90 + 80 * math.cos(since / SWING_SECONDS * math.pi) -- from overhead to low
			end
			shoulder.Transform = CFrame.Angles(math.rad(angle), 0, 0)
		end
	end
end

function WeaponFx.start()
	buildTracers()
	Net.event("ShotFx").OnClientEvent:Connect(show)
	RunService.PreSimulation:Connect(poseArms)
	Players.PlayerRemoving:Connect(function(player)
		swings[player] = nil
	end)
end

return WeaponFx
