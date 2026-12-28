--!strict
-- Client-only screen and world effects: radiation blur, zone haze, gravity pull, damage and anomalies.
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Anomalies = require(ReplicatedStorage.Shared.Config.Anomalies)
local Zones = require(ReplicatedStorage.Shared.Config.Zones)
local Types = require(ReplicatedStorage.Shared.Types)
local Components = require("../UI/Components")
local Theme = require("../UI/Theme")
local State = require("./State")

local FADE = TweenInfo.new(1.5)
local SHAKE_SECONDS = 0.35
local DUST = Color3.fromRGB(150, 130, 80)
-- How strongly each zone hazes: share of the full "30% less visibility".
local HAZE: { [string]: number } = { Yellow = 0.4, Red = 1 }

local Effects = {}

local random = Random.new()
local blur: BlurEffect
local grade: ColorCorrectionEffect
local vignette: { Frame } = {}
local shake = 0
local lastHealth: State.Health?
local anomalies: { [number]: BasePart } = {}
local zone = "Green"

-- The values the map set, so they can be put back.
local saved: { target: Instance, values: { [string]: any } }?

local function restore(instant: boolean)
	if not saved then
		return
	end
	if instant then
		for property, value in saved.values do
			(saved.target :: any)[property] = value
		end
		saved = nil
	else
		TweenService:Create(saved.target, FADE, saved.values):Play()
	end
end

local function haze(level: string)
	local strength = HAZE[level]
	TweenService:Create(grade, FADE, {
		Saturation = -0.35 * (strength or 0),
		TintColor = Color3.new(1, 1, 1):Lerp(DUST, 0.35 * (strength or 0)),
	}):Play()
	if not strength then
		restore(false)
		return
	end

	local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
	local target: Instance = atmosphere or Lighting
	if not saved or saved.target ~= target then
		restore(true)
		local properties: { string } = if atmosphere then { "Density", "Haze", "Color" } else { "FogEnd", "FogColor" }
		local values = {}
		for _, property in properties do
			values[property] = (target :: any)[property]
		end
		saved = { target = target, values = values }
	end

	local values = (saved :: any).values
	local goal: { [string]: any }
	if atmosphere then
		local density: number = values.Density
		goal = {
			Density = density + (math.max(density * 1.43, density + 0.12) - density) * strength,
			Haze = values.Haze + 2 * strength,
			Color = (values.Color :: Color3):Lerp(DUST, 0.5 * strength),
		}
	else
		goal = {
			FogEnd = math.min(values.FogEnd, 1200) * (1 - 0.3 * strength),
			FogColor = (values.FogColor :: Color3):Lerp(DUST, 0.5 * strength),
		}
	end
	TweenService:Create(target, FADE, goal):Play()
end

local function showAnomaly(view: Types.AnomalyView)
	local kind = Anomalies.Types[view.type]
	if not kind then
		return
	end
	local old = anomalies[view.id]
	if old then
		old:Destroy()
	end

	local ball = Instance.new("Part")
	ball.Name = "AnomalyEffect"
	ball.Shape = Enum.PartType.Ball
	ball.Material = Enum.Material.ForceField
	ball.Color = kind.color
	ball.Size = Vector3.one * view.radius * 2
	ball.Position = view.position
	ball.Transparency = if view.triggered then 0 else 0.5
	ball.Anchored = true
	ball.CanCollide = false
	ball.CanTouch = false
	ball.CanQuery = false
	ball.CastShadow = false

	local sparks = Instance.new("ParticleEmitter")
	sparks.Shape = Enum.ParticleEmitterShape.Sphere
	sparks.Color = ColorSequence.new(kind.color)
	sparks.Size = NumberSequence.new(0.8, 0)
	sparks.Lifetime = NumberRange.new(0.6, 1.2)
	sparks.Speed = NumberRange.new(0.5, 2)
	sparks.Rate = if view.triggered then 80 else 30
	sparks.LightEmission = 0.8
	sparks.Parent = ball

	ball.Parent = workspace
	anomalies[view.id] = ball
	Debris:AddItem(ball, view.seconds)
