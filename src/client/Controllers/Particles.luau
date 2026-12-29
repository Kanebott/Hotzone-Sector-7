--!strict
-- One-shot particle bursts from a small pool. Textures are the ones built into Roblox, so nothing needs an upload.
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"

local rgb = Color3.fromRGB

type Layer = {
	texture: string,
	colors: { Color3 },
	size: { number }, -- from, to
	life: { number }, -- min, max
	speed: { number },
	spread: number,
	fall: number?,
	drag: number?,
	light: number?, -- LightEmission; matter is lit by the scene, energy is not
	brightness: number?,
	alpha: number?,
	share: number, -- of the requested count
}

-- Energy is bright and gone within a tenth of a second; matter is dull, slower and falls.
local EFFECTS: { [string]: { Layer } } = {
	Muzzle = {
		{ texture = FIRE, colors = { rgb(255, 236, 190), rgb(255, 130, 40) }, size = { 0.9, 0.2 }, life = { 0.04, 0.07 }, speed = { 6, 14 }, spread = 14, light = 1, brightness = 6, share = 0.5 },
		{ texture = SPARK, colors = { rgb(255, 214, 140) }, size = { 0.16, 0 }, life = { 0.06, 0.14 }, speed = { 25, 45 }, spread = 22, light = 1, brightness = 4, share = 0.3 },
		{ texture = SMOKE, colors = { rgb(150, 142, 130) }, size = { 0.3, 1.5 }, life = { 0.35, 0.6 }, speed = { 3, 6 }, spread = 10, drag = 4, alpha = 0.75, share = 0.2 },
	},
	Wall = {
		{ texture = SMOKE, colors = { rgb(168, 158, 142), rgb(110, 104, 96) }, size = { 0.3, 1.6 }, life = { 0.3, 0.6 }, speed = { 5, 11 }, spread = 28, drag = 6, alpha = 0.45, share = 0.5 },
		{ texture = SPARK, colors = { rgb(255, 200, 120), rgb(255, 110, 30) }, size = { 0.14, 0 }, life = { 0.1, 0.25 }, speed = { 14, 30 }, spread = 50, fall = 60, light = 1, brightness = 4, share = 0.5 },
	},
	Blood = {
		{ texture = SMOKE, colors = { rgb(104, 16, 14), rgb(48, 8, 8) }, size = { 0.25, 0.9 }, life = { 0.2, 0.4 }, speed = { 4, 10 }, spread = 30, drag = 5, alpha = 0.35, share = 0.6 },
		{ texture = SPARK, colors = { rgb(92, 10, 10) }, size = { 0.16, 0.05 }, life = { 0.3, 0.5 }, speed = { 8, 16 }, spread = 40, fall = 50, share = 0.4 },
	},
	Dirt = {
		{ texture = SMOKE, colors = { rgb(112, 92, 70), rgb(66, 56, 46) }, size = { 1.2, 5 }, life = { 0.6, 1.2 }, speed = { 6, 16 }, spread = 40, drag = 3, alpha = 0.35, share = 0.7 },
		{ texture = SMOKE, colors = { rgb(52, 42, 34) }, size = { 0.5, 0.3 }, life = { 0.5, 0.9 }, speed = { 16, 28 }, spread = 32, fall = 60, alpha = 0, share = 0.3 },
	},
	-- Kicked up by feet and landings.
	Dust = {
		{ texture = SMOKE, colors = { rgb(142, 130, 112), rgb(92, 84, 74) }, size = { 0.8, 3.4 }, life = { 0.45, 0.9 }, speed = { 4, 10 }, spread = 62, drag = 5, alpha = 0.55, share = 0.75 },
		{ texture = SMOKE, colors = { rgb(60, 52, 44) }, size = { 0.22, 0.12 }, life = { 0.35, 0.6 }, speed = { 12, 20 }, spread = 48, fall = 55, alpha = 0, share = 0.25 },
	},
	-- The air of a scream: a pale veil that is gone at once, and the dust it shakes loose.
	Echo = {
		{ texture = SMOKE, colors = { rgb(196, 202, 206), rgb(120, 126, 132) }, size = { 1.4, 4.6 }, life = { 0.22, 0.4 }, speed = { 7, 13 }, spread = 20, drag = 2, alpha = 0.72, share = 0.7 },
		{ texture = SMOKE, colors = { rgb(120, 110, 96) }, size = { 0.16, 0.1 }, life = { 0.4, 0.8 }, speed = { 3, 9 }, spread = 60, fall = 30, alpha = 0.1, share = 0.3 },
	},
	Spit = {
		{ texture = SPARK, colors = { rgb(120, 24, 20), rgb(60, 10, 10) }, size = { 0.18, 0.06 }, life = { 0.3, 0.55 }, speed = { 10, 22 }, spread = 24, fall = 45, share = 0.6 },
		{ texture = SMOKE, colors = { rgb(176, 168, 160) }, size = { 0.4, 1.8 }, life = { 0.25, 0.5 }, speed = { 8, 14 }, spread = 16, drag = 4, alpha = 0.7, share = 0.4 },
	},
}

