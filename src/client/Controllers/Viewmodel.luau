--!strict
-- The weapon in the player's own hands: low on the right and a little tilted, in front of the eye while aiming.
-- Only this client has it; everybody else sees the weapon the server puts into the character's hand.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Attachments = require(ReplicatedStorage.Shared.Config.Attachments)
local Rigs = require(ReplicatedStorage.Shared.Config.WeaponRigs)
local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Net = require(ReplicatedStorage.Shared.Net)
local Aim = require(ReplicatedStorage.Shared.Logic.Aim)
local Spring = require(ReplicatedStorage.Shared.Logic.Spring)
local Cosmetics = require(ReplicatedStorage.Shared.Models.Cosmetics)
local WeaponParts = require(ReplicatedStorage.Shared.Models.WeaponParts)
local Types = require(ReplicatedStorage.Shared.Types)
local Components = require("../UI/Components")
local FirstPerson = require("./FirstPerson")
local State = require("./State")

-- How the moving part goes with a shot. `delay`: worked by hand after it. `hand`: the left hand moves with it (pump).
type Action = { back: number, seconds: number, delay: number?, hand: boolean?, turn: number? }

local ACTIONS: { [string]: Action } = {
	AssaultRifle = { back = 0.28, seconds = 0.08 },
	LightMachineGun = { back = 0.28, seconds = 0.08 },
	Carbine = { back = 0.28, seconds = 0.11 },
	ServicePistol = { back = 0.13, seconds = 0.1 },
	MachinePistol = { back = 0.14, seconds = 0.07 },
	BoltRifle = { back = 0.32, seconds = 0.6, delay = 0.4 },
	Shotgun = { back = 0.34, seconds = 0.45, delay = 0.25, hand = true },
	Revolver = { back = 0, seconds = 0.12, turn = 60 },
	Submachine = { back = 0.2, seconds = 0.07 },
	Whisper = { back = 0.24, seconds = 0.09 },
	MarksmanRifle = { back = 0.3, seconds = 0.12 },
	DrumShotgun = { back = 0.3, seconds = 0.16 },
	HeavySniper = { back = 0.4, seconds = 0.9, delay = 0.6 },
}

local function pose(x: number, y: number, z: number, pitch: number, yaw: number, roll: number): CFrame
	return CFrame.new(x, y, z) * CFrame.Angles(math.rad(pitch), math.rad(yaw), math.rad(roll))
end

local function stance(rig: Rigs.Rig): "Long" | "Short" | "Fist"
	return if rig.grip == "Fist" then "Fist" elseif rig.left == "Support" then "Long" else "Short"
end

-- Where the grip is, seen from the eye.
local HIP: { [string]: CFrame } = {
	Long = pose(0.42, -0.5, -0.95, 0.5, 2.5, 7),
	Short = pose(0.34, -0.42, -1.4, 0.5, 3, 8),
	Fist = pose(0.62, -0.66, -1.3, -22, 14, 10),
}
local SPRINT: { [string]: CFrame } = { Long = pose(-0.1, -0.12, 0.05, -14, 32, 14), Short = pose(-0.02, -0.16, 0.15, -26, 14, 6), Fist = pose(0, -0.1, 0.1, 14, 0, 8) }
local LOWERED = pose(0.05, -0.75, 0.15, -38, 8, 0)
local DRAW_SECONDS = 0.4
local SWING_SECONDS = 0.42
local LAG = 0.011 -- radians the weapon trails behind per radian per second of turning
local MOST_LAG = math.rad(6)
local MAGAZINE_OUT = Vector3.new(-0.1, -1.7, 0.35)

type Piece = { part: BasePart, at: CFrame, group: string, size: Vector3 }

local player = Players.LocalPlayer
local motion = FirstPerson.motion

local Viewmodel = {}

