--!strict
-- The burning fire pit of the lobby: flames, embers, smoke and a flickering light on its sound marker.
-- Textures are the ones built into Roblox, so nothing needs an upload.
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"

local DROP = 1.45 -- studs from the marker down to the crossing of the logs
local GLOW = 2.6
local REACH = 24

local rgb = Color3.fromRGB
local key = NumberSequenceKeypoint.new
local tone = ColorSequenceKeypoint.new

type Layer = {
	texture: string,
	colors: { ColorSequenceKeypoint },
	size: { NumberSequenceKeypoint },
	alpha: { NumberSequenceKeypoint },
	life: NumberRange,
	speed: NumberRange,
	rate: number,
	area: Vector3, -- of the box the particles start in
	spread: number,
	rise: number,
	drag: number?,
	spin: number?,
	light: number,
	brightness: number,
}

-- Fast white-hot heart, slower orange tongues round it, embers that sail off, a thin smoke that starts above the flames.
local LAYERS: { [string]: Layer } = {
	Heart = {
		texture = FIRE,
		colors = { tone(0, rgb(255, 226, 150)), tone(0.35, rgb(255, 178, 62)), tone(1, rgb(255, 112, 26)) },
		size = { key(0, 0.9, 0.2), key(0.25, 1.35, 0.25), key(1, 0.15) },
		alpha = { key(0, 0.7), key(0.12, 0.15), key(0.6, 0.35), key(1, 1) },
		life = NumberRange.new(0.35, 0.6),
		speed = NumberRange.new(2, 3.6),
		rate = 15,
		area = Vector3.new(0.9, 0.2, 0.9),
		spread = 8,
		rise = 3,
		light = 1,
		brightness = 1.2,
	},
	Tongues = {
		texture = FIRE,
		colors = { tone(0, rgb(255, 170, 62)), tone(0.45, rgb(255, 104, 24)), tone(1, rgb(150, 30, 10)) },
		size = { key(0, 1.1, 0.2), key(0.3, 1.9, 0.4), key(1, 0.2) },
		alpha = { key(0, 0.8), key(0.15, 0.3), key(0.55, 0.5), key(1, 1) },
		life = NumberRange.new(0.5, 0.95),
		speed = NumberRange.new(2, 3.8),
		rate = 32,
		area = Vector3.new(1.7, 0.2, 1.7),
		spread = 13,
		rise = 1.5,
		light = 0.9,
		brightness = 1.6,
	},
	Embers = {
		texture = SPARK,
		colors = { tone(0, rgb(255, 214, 130)), tone(1, rgb(255, 84, 20)) },
		size = { key(0, 0.13, 0.04), key(1, 0) },
		alpha = { key(0, 0), key(0.7, 0.1), key(1, 1) },
		life = NumberRange.new(1.2, 2.6),
		speed = NumberRange.new(3, 6.5),
		rate = 7,
		area = Vector3.new(1.4, 0.2, 1.4),
		spread = 24,
		rise = 1.2,
		drag = 0.8,
		light = 1,
		brightness = 4,
	},
	Smoke = {
		texture = SMOKE,
		colors = { tone(0, rgb(74, 66, 60)), tone(1, rgb(122, 118, 114)) },
		size = { key(0, 0.8), key(1, 4.2, 0.6) },
		alpha = { key(0, 1), key(0.2, 0.86), key(1, 1) },
		life = NumberRange.new(2.4, 4),
		speed = NumberRange.new(2.6, 3.8),
		rate = 5,
		area = Vector3.new(0.8, 0.2, 0.8),
		spread = 9,
		rise = 0.4,
		light = 0,
		brightness = 1,
	},
}

local Fire = {}

local lights: { PointLight } = {}

local function emitter(name: string, layer: Layer, parent: Instance)
	local made = Instance.new("ParticleEmitter")
	made.Name = name
	made.Texture = layer.texture
	made.Color = ColorSequence.new(layer.colors)
	made.Size = NumberSequence.new(layer.size)
	made.Transparency = NumberSequence.new(layer.alpha)
	made.Lifetime = layer.life
	made.Speed = layer.speed
	made.Rate = layer.rate
	made.EmissionDirection = Enum.NormalId.Top
	made.SpreadAngle = Vector2.new(layer.spread, layer.spread)
	made.Acceleration = Vector3.new(0, layer.rise, 0)
	made.Drag = layer.drag or 0
	made.Rotation = NumberRange.new(-20, 20)
	made.RotSpeed = NumberRange.new(-40, 40)
	made.LightEmission = layer.light
	made.LightInfluence = 1 - layer.light
	made.Brightness = layer.brightness
	made.Parent = parent
end

-- `marker` is the invisible part above the logs that also carries the crackling.
function Fire.light(marker: BasePart)
	for name, layer in LAYERS do
		local bed = Instance.new("Part")
		bed.Name = `Fire{name}`
		bed.Anchored = true
		bed.CanCollide = false
		bed.CanQuery = false
		bed.CanTouch = false
		bed.CastShadow = false
		bed.Transparency = 1
		bed.Size = layer.area
		bed.CFrame = CFrame.new(marker.Position - Vector3.new(0, if name == "Smoke" then DROP - 2.2 else DROP, 0))
		bed.Parent = marker
		emitter(name, layer, bed)
	end
	local light = Instance.new("PointLight")
	light.Name = "FireLight"
	light.Color = rgb(255, 146, 62)
	light.Brightness = GLOW
	light.Range = REACH
	light.Shadows = true
	light.Parent = marker
	table.insert(lights, light)
end

-- Two slow waves and one quick one, so the flicker never repeats visibly.
function Fire.flicker(now: number)
	for _, light in lights do
		local wave = math.noise(now * 2.1, 3.7) * 0.5 + math.noise(now * 7.3, 9.1) * 0.35
		light.Brightness = GLOW * (1 + wave)
		light.Range = REACH + wave * 3
	end
end

return Fire