local MAX_LIFE = 1.5
local POOL = 64 -- a shockwave alone uses about 50

type Emitters = { attachment: Attachment, emitters: { ParticleEmitter } }

local Particles = {}

local ready: { [string]: { Emitters } } = {}
local anchor: BasePart?

local function holder(): BasePart
	if not anchor or not anchor.Parent then
		local part = Instance.new("Part")
		part.Name = "HotzoneParticles"
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.Transparency = 1
		part.Size = Vector3.one
		part.CFrame = CFrame.new()
		part.Parent = workspace
		anchor = part
	end
	return anchor :: BasePart
end

local function sequence(colors: { Color3 }): ColorSequence
	return ColorSequence.new(colors[1], colors[2] or colors[1])
end

local function make(name: string): Emitters
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	local emitters = {}
	for _, layer in EFFECTS[name] do
		local emitter = Instance.new("ParticleEmitter")
		emitter.Enabled = false
		emitter.Texture = layer.texture
		emitter.Color = sequence(layer.colors)
		emitter.Size = NumberSequence.new(layer.size[1], layer.size[2])
		emitter.Transparency = NumberSequence.new(layer.alpha or 0, 1)
		emitter.Lifetime = NumberRange.new(layer.life[1], layer.life[2])
		emitter.Speed = NumberRange.new(layer.speed[1], layer.speed[2])
		emitter.SpreadAngle = Vector2.new(layer.spread, layer.spread)
		emitter.Rotation = NumberRange.new(0, 360)
		emitter.RotSpeed = NumberRange.new(-60, 60)
		emitter.Acceleration = Vector3.new(0, -(layer.fall or 0), 0)
		emitter.Drag = layer.drag or 0
		emitter.LightEmission = layer.light or 0
		emitter.LightInfluence = if layer.light then 0 else 1
		emitter.Brightness = layer.brightness or 1
		emitter.Parent = attachment
		table.insert(emitters, emitter)
	end
	attachment.Parent = holder()
	return { attachment = attachment, emitters = emitters }
end

-- Emits about `count` particles at a point, away from the surface along `normal`.
function Particles.play(name: string, position: Vector3, normal: Vector3, count: number)
	local pool = ready[name] or {}
	ready[name] = pool
	local set = table.remove(pool) or make(name)
	-- Emitters point along the attachment's Y axis.
	local side = if math.abs(normal.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis
	set.attachment.CFrame = CFrame.fromMatrix(position, normal:Cross(side).Unit, normal)
	for index, layer in EFFECTS[name] do
		set.emitters[index]:Emit(math.max(1, math.round(count * layer.share)))
	end
	task.delay(MAX_LIFE, function()
		if #pool < POOL then
			table.insert(pool, set)
		else
			set.attachment:Destroy()
		end
	end)
end

return Particles