local model: Model?
local shownId: string?
local shownMods: { [string]: string }?
local bigger = 1 -- see Aim.Bigger
local gone = false -- while the eye is in a scope, see Sights
local tip = Vector3.zero
local pieces: { Piece } = {}
local list: { BasePart } = {}
local frames: { CFrame } = {}
local aimed: CFrame? -- the grip while looking through the sights
local grip = CFrame.new() -- in the world, of the last frame
local drawn = 0
local lastShot = -10
local tacticalOn = true -- the torch or laser, switched with F
local lamp: SpotLight? -- the torch of the weapon on screen
local drum = 0 -- degrees
local lowered = 0
local retreat = 0
local reloadStart, reloadSeconds = 0, 0
local lagX, lagY = Spring.new(2.6, 0.7), Spring.new(2.6, 0.7)
local back, lift, twist = Spring.new(5, 0.6), Spring.new(4.5, 0.6), Spring.new(4, 0.5)

local LASER_REACH = 220
local laser: Part? -- the red point on whatever is ahead

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true

local function smooth(value: number, from: number, to: number): number
	local t = math.clamp((value - from) / (to - from), 0, 1)
	return t * t * (3 - 2 * t)
end

local function clear()
	if model then
		model:Destroy()
		model = nil
	end
	shownId, shownMods = nil, nil
	lamp = nil
	bigger, gone = 1, false
	table.clear(pieces)
	table.clear(list)
end

local function add(placed: WeaponParts.Placed, at: CFrame, group: string, parent: Instance)
	placed.part.Anchored = true
	placed.part.Parent = parent
	table.insert(pieces, { part = placed.part, at = at, group = group, size = placed.part.Size })
	table.insert(list, placed.part)
end

local function sameMods(a: { [string]: string }?, b: { [string]: string }?): boolean
	if a == b then
		return true
	end
	for _, slot in Attachments.Slots do
		if (if a then a[slot] else nil) ~= (if b then b[slot] else nil) then
			return false
		end
	end
	return true
end

local shownLooks = ""

-- The skin and charm the player put on this gun.
local function looks(id: string): (string?, string?, string)
	local profile = State.profile
	local skin = if profile then profile.shop.skins[id] else nil
	local charm = if profile then profile.shop.charms[id] else nil
	return skin, charm, `{skin}/{charm}`
end

local function build(id: string, mods: { [string]: string }?)
	clear()
	local skin, charm, worn = looks(id)
	shownLooks = worn
	local rig = Rigs[id]
	local new = Instance.new("Model")
	new.Name = "HotzoneViewmodel"
	for _, placed in WeaponParts.build(id, mods, true, skin) do
		add(placed, placed.at, placed.group, new)
	end
	for _, placed in if charm then Cosmetics.charm(charm, id) else {} do
		add({ part = placed.part, at = placed.at, group = "Body" }, placed.at, "Body", new)
	end
	local right = WeaponParts.hand(rig.grip)
	if right then
		add(right, right.at, "Right", new)
	end
	local left = if rig.left then WeaponParts.hand(rig.left) else nil
	if left then
		add(left, CFrame.new(rig.leftAt or Vector3.zero) * left.at, "Left", new)
	end
	new.Parent = workspace.CurrentCamera
	model = new
	shownId, shownMods = id, mods
	tip = WeaponParts.muzzle(id, mods)
	local beam = WeaponParts.point(id, mods, "beam")
	if beam and mods and mods.Tactical == "Flashlight" then
		-- Its own part, because only parts can be moved with the others.
		local holder = Instance.new("Part")
		holder.Name = "Lamp"
		holder.Size = Vector3.new(0.05, 0.05, 0.05)
		holder.Transparency = 1
		holder.CanCollide, holder.CanQuery, holder.CanTouch = false, false, false
		add({ part = holder, at = CFrame.new(beam), group = "Body" }, CFrame.new(beam), "Body", new)
		local light = WeaponParts.light(holder, holder.CFrame)
		light.Enabled = tacticalOn
		lamp = light
	end
	aimed = nil
	local eye = WeaponParts.point(id, mods, "eye")
	if eye and mods and mods.Optic then
		local _, scale = WeaponParts.mount(id, mods.Optic)
		aimed = Aim.behind(mods.Optic, eye, scale)
	elseif rig.sight and rig.front and rig.grip ~= "Fist" then
		aimed = Aim.over(rig.sight, rig.front, stance(rig) == "Long")
	end
	drawn, drum = 0, 0
	lastShot = -10
