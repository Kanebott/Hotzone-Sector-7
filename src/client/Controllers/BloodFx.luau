--!strict
-- Blood on a survivor who was hit, for everybody who sees them: a splash and a fine spray at the wound, drops that fly
-- off, a short trail of drips and a few spots on the ground. Small on purpose: it says "that one is hurt", no more.
-- The pictures are drawn by assets/source/blood/textures.py. Until they have an id, built-in ones stand in.
local Players = game:GetService("Players")

local IDS = {
	Splash = 70442755244477, -- HZ_BloodSplash.png, 4 x 4 frames
	Mist = 98749079783040, -- HZ_BloodMist.png, 4 x 4 frames
	Drop = 103670403503319, -- HZ_BloodDrop.png
	Spot = 87645246626271, -- HZ_BloodSpot.png
}
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

local FULL_DAMAGE = 70 -- a hit this hard shows the whole effect
local LEAST = 0.4 -- and the lightest one this much of it
local SEEN = 220 -- studs; farther away nobody can make it out
local MAX_LIFE = 7
local POOL = 16
local SPOT_PAUSE = 0.25 -- seconds between spots of one person, for fast guns
local DRIP_RATE = 7

local FRESH = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(150, 14, 12)),
	ColorSequenceKeypoint.new(0.5, Color3.fromRGB(104, 9, 9)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(46, 5, 5)),
})
local DRY = ColorSequence.new(Color3.fromRGB(96, 9, 9), Color3.fromRGB(38, 8, 6))

type Set = { attachment: Attachment, splash: ParticleEmitter, mist: ParticleEmitter, drops: ParticleEmitter, spot: ParticleEmitter }
type Wound = { emitter: ParticleEmitter, stopAt: number, spotAt: number }

local BloodFx = {}

local pool: { Set } = {}
local wounds: { [Model]: Wound } = {}
local anchor: BasePart?

local function holder(): BasePart
	local old = anchor
	if old and old.Parent then
		return old
	end
	local part = Instance.new("Part")
	part.Name = "HotzoneBlood"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Transparency = 1
	part.Size = Vector3.one
	part.CFrame = CFrame.new()
	part.Parent = workspace
	anchor = part
	return part
end

-- Blood is matter: lit by the scene, never glowing, so it stays dark at night.
local function emitter(name: string, id: number, frames: boolean, parent: Instance): ParticleEmitter
	local new = Instance.new("ParticleEmitter")
	new.Name = name
	new.Enabled = false
	new.Texture = if id == 0 then SMOKE else "rbxassetid://" .. id
	new.LightEmission = 0
	new.LightInfluence = 1
	new.Color = FRESH
	if frames and id ~= 0 then
		new.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		new.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	end
	new.Parent = parent
	return new
end

local function flying(name: string, parent: Instance): ParticleEmitter
	local drops = emitter(name, IDS.Drop, false, parent)
	drops.Orientation = Enum.ParticleOrientation.VelocityParallel
	drops.Rotation = NumberRange.new(-90) -- the head of the drop leads
	drops.Acceleration = Vector3.new(0, -48, 0)
	drops.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.8, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	return drops
end

local function make(): Set
	local attachment = Instance.new("Attachment")
	attachment.Name = "Blood"

	local splash = emitter("Splash", IDS.Splash, true, attachment)
	splash.Lifetime = NumberRange.new(0.3, 0.42)
	splash.Speed = NumberRange.new(0.6, 1.6)
	splash.SpreadAngle = Vector2.new(20, 20)
	splash.Rotation = NumberRange.new(0, 360)
	splash.Acceleration = Vector3.new(0, -5, 0)
	splash.ZOffset = 0.5
	splash.Transparency = if IDS.Splash == 0 then NumberSequence.new(0.35, 1) else NumberSequence.new(0)

	local mist = emitter("Mist", IDS.Mist, true, attachment)
	mist.Lifetime = NumberRange.new(0.35, 0.6)
	mist.Speed = NumberRange.new(4, 9)
	mist.SpreadAngle = Vector2.new(26, 26)
	mist.Drag = 6
	mist.Rotation = NumberRange.new(0, 360)
	mist.RotSpeed = NumberRange.new(-40, 40)
	mist.Transparency = NumberSequence.new(0.4, 1)

	local drops = flying("Drops", attachment)
	drops.Lifetime = NumberRange.new(0.3, 0.65)
	drops.Speed = NumberRange.new(6, 17)
	drops.SpreadAngle = Vector2.new(42, 42)

	-- Lies flat: a sprite across its direction of travel needs a hint of speed to show at all.
	local spot = emitter("Spot", IDS.Spot, false, attachment)
	spot.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	spot.Speed = NumberRange.new(0.001)
	spot.SpreadAngle = Vector2.zero
	spot.Lifetime = NumberRange.new(4.5, 6)
	spot.Rotation = NumberRange.new(0, 360)
	spot.Color = DRY
	spot.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, if IDS.Spot == 0 then 0.5 else 0.08),
		NumberSequenceKeypoint.new(0.6, if IDS.Spot == 0 then 0.6 else 0.15),
		NumberSequenceKeypoint.new(1, 1),
	})

	attachment.Parent = holder()
	return { attachment = attachment, splash = splash, mist = mist, drops = drops, spot = spot }
