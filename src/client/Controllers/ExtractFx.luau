--!strict
-- What the others see where somebody leaves the sector. Layers of particles with the textures built into Roblox: a short flash,
-- a body that outlives it, and matter that settles. Each one makes its own parts and takes them away again.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shop = require(ReplicatedStorage.Shared.Config.Shop)
local Sfx = require("./Sfx")

local FOLDER = "rbxasset://textures/particles/"
local GLOW, RING, SMOKE = FOLDER .. "explosion01_implosion_main.dds", FOLDER .. "explosion01_shockwave_main.dds", FOLDER .. "smoke_main.dds"
local STAR, FIRE, VORTEX = FOLDER .. "sparkles_main.dds", FOLDER .. "fire_main.dds", FOLDER .. "forcefield_vortex_main.dds"

local GONE_AFTER = 7 -- seconds: longer than any layer lives

local rgb = Color3.fromRGB

type Keys = { number } -- values, evenly spread over the life of a particle
type Layer = {
	texture: string,
	colors: { Color3 }, -- evenly spread too
	size: Keys,
	alpha: Keys, -- Transparency
	life: { number },
	speed: { number }?,
	spread: number?,
	count: number?, -- a burst of this many ...
	rate: number?, -- ... or this many a second for `seconds`
	seconds: number?,
	after: number?,
	light: number?, -- LightEmission; without it the scene lights the particle
	brightness: number?,
	drag: number?,
	fall: number?, -- negative rises
	spin: number?,
	turn: { number }?, -- Rotation
	squash: number?,
	facing: ("flat" | "along" | "up")?, -- lies on the ground, follows its way, stands upright
	from: ("ring" | "disc" | "ball")?, -- outwards from a ring or a ball, or up from a patch of ground; a point otherwise
	inward: boolean?,
	wide: number?, -- of that shape, in studs
	z: number?,
}

local FACING = {
	flat = Enum.ParticleOrientation.VelocityPerpendicular,
	along = Enum.ParticleOrientation.VelocityParallel,
	up = Enum.ParticleOrientation.FacingCameraWorldUp,
}

local ExtractFx = {}

local random = Random.new()