end

local function shoot(weapon: Weapons.Weapon)
	lastShot = os.clock()
	if weapon.class == "Melee" then
		return
	end
	local power = math.clamp(weapon.damage * (weapon.pellets or 1) / 40, 0.45, 2)
	local steady = if State.aim then 0.45 else 1
	back.speed += 2.6 * power * steady * (weapon.kick or 1)
	lift.speed += 1.5 * power * steady
	twist.speed += (math.random() - 0.5) * 2.4 * power * steady
	local action = shownId and ACTIONS[shownId]
	if action and action.turn then
		drum += action.turn
	end
end

-- A blow from the shoulder across to the left, and back. The hand moves, and the weapon turns in it.
local RAISED, STRUCK = pose(0.12, 0.3, 0.2, 26, -8, -22), pose(-0.5, 0.08, -0.3, -20, 24, 62)

local function swing(since: number, offset: CFrame): CFrame
	local t = since / SWING_SECONDS
	if t >= 1 then
		return offset
	end
	local blow = CFrame.new():Lerp(RAISED, smooth(t, 0, 0.22)):Lerp(STRUCK, smooth(t, 0.24, 0.46)):Lerp(CFrame.new(), smooth(t, 0.6, 1))
	return CFrame.new(offset.Position + blow.Position) * blow.Rotation * offset.Rotation
end

-- Offsets of the magazine, the working hand and the bolt (0..1) at a moment of the reload; times match the sounds.
local function reloading(weapon: Weapons.Weapon, rig: Rigs.Rig, t: number): (CFrame, Vector3, Vector3, number)
	local tilt = smooth(t, 0, 0.12) - smooth(t, 0.88, 1)
	local gun = pose(-0.06 * tilt, 0.08 * tilt, 0.06 * tilt, 9 * tilt, 5 * tilt, -20 * tilt)
	local rack = smooth(t, 0.78, 0.86) - smooth(t, 0.87, 0.9)
	local rounds = weapon.magazine or 1
	if rounds <= 6 and not weapon.swaps then
		-- Round by round: the hand dives for each one and comes back to the gun.
		local each = ((t - 0.1) / 0.7 * rounds) % 1
		local away = if t > 0.1 and t < 0.8 then math.sin(math.pi * each) else 0
		local load = (rig.eject or Vector3.zero) - (rig.leftAt or Vector3.zero)
		local near = (smooth(t, 0.04, 0.12) - smooth(t, 0.8, 0.88)) * 0.7
		return gun, Vector3.zero, Vector3.new(load.X, math.min(load.Y, 0), load.Z) * near + Vector3.new(-0.1, -0.9, 0.2) * away, rack
	end
	local out = smooth(t, 0.04, 0.2) - smooth(t, 0.42, 0.6)
	local reach = (smooth(t, 0, 0.05) - smooth(t, 0.62, 0.76)) * 0.6
	return gun, MAGAZINE_OUT * out, MAGAZINE_OUT * out + Vector3.new(0, -0.15, 0.6) * reach, rack
end