end

local function hurt(amount: number)
	shake = SHAKE_SECONDS
	local opacity = math.clamp(0.35 + amount / 60, 0.35, 0.85)
	for _, edge in vignette do
		edge.BackgroundTransparency = 1 - opacity
		TweenService:Create(edge, TweenInfo.new(0.7), { BackgroundTransparency = 1 }):Play()
	end
end

local function buildVignette()
	local _, gui = Components.screen("HotzoneVignette", 1, Enum.ScreenInsets.None)
	local edges = {
		{ size = UDim2.fromScale(1, 0.25), position = UDim2.new(), rotation = 90 },
		{ size = UDim2.fromScale(1, 0.25), position = UDim2.fromScale(0, 0.75), rotation = -90 },
		{ size = UDim2.fromScale(0.18, 1), position = UDim2.new(), rotation = 0 },
		{ size = UDim2.fromScale(0.18, 1), position = UDim2.fromScale(0.82, 0), rotation = 180 },
	}
	for _, edge in edges do
		local frame = Components.frame(gui, edge.size, edge.position)
		frame.BackgroundColor3 = Theme.Red
		local gradient = Instance.new("UIGradient")
		gradient.Rotation = edge.rotation
		gradient.Transparency = NumberSequence.new(0, 1)
		gradient.Parent = frame
		table.insert(vignette, frame)
	end
end

function Effects.start()
	blur = Instance.new("BlurEffect")
	blur.Name = "HotzoneBlur"
	blur.Size = 0
	blur.Parent = Lighting
	grade = Instance.new("ColorCorrectionEffect")
	grade.Name = "HotzoneGrade"
	grade.Parent = Lighting
	buildVignette()

	State.changed("vitals", function(vitals: Types.Vitals?)
		local level = if vitals then vitals.zone else "Green"
		if level ~= zone then
			zone = level
			haze(level)
		end
		local rad = if vitals then vitals.rad else 0
		local over = math.clamp((rad - Zones.BlurAt) / (Zones.LethalAt - Zones.BlurAt), 0, 1)
		local size = if rad >= Zones.BlurAt then 2 + 10 * over else 0
		TweenService:Create(blur, TweenInfo.new(0.25), { Size = size }):Play()
	end)

	State.changed("health", function(health: State.Health)
		local before = lastHealth
		lastHealth = health
		if State.run and before and before.humanoid == health.humanoid and health.health < before.health - 0.5 then
			hurt(before.health - health.health)
		end
	end)

	State.changed("anomaly", showAnomaly)
	State.changed("rumble", function(seconds: number)
		shake = math.max(shake, seconds)
	end)

	State.changed("run", function(run: Types.RunView?)
		if run then
			return
		end
		zone = "Green"
		haze(zone)
		restore(true)
		blur.Size = 0
		shake = 0
		for _, ball in anomalies do
			ball:Destroy()
		end
		table.clear(anomalies)
	end)
end

function Effects.update(dt: number)
	local health = State.health
	if health then
		if shake > 0 then
			shake = math.max(0, shake - dt)
			local reach = 0.6 * shake / SHAKE_SECONDS
			health.humanoid.CameraOffset =
				Vector3.new(random:NextNumber(-reach, reach), random:NextNumber(-reach, reach), 0)
		elseif health.humanoid.CameraOffset ~= Vector3.zero then
			health.humanoid.CameraOffset = Vector3.zero
		end
	end

	local vitals = State.vitals
	local root = State.root()
	local pull = vitals and vitals.pull
	if pull and root and health and health.health > 0 then
		-- Applied as displacement: the Humanoid's own controller cancels velocity set on the root.
		root.CFrame += Vector3.new(pull.X, 0, pull.Z) * dt
	end
end

return Effects