local function numbers(keys: Keys): NumberSequence
	local points = {}
	for index, value in keys do
		points[index] = NumberSequenceKeypoint.new((index - 1) / (#keys - 1), value)
	end
	return NumberSequence.new(points)
end

local function colors(list: { Color3 }): ColorSequence
	if #list == 1 then
		return ColorSequence.new(list[1])
	end
	local points = {}
	for index, value in list do
		points[index] = ColorSequenceKeypoint.new((index - 1) / (#list - 1), value)
	end
	return ColorSequence.new(points)
end

type Stage = {
	at: Vector3, -- on the ground
	holder: Folder,
	base: Part,
	layer: (Layer, Instance?) -> (),
	light: (color: Color3, brightness: number, range: number, seconds: number, after: number?, parent: Instance?) -> (),
	point: (height: number) -> Attachment,
}

local function part(holder: Instance, size: Vector3, at: CFrame): Part
	local made = Instance.new("Part")
	made.Anchored = true
	made.CanCollide = false
	made.CanQuery = false
	made.CanTouch = false
	made.CastShadow = false
	made.Transparency = 1
	made.Size = size
	made.CFrame = at
	made.Parent = holder
	return made
end

local function stage(position: Vector3): Stage
	local under = workspace:Raycast(position, Vector3.new(0, -9, 0))
	local ground = if under then under.Position + Vector3.new(0, 0.15, 0) else position - Vector3.new(0, 2.9, 0)
	local holder = Instance.new("Folder")
	holder.Name = "ExtractFx"
	holder.Parent = workspace
	local base = part(holder, Vector3.one, CFrame.new(ground))

	local function point(height: number): Attachment
		local attachment = Instance.new("Attachment")
		attachment.Position = Vector3.new(0, height, 0)
		attachment.Parent = base
		return attachment
	end
	local function layer(look: Layer, parent: Instance?)
		local emitter = Instance.new("ParticleEmitter")
		emitter.Enabled = false
		emitter.Texture = look.texture
		emitter.Color = colors(look.colors)
		emitter.Size = numbers(look.size)
		emitter.Transparency = numbers(look.alpha)
		emitter.Lifetime = NumberRange.new(look.life[1], look.life[2] or look.life[1])
		local speed = look.speed or { 0.01 } -- a flat particle needs a direction
		emitter.Speed = NumberRange.new(speed[1], speed[2] or speed[1])
		emitter.SpreadAngle = Vector2.new(look.spread or 0, look.spread or 0)
		local turned = look.turn or { 0, 360 }
		emitter.Rotation = NumberRange.new(turned[1], turned[2] or turned[1])
		emitter.RotSpeed = NumberRange.new(-(look.spin or 0), look.spin or 0)
		emitter.Acceleration = Vector3.new(0, -(look.fall or 0), 0)
		emitter.Drag = look.drag or 0
		emitter.LightEmission = look.light or 0
		emitter.LightInfluence = if look.light then 0 else 1
		emitter.Brightness = look.brightness or 1
		emitter.ZOffset = look.z or 0
		emitter.Squash = NumberSequence.new(look.squash or 0)
		if look.facing then
			emitter.Orientation = FACING[look.facing]
		end
		local on = parent or base
		if look.from then
			local wide = look.wide or 1
			on = part(holder, if look.from == "ball" then Vector3.one * wide else Vector3.new(wide, 0.2, wide), CFrame.new(ground))
			if look.from ~= "disc" then -- a disc is the flat box itself: its particles keep going up
				emitter.Shape = if look.from == "ball" then Enum.ParticleEmitterShape.Sphere else Enum.ParticleEmitterShape.Cylinder
				emitter.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
				emitter.ShapeInOut = if look.inward then Enum.ParticleEmitterShapeInOut.Inward else Enum.ParticleEmitterShapeInOut.Outward
			end
		end
		emitter.Rate = look.rate or 0
		emitter.Parent = on
		local function fire()
			if look.rate then
				emitter.Enabled = true
				task.delay(look.seconds or 1, function()
					emitter.Enabled = false
				end)
			else
				emitter:Emit(look.count or 1)
			end
		end
		-- Even without a delay a frame later: a new emitter must be in the world before it can emit.
		task.delay(look.after or 0, fire)
	end
	local function light(color: Color3, brightness: number, range: number, seconds: number, after: number?, parent: Instance?)
		local lamp = Instance.new("PointLight")
		lamp.Color = color
		lamp.Range = range
		lamp.Brightness = brightness
		lamp.Enabled = false
		lamp.Parent = parent or point(3)
		task.delay(after or 0, function()
			lamp.Enabled = true
			TweenService:Create(lamp, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Brightness = 0 }):Play()
		end)
	end
	return { at = ground, holder = holder, base = base, layer = layer, light = light, point = point }
end

-- Small sheets of paper that the wind takes along.
local function paper(s: Stage, count: number)
	for index = 1, count do
		local angle = 2 * math.pi * (index + random:NextNumber(-0.3, 0.3)) / count
		local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local sheet = part(s.holder, Vector3.new(0.5, 0.02, 0.36), CFrame.new(s.at + out * 2))
		sheet.Material = Enum.Material.SmoothPlastic
		sheet.Color = rgb(206, 200, 182)
		sheet.Transparency = 0
		local seconds = random:NextNumber(1.1, 1.7)
		local top = s.at + out * random:NextNumber(8, 14) + Vector3.new(0, random:NextNumber(2, 6), 0)
		local function spun(): CFrame
			return CFrame.Angles(random:NextNumber(-3, 3), random:NextNumber(-3, 3), random:NextNumber(-3, 3))
		end
		TweenService:Create(sheet, TweenInfo.new(seconds, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { CFrame = CFrame.new(top) * spun() }):Play()
		task.delay(seconds * 0.7, function()
			local down = Vector3.new(top.X, s.at.Y, top.Z) + out * 2
			TweenService:Create(sheet, TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { CFrame = CFrame.new(down) * spun(), Transparency = 1 }):Play()
		end)
	end
end

-- Lightning: beams that jump to new places a few times and are gone.
local function arcs(s: Stage, count: number, reach: number, after: number)
	for _ = 1, count do
		local from, to = s.point(3), s.point(3)
		local beam = Instance.new("Beam")
		beam.Attachment0 = from
		beam.Attachment1 = to
		beam.FaceCamera = true
		beam.Color = ColorSequence.new(rgb(232, 222, 255), rgb(120, 92, 255))
		beam.LightEmission = 1
		beam.LightInfluence = 0
		beam.Brightness = 6
		beam.Segments = 12
		beam.Enabled = false
		beam.Parent = s.base
		task.delay(after, function()
			for jump = 1, 7 do
				local way = Vector3.new(random:NextNumber(-1, 1), random:NextNumber(-0.35, 1), random:NextNumber(-1, 1))
				from.Position = Vector3.new(0, random:NextNumber(1.5, 4.5), 0)
				to.Position = from.Position + way * reach * (0.6 + 0.08 * jump)
				beam.CurveSize0 = random:NextNumber(-5, 5)
				beam.CurveSize1 = random:NextNumber(-5, 5)
				beam.Width0 = 0.5 * (1 - jump / 9)
				beam.Width1 = 0.08
				beam.Transparency = NumberSequence.new(0.1 * jump, 0.4 + 0.08 * jump)
				beam.Enabled = random:NextNumber() < 0.8
				task.wait(0.055)
			end
			beam.Enabled = false
		end)
	end
end

local EFFECTS: { [string]: (Stage) -> () } = {
	FxFlare = function(s)
		local hot, red, dark = rgb(255, 214, 190), rgb(255, 58, 34), rgb(96, 14, 10)
		local mouth, shell = s.point(0.6), s.point(1.5)
		Sfx.play("ShotPistol", { at = s.at, metres = 18, pitch = 0.55 })
		-- It lights up on the ground ...
		s.layer({ texture = STAR, colors = { hot }, size = { 9, 2 }, alpha = { 0, 1 }, life = { 0.12 }, count = 2, light = 1, brightness = 8, z = 2 }, mouth)
		s.layer({ texture = GLOW, colors = { red, dark }, size = { 5, 9, 7 }, alpha = { 0.4, 0.6, 1 }, life = { 0.4, 0.5 }, rate = 14, seconds = 2.2, light = 1, brightness = 2 }, mouth)
		s.layer({ texture = STAR, colors = { hot, red, dark }, size = { 0.45, 0.3, 0 }, alpha = { 0, 0, 1 }, life = { 0.4, 0.9 }, speed = { 12, 26 }, spread = 24, fall = 34, rate = 90, seconds = 2, light = 1, brightness = 5, facing = "along", squash = 1.2, turn = { 90 } }, mouth)
		-- ... red smoke that carries its light ...
		s.layer({ texture = SMOKE, colors = { rgb(255, 92, 60), rgb(172, 40, 32), rgb(84, 34, 32) }, size = { 1.4, 5, 8.5 }, alpha = { 0.25, 0.45, 1 }, life = { 1.8, 2.8 }, speed = { 6, 11 }, spread = 12, drag = 1.2, fall = -2, spin = 40, rate = 26, seconds = 2.2, light = 0.15 }, mouth)
		s.layer({ texture = SMOKE, colors = { rgb(70, 24, 22), rgb(34, 26, 26) }, size = { 1.5, 6, 10 }, alpha = { 0.6, 0.7, 1 }, life = { 2, 3 }, speed = { 4, 8 }, spread = 18, drag = 1.4, fall = -2, spin = 30, rate = 9, seconds = 2, z = -1 }, mouth)
		s.layer({ texture = RING, colors = { rgb(255, 120, 90) }, size = { 1, 13 }, alpha = { 0.5, 1 }, life = { 0.35 }, facing = "flat", light = 0.6 })
		s.light(red, 7, 34, 2.8, 0, mouth)
		-- ... and a second star that climbs into the sky and hangs there.
		s.layer({ texture = SMOKE, colors = { rgb(214, 96, 78), rgb(92, 62, 60) }, size = { 0.5, 1.7, 2.4 }, alpha = { 0.35, 0.6, 1 }, life = { 0.8, 1.2 }, rate = 60, seconds = 0.8 }, shell)
		s.layer({ texture = GLOW, colors = { hot, red }, size = { 2, 0.6 }, alpha = { 0, 1 }, life = { 0.15 }, rate = 60, seconds = 0.85, light = 1, brightness = 6 }, shell)
		TweenService:Create(shell, TweenInfo.new(0.85, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = Vector3.new(3, 46, 2) }):Play()
		s.layer({ texture = STAR, colors = { hot, red }, size = { 26, 6 }, alpha = { 0, 1 }, life = { 0.22 }, count = 2, after = 0.86, light = 1, brightness = 8, z = 2 }, shell)
		s.layer({ texture = GLOW, colors = { red, dark }, size = { 14, 10, 4 }, alpha = { 0.2, 0.5, 1 }, life = { 0.5, 0.7 }, rate = 10, seconds = 2.6, after = 0.88, light = 1, brightness = 3 }, shell)
		s.layer({ texture = STAR, colors = { hot, red, dark }, size = { 0.9, 0.6, 0 }, alpha = { 0, 0.1, 1 }, life = { 0.8, 1.6 }, speed = { 8, 24 }, spread = 180, drag = 1.5, fall = 12, count = 42, after = 0.88, light = 1, brightness = 5 }, shell)
		s.light(red, 9, 60, 3, 0.86, shell)
		task.delay(0.9, function()
			TweenService:Create(shell, TweenInfo.new(3, Enum.EasingStyle.Linear), { Position = Vector3.new(6, 38, 4) }):Play()
		end)
	end,

	FxDust = function(s)
		local pale, dust, grit = rgb(168, 156, 134), rgb(126, 114, 96), rgb(72, 64, 54)
		Sfx.play("BurrowRumble", { at = s.at, metres = 22, pitch = 1.5 })
		-- Four beats of the rotor, each a ring that runs along the ground and slows down.
		for beat = 0, 3 do
			local after, weak = beat * 0.19, 1 - 0.16 * beat
			s.layer({ texture = RING, colors = { pale }, size = { 3, 26 * weak, 30 * weak }, alpha = { 0.45, 0.75, 1 }, life = { 0.42 }, facing = "flat", after = after })
			s.layer({ texture = SMOKE, colors = { pale, dust, grit }, size = { 1.4, 5 * weak, 8 * weak }, alpha = { 0.35, 0.55, 1 }, life = { 0.9, 1.7 }, speed = { 26 * weak, 40 * weak }, drag = 3.2, fall = -1.2, spin = 70, spread = 6, from = "ring", wide = 5, count = 30, after = after })
		end
		s.layer({ texture = SMOKE, colors = { grit }, size = { 0.3, 0.2 }, alpha = { 0, 0.1, 1 }, life = { 0.6, 1.1 }, speed = { 30, 55 }, drag = 2.4, fall = 24, spread = 16, from = "ring", wide = 4, rate = 130, seconds = 0.7 })
		-- Air drawn into streaks, and what is left hanging.
		s.layer({ texture = STAR, colors = { rgb(214, 206, 190) }, size = { 1.6, 0.4 }, alpha = { 0.5, 1 }, life = { 0.16, 0.3 }, speed = { 60, 95 }, drag = 3, facing = "along", turn = { 90 }, squash = 2.4, from = "ring", wide = 4, rate = 80, seconds = 0.7, light = 0.2 })
		s.layer({ texture = SMOKE, colors = { pale, dust }, size = { 4, 11, 14 }, alpha = { 1, 0.72, 1 }, life = { 2.2, 3.4 }, speed = { 1, 4 }, drag = 1, fall = -0.6, spin = 25, spread = 80, from = "disc", wide = 14, count = 18, after = 0.45 })
		paper(s, 12)
	end,

	FxGlow = function(s)
		local pale, green, deep = rgb(222, 255, 190), rgb(104, 240, 74), rgb(18, 82, 30)
		Sfx.play("Spark", { at = s.at, metres = 12, pitch = 0.5, volume = 0.7 })
		-- A pool of light under the feet, then everything rises out of it.
		s.layer({ texture = GLOW, colors = { green, deep }, size = { 2, 14, 11 }, alpha = { 0.3, 0.45, 1 }, life = { 2.4 }, count = 2, facing = "flat", light = 1, brightness = 2 })
		s.layer({ texture = VORTEX, colors = { pale, green }, size = { 13, 9, 5 }, alpha = { 1, 0.15, 1 }, life = { 1.4, 1.8 }, count = 3, spin = 90, facing = "flat", light = 1, brightness = 3, after = 0.1 })
		s.layer({ texture = RING, colors = { green }, size = { 2, 15 }, alpha = { 0.2, 1 }, life = { 0.5 }, facing = "flat", light = 1, brightness = 2, after = 0.05 })
		s.layer({ texture = FIRE, colors = { pale, green, deep }, size = { 2.6, 3.4, 1.2 }, alpha = { 0.55, 0.6, 1 }, life = { 0.6, 1.1 }, speed = { 7, 13 }, facing = "up", turn = { -8, 8 }, from = "disc", wide = 4, rate = 34, seconds = 1.5, light = 0.9, brightness = 1.6 })
		s.layer({ texture = GLOW, colors = { pale, green, deep }, size = { 0.15, 0.5, 0.32, 0 }, alpha = { 0, 0, 0.1, 1 }, life = { 1.4, 2.8 }, speed = { 3, 10 }, spread = 14, drag = 0.4, fall = -1.5, from = "disc", wide = 7, rate = 60, seconds = 1.9, light = 1, brightness = 5 })
		s.layer({ texture = STAR, colors = { pale, green }, size = { 0, 0.8, 0 }, alpha = { 0, 0, 1 }, life = { 0.3, 0.6 }, speed = { 5, 12 }, spread = 10, from = "disc", wide = 5, rate = 24, seconds = 1.8, light = 1, brightness = 6 })
		s.layer({ texture = SMOKE, colors = { rgb(46, 96, 44), rgb(22, 38, 24) }, size = { 2, 5, 7 }, alpha = { 0.8, 0.72, 1 }, life = { 1.8, 2.6 }, speed = { 2, 5 }, spread = 30, spin = 30, from = "disc", wide = 5, count = 12, z = -1.5 })
		s.light(green, 5, 24, 2.6)
	end,

	FxAnomaly = function(s)
		local white, violet, deep = rgb(236, 230, 255), rgb(132, 104, 255), rgb(38, 18, 92)
		local heart = s.point(3)
		local HIT = 0.42
		Sfx.play("Spark", { at = s.at, metres = 24, pitch = 0.85, volume = 1.3 })
		-- Everything is drawn in ...
		s.layer({ texture = GLOW, colors = { violet, white }, size = { 0.7, 0.2 }, alpha = { 0.6, 0 }, life = { 0.26, 0.36 }, speed = { 18, 26 }, inward = true, from = "ball", wide = 15, rate = 260, seconds = 0.2, light = 1, brightness = 5, facing = "along", squash = 1.5, turn = { 90 } })
		s.layer({ texture = VORTEX, colors = { violet, white }, size = { 14, 0 }, alpha = { 0.5, 0 }, life = { 0.2 }, count = 1, light = 1, brightness = 4 }, heart)
		s.layer({ texture = VORTEX, colors = { violet, white }, size = { 11, 0 }, alpha = { 0.4, 0 }, life = { 0.2 }, count = 1, after = 0.2, light = 1, brightness = 5 }, heart)
		s.layer({ texture = GLOW, colors = { deep, violet }, size = { 0.5, 4.5 }, alpha = { 0.6, 0 }, life = { HIT }, light = 1, brightness = 3 }, heart)
		-- ... and thrown out again. A dark copy behind the light keeps its edge.
		s.layer({ texture = STAR, colors = { white }, size = { 24, 5 }, alpha = { 0, 1 }, life = { 0.12 }, count = 2, after = HIT, light = 1, brightness = 10, z = 3 }, heart)
		s.layer({ texture = GLOW, colors = { white, violet, deep }, size = { 5, 13, 9 }, alpha = { 0.1, 0.4, 1 }, life = { 0.35 }, count = 2, after = HIT, light = 1, brightness = 4, z = 1 }, heart)
		s.layer({ texture = SMOKE, colors = { rgb(12, 8, 24) }, size = { 3, 11, 13 }, alpha = { 0.2, 0.5, 1 }, life = { 0.5, 0.9 }, speed = { 5, 12 }, spread = 180, drag = 4, spin = 90, count = 10, after = HIT + 0.02, z = -1.5 }, heart)
		s.layer({ texture = RING, colors = { white, violet }, size = { 2, 24, 30 }, alpha = { 0, 0.55, 1 }, life = { 0.38 }, count = 2, after = HIT + 0.03, facing = "flat", light = 1, brightness = 4 })
		s.layer({ texture = RING, colors = { violet, deep }, size = { 1, 17, 20 }, alpha = { 0.1, 0.6, 1 }, life = { 0.42 }, after = HIT + 0.06, light = 1, brightness = 3 }, heart)
		s.layer({ texture = STAR, colors = { white, violet, deep }, size = { 0.9, 0.5, 0 }, alpha = { 0, 0, 1 }, life = { 0.35, 0.8 }, speed = { 35, 75 }, spread = 180, drag = 4, fall = 18, count = 60, after = HIT + 0.02, facing = "along", turn = { 90 }, squash = 1.6, light = 1, brightness = 6 }, heart)
		s.layer({ texture = GLOW, colors = { violet, deep }, size = { 0.35, 0.2, 0 }, alpha = { 0, 0.1, 1 }, life = { 0.9, 1.9 }, speed = { 2, 7 }, spread = 180, drag = 1, fall = -2, count = 34, after = HIT + 0.1, light = 1, brightness = 5 }, heart)
		s.layer({ texture = SMOKE, colors = { rgb(92, 78, 140), rgb(40, 36, 58) }, size = { 3, 8, 11 }, alpha = { 0.7, 0.7, 1 }, life = { 1.2, 2.2 }, speed = { 2, 6 }, spread = 70, drag = 1.5, spin = 30, count = 12, after = HIT + 0.12, from = "disc", wide = 6 })
		arcs(s, 7, 11, HIT)
		s.light(violet, 9, 40, 1.1, HIT, heart)
	end,

	FxWhiteout = function(s)
		local white, blue, shade = rgb(246, 250, 255), rgb(186, 214, 236), rgb(140, 160, 182)
		local heart = s.point(2.5)
		Sfx.play("Exhale", { at = s.at, metres = 20, pitch = 0.42, volume = 1.4 })
		-- A breath of cold drawn together, then the burst.
		s.layer({ texture = STAR, colors = { white }, size = { 0.5, 0.15 }, alpha = { 0.5, 0 }, life = { 0.2, 0.28 }, speed = { 16, 24 }, inward = true, from = "ball", wide = 11, rate = 200, seconds = 0.12, light = 0.6, brightness = 2 })
		s.layer({ texture = GLOW, colors = { white, blue }, size = { 15, 6 }, alpha = { 0.15, 1 }, life = { 0.16 }, count = 1, after = 0.26, light = 0.8, brightness = 3, z = 2 }, heart)
		s.layer({ texture = RING, colors = { white, blue }, size = { 2, 21, 26 }, alpha = { 0.1, 0.6, 1 }, life = { 0.45 }, after = 0.28, facing = "flat", light = 0.5 })
		s.layer({ texture = SMOKE, colors = { white, blue, shade }, size = { 2.5, 8, 11 }, alpha = { 0.05, 0.3, 1 }, life = { 1, 1.8 }, speed = { 16, 34 }, spread = 180, drag = 4.5, fall = 1.5, spin = 60, count = 34, after = 0.27, light = 0.1 }, heart)
		s.layer({ texture = SMOKE, colors = { shade, rgb(104, 122, 142) }, size = { 3, 9, 12 }, alpha = { 0.4, 0.6, 1 }, life = { 1.2, 2 }, speed = { 10, 20 }, spread = 180, drag = 4, spin = 40, count = 10, after = 0.29, z = -2 }, heart)
		s.layer({ texture = SMOKE, colors = { white, blue }, size = { 1.6, 5, 7 }, alpha = { 0.2, 0.5, 1 }, life = { 0.9, 1.5 }, speed = { 22, 32 }, drag = 3.4, spin = 50, from = "ring", wide = 4, count = 26, after = 0.3 })
		-- Clumps fall back at once, flakes take their time.
		s.layer({ texture = SMOKE, colors = { white }, size = { 0.55, 0.3 }, alpha = { 0, 0, 1 }, life = { 0.8, 1.3 }, speed = { 18, 34 }, spread = 65, fall = 46, count = 36, after = 0.28 }, heart)
		s.layer({ texture = STAR, colors = { white, blue }, size = { 0.35, 0.3, 0.2 }, alpha = { 0, 0.1, 1 }, life = { 2, 3.6 }, speed = { 8, 22 }, spread = 75, drag = 3, fall = 2.6, spin = 120, count = 90, after = 0.3, light = 0.4, brightness = 2 }, heart)
		s.layer({ texture = GLOW, colors = { white, blue }, size = { 4, 15, 15 }, alpha = { 0.5, 0.55, 1 }, life = { 3.4 }, count = 1, after = 0.3, facing = "flat", light = 0.1 }) -- frost on the ground
		s.light(blue, 4, 30, 0.9, 0.26, heart)
	end,
}

function ExtractFx.play(effectKey: string, position: Vector3)
	local thing = Shop.Cosmetics[effectKey]
	local effect = EFFECTS[effectKey]
	if not effect or not thing or thing.kind ~= "effect" then
		return
	end
	local s = stage(position)
	effect(s)
	task.delay(GONE_AFTER, function()
		s.holder:Destroy()
	end)
end

return ExtractFx