local function show(dt: number)
	local camera = workspace.CurrentCamera
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local stack, weapon = State.held()
	if not State.run or not stack or not weapon or not humanoid or humanoid.Health <= 0 or not Rigs[stack.id] then
		if model then
			clear()
		end
		return
	end
	if shownId ~= stack.id or select(3, looks(stack.id)) ~= shownLooks or not sameMods(shownMods, stack.mods) or not model or model.Parent ~= camera then
		build(stack.id, stack.mods)
	end
	local now = os.clock()
	local rig = Rigs[stack.id]
	local kind = stance(rig)
	drawn = math.min(1, drawn + dt / DRAW_SECONDS)
	local since = now - lastShot
	local channel = State.channel
	local busy = channel ~= nil and (channel.kind :: string) ~= "reload" or Components.menuOpen()
	lowered = Spring.ease(lowered, if busy then 1 else 0, 9, dt)

	-- From the hip to the eye. Everything that moves the weapon is calmer up there.
	local aim = if aimed then motion.aim else 0
	local eased = aim * aim * (3 - 2 * aim)
	local hold = HIP[kind]
	if aimed and aim > 0 then
		hold = Aim.path(hold, aimed, aim)
	end
	local calm = 1 - 0.88 * eased
	local inside = motion.through > 0
	if inside ~= gone then
		gone = inside
		for _, part in list do
			part.LocalTransparencyModifier = if inside then 1 else 0
		end
	end
	local size = 1 + (Aim.Bigger - 1) * eased
	if math.abs(size - bigger) > 1e-3 or size == 1 and bigger ~= 1 then
		bigger = size
		for _, piece in pieces do
			piece.part.Size = piece.size * size
		end
	end

	lagX.target = math.clamp(motion.turn.X * LAG, -MOST_LAG, MOST_LAG)
	lagY.target = math.clamp(motion.turn.Y * LAG, -MOST_LAG, MOST_LAG)
	local trailX, trailY = Spring.step(lagX, dt) * calm, Spring.step(lagY, dt) * calm
	local sway = CFrame.new(-trailX * 0.5, -trailY * 0.4, 0) * CFrame.Angles(-trailY, trailX, trailX * 0.6)

	-- The arms swing half a beat behind the head.
	local swingWeight = motion.moving * calm * (1 + 1.4 * motion.sprint) * motion.steady
	local once = math.cos(math.pi * (motion.phase - 0.18))
	local twice = math.cos(2 * math.pi * (motion.phase - 0.18))
	local breathe = math.sin(now * 1.5) * 0.006 * calm * (1 + 0.8 * motion.effort)
	local walk = CFrame.new(once * 0.028 * swingWeight, -twice * 0.018 * swingWeight + breathe + motion.drop * 0.25 * calm, 0)
		* CFrame.Angles(math.rad(-twice * 0.5 * swingWeight), math.rad(once * 0.7 * swingWeight), math.rad(once * 1.1 * swingWeight))

	local recoil = CFrame.new(0, 0, math.max(-0.05, Spring.step(back, dt)))
		* CFrame.Angles(Spring.step(lift, dt), 0, Spring.step(twist, dt))

	-- The muzzle does not go through walls.
	local reach = -(hold.Position.Z + tip.Z) + 0.2
	local free = reach
	if kind ~= "Fist" then
		params.FilterDescendantsInstances = { character :: any, camera }
		local wall = workspace:Raycast(camera.CFrame.Position, camera.CFrame.LookVector * reach, params)
		free = if wall then wall.Distance else reach
	end
	retreat = Spring.ease(retreat, math.clamp((reach - free) / 2, 0, 1), 12, dt)
	local wall = pose(0, -0.25 * retreat, 0.35 * retreat, 48 * retreat, 0, 0)

	local offset = hold * recoil
	local run = motion.sprint * (1 - eased)
	offset = sway * walk * offset * CFrame.new():Lerp(SPRINT[kind], run) * CFrame.new():Lerp(LOWERED, math.max(lowered, 1 - smooth(drawn, 0, 1))) * wall

	local magazine, hand, bolt = Vector3.zero, Vector3.zero, 0
	if channel and channel.kind == "reload" then
		local t = math.clamp((now - reloadStart) / math.max(reloadSeconds, 0.01), 0, 1)
		local gun
		gun, magazine, hand, bolt = reloading(weapon, rig, t)
		offset *= gun
	end
	if weapon.class == "Melee" then
		offset = swing(since, offset)
	end

	local action = ACTIONS[stack.id]
	if action then
		local t = (since - (action.delay or 0)) / action.seconds
		if t > 0 and t < 1 then
			bolt = math.max(bolt, math.sin(math.pi * math.sqrt(t)))
			if action.delay and not action.hand then
				offset *= pose(0, 0, 0, 2 * bolt, 0, -7 * bolt)
			end
		end
	end
	grip = camera.CFrame * CFrame.new(offset.Position * bigger) * offset.Rotation

	for index, piece in pieces do
		local at = piece.at
		if piece.group == "Magazine" then
			at += magazine
		elseif piece.group == "Bolt" and action then
			if rig.axis and action.turn then
				local turned = drum - action.turn * (1 - math.clamp(since / action.seconds, 0, 1))
				at = CFrame.new(rig.axis) * CFrame.Angles(0, 0, math.rad(turned)) * CFrame.new(-rig.axis) * at
			else
				at += Vector3.new(0, 0, action.back * bolt)
			end
		elseif piece.group == "Left" then
			at += hand + (if action and action.hand then Vector3.new(0, 0, action.back * bolt) else Vector3.zero)
		end
		frames[index] = grip * CFrame.new(at.Position * bigger) * at.Rotation
	end
	for index = #pieces + 1, #frames do
		frames[index] = nil
	end
	workspace:BulkMoveTo(list, frames, Enum.BulkMoveMode.FireCFrameChanged)