end

local function take(at: Vector3, up: Vector3): Set
	local set = table.remove(pool)
	if not set or not set.attachment:IsDescendantOf(workspace) then
		set = make()
	end
	local ready = set :: Set
	-- Emitters point along the attachment's Y axis.
	local side = if math.abs(up.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis
	ready.attachment.CFrame = CFrame.fromMatrix(at, up:Cross(side).Unit, up)
	task.delay(MAX_LIFE, function()
		if #pool < POOL then
			table.insert(pool, ready)
		else
			ready.attachment:Destroy()
		end
	end)
	return ready
end

-- Where the hit really touches the body; the server only knows roughly.
local function surface(character: Model, point: Vector3, direction: Vector3): Vector3
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { character }
	local found = workspace:Raycast(point - direction * 4, direction * 7, params)
	return if found then found.Position else point
end

local function spots(character: Model, from: Vector3, power: number)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, holder() }
	params.RespectCanCollide = true
	for _ = 1, if power > 0.75 then 3 else 2 do
		local aside = Vector3.new(math.random() - 0.5, 0, math.random() - 0.5) * 2.4
		local ground = workspace:Raycast(from + aside, Vector3.new(0, -9, 0), params)
		if ground and ground.Normal.Y > 0.6 then
			local set = take(ground.Position + ground.Normal * 0.04, ground.Normal)
			set.spot.Size = NumberSequence.new((0.35 + math.random() * 0.55) * (0.7 + 0.5 * power))
			set.spot:Emit(1)
		end
	end
end

-- A few drips from the body for a moment after the hit; another hit makes it last longer instead of adding more.
local function drip(character: Model, body: BasePart, seconds: number): Wound
	local known: Wound? = wounds[character]
	local wound: Wound
	if known and known.emitter:IsDescendantOf(body) then
		wound = known
	else
		local attachment = Instance.new("Attachment")
		attachment.Name = "Wound"
		attachment.Position = Vector3.new(0, -body.Size.Y * 0.25, 0)
		attachment.Parent = body
		local drops = flying("Drips", attachment)
		drops.EmissionDirection = Enum.NormalId.Bottom
		drops.SpreadAngle = Vector2.new(50, 50)
		drops.Speed = NumberRange.new(1, 3)
		drops.Lifetime = NumberRange.new(0.35, 0.5)
		drops.Rate = DRIP_RATE
		drops.Size = NumberSequence.new(0.2, 0.14)
		wound = { emitter = drops, stopAt = 0, spotAt = 0 }
		wounds[character] = wound
		character.Destroying:Once(function()
			wounds[character] = nil
		end)
	end
	local running = wound.emitter.Enabled
	wound.stopAt = math.max(wound.stopAt, os.clock() + seconds)
	if not running then
		wound.emitter.Enabled = true
		task.spawn(function()
			while os.clock() < wound.stopAt do
				task.wait(wound.stopAt - os.clock())
			end
			wound.emitter.Enabled = false
		end)
	end
	return wound
end

-- Somebody was hit at `point`, by something that came along `direction`.
function BloodFx.hit(character: Model, point: Vector3, direction: Vector3, damage: number)
	local body = character:FindFirstChild("UpperTorso") or character:FindFirstChild("HumanoidRootPart")
	local camera = workspace.CurrentCamera
	if not body or not body:IsA("BasePart") or not camera or (camera.CFrame.Position - point).Magnitude > SEEN then
		return
	end
	local along = if direction.Magnitude > 0.01 then direction.Unit else body.CFrame.LookVector
	local power = math.clamp(damage / FULL_DAMAGE, LEAST, 1)

	-- In first person the splash would sit right in front of one's own eyes.
	local localPlayer = Players.LocalPlayer
	if not localPlayer or character ~= localPlayer.Character then
		local out = (Vector3.yAxis * 0.25 - along).Unit
		local set = take(surface(character, point, along), out)
		set.splash.Size = NumberSequence.new(1.2 * power, 2.1 * power)
		set.mist.Size = NumberSequence.new(0.8 * power, 2.4 * power)
		set.drops.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.3 * power, 0.12 * power),
			NumberSequenceKeypoint.new(1, 0.12 * power),
		})
		set.splash:Emit(1)
		set.mist:Emit(if power > 0.75 then 3 else 2)
		set.drops:Emit(math.round(4 + 9 * power))
	end

	local wound = drip(character, body, 0.6 + 1.6 * power)
	local now = os.clock()
	if now - wound.spotAt > SPOT_PAUSE then
		wound.spotAt = now
		task.delay(0.35, function()
			if body.Parent then
				spots(character, body.Position, power)
			end
		end)
	end
end

return BloodFx