end

local function point(on: boolean)
	local character = player.Character
	local camera = workspace.CurrentCamera
	local hit: RaycastResult?
	if on and character then
		params.FilterDescendantsInstances = { character :: any, camera }
		hit = workspace:Raycast(camera.CFrame.Position, camera.CFrame.LookVector * LASER_REACH, params)
	end
	local dot = laser
	if not hit then
		if dot then
			dot.Transparency = 1
		end
		return
	end
	if not dot or dot.Parent ~= camera then
		local new = Instance.new("Part")
		new.Name = "HotzoneLaser"
		new.Shape = Enum.PartType.Ball
		new.Material = Enum.Material.Neon
		new.Color = Color3.fromRGB(255, 30, 24)
		new.Anchored = true
		new.CastShadow = false
		new.CanCollide, new.CanQuery, new.CanTouch = false, false, false
		new.Parent = camera
		laser, dot = new, new
	end
	local shown = dot :: Part
	-- Grows with the distance, so it stays a point that can be seen.
	shown.Size = Vector3.one * math.clamp(hit.Distance * 0.004, 0.06, 0.5)
	shown.Transparency = 0
	shown.CFrame = CFrame.new(hit.Position)
end

-- Where the own shots come out, in the world.
function Viewmodel.muzzle(): Vector3?
	return if shownId then grip * (tip * bigger) else nil
end

-- F: the torch or laser of the weapon in hand, off and on again. Nothing happens without one.
function Viewmodel.toggleTactical()
	if not (model and shownMods and shownMods.Tactical) then
		return
	end
	tacticalOn = not tacticalOn
	if lamp then
		lamp.Enabled = tacticalOn
	end
	Net.event("SetTactical"):FireServer(tacticalOn)
end

function Viewmodel.start()
	-- Every raid begins with it switched on, as the server does.
	State.changed("run", function(run)
		if not run then
			tacticalOn = true
		end
	end)
	State.changed("shot", shoot)
	State.changed("channel", function(channel: Types.ChannelView?)
		if channel and channel.kind == "reload" then
			reloadStart, reloadSeconds = os.clock(), channel.seconds
		end
	end)
	-- After the first person camera of the same frame.
	RunService:BindToRenderStep("HotzoneViewmodel", Enum.RenderPriority.Camera.Value + 2, function(dt)
		show(dt)
		point(model ~= nil and shownMods ~= nil and shownMods.Tactical == "Laser" and tacticalOn and lowered < 0.5)
	end)
end

return Viewmodel
