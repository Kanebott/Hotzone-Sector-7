--!strict
-- The player's eyes: locked to first person, with the motion of a real head. Steps, breath, landings, leaning and recoil
-- move the picture; the shot always goes through its middle, so none of it makes the crosshair lie.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Game = require(ReplicatedStorage.Shared.Config.Game)
local Attachments = require(ReplicatedStorage.Shared.Config.Attachments)
local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Aim = require(ReplicatedStorage.Shared.Logic.Aim)
local Scope = require(ReplicatedStorage.Shared.Logic.Scope)
local Spring = require(ReplicatedStorage.Shared.Logic.Spring)
local Components = require("../UI/Components")
local Settings = require("./Settings")
local State = require("./State")

type Gait = "Walk" | "Sprint" | "Crouch"
-- `step`: studs from one footfall to the next. up/side in studs, the rest in degrees.
type Bob = { step: number, up: number, side: number, pitch: number, yaw: number, roll: number }

local BOB: { [string]: Bob } = {
	Walk = { step = 7, up = 0.055, side = 0.05, pitch = 0.22, yaw = 0.12, roll = 0.3 },
	Sprint = { step = 7.4, up = 0.12, side = 0.1, pitch = 0.6, yaw = 0.4, roll = 0.9 },
	Crouch = { step = 4.2, up = 0.04, side = 0.06, pitch = 0.18, yaw = 0.1, roll = 0.45 },
}
local AIM_BOB = 0.35 -- share of the steps that is left while aiming
local LEAN = 0.9 -- degrees when walking sideways
local BREATH = 0.1 -- degrees at rest
local PANT = 0.2 -- degrees more when out of breath
local HEAVY_KG = 30 -- above this load the head moves less when on the move
local HEAVY_BOB = 0.45 -- share of the steps that is left then
local HAND_SWAY = 0.22 -- degrees while aiming
local LAND_FROM = 14 -- studs per second
local SHAKE = 1.6 -- degrees at the height of a hit
local SCOPE_UP_FOV, SCOPE_IN_FOV = 58, 34 -- when the gun is up, and when the eye has just reached the glass
local PEEK_STUDS = 1.265 -- how far the eyes move to the side when leaning
local PEEK_ROLL = 9.2 -- degrees
local FOV, SPRINT_FOV, AIM_FOV, PISTOL_FOV = 70, 77, 52, 58
local CLIMB = 0.18 -- share of the recoil that stays until the player pulls down
local STEEPEST = math.rad(80)

-- How the head is knocked about by each attack. Peaks in degrees (pitch up, yaw left, roll left) and studs (right, up,
-- back); `after` is a second jolt that follows. Turns marked by `hand` flip with the arm or paw that swung.
type Jolt = { pitch: number, yaw: number, roll: number, side: number, up: number, back: number }
type Blow = { first: Jolt, after: Jolt?, delay: number?, swung: boolean? }
local function jolt(pitch: number, yaw: number, roll: number, side: number, up: number, back: number): Jolt
	return { pitch = pitch, yaw = yaw, roll = roll, side = side, up = up, back = back }
end
-- A number behind the move is which of its two swings it was (see Models/MutantPoses). A `swung` blow goes the way of
-- the arm; the others are thrown away from the side the attacker is on.
local BLOWS: { [string]: Blow } = {
	-- A claw across the face, or both claws down on the head.
	["BlindOne:Attack0"] = { first = jolt(-2, -5.5, -5, 0.2, -0.08, 0.1), swung = true },
	["BlindOne:Attack1"] = { first = jolt(-6.5, 0.5, 1, 0, -0.35, 0.12), after = jolt(2.5, 0, -1, 0, 0.05, 0), delay = 0.16 },
	-- A bite that hangs on and tugs, or a paw across the face.
	["PackHunter:Attack0"] = { first = jolt(-3, -1.5, 2, -0.08, -0.15, -0.14), after = jolt(1.5, 2.5, -3.5, 0.12, 0, 0.1), delay = 0.14 },
	["PackHunter:Attack1"] = { first = jolt(-3, -5, -4, 0.16, -0.1, 0.05), swung = true },
	["PackHunter:Pounce"] = { first = jolt(7, 1.5, 4, 0.1, -0.35, 0.45), after = jolt(-3, 0, -2, 0, -0.1, 0), delay = 0.22 },
	-- One hard strike out of nowhere.
	["StillOne:Attack"] = { first = jolt(-7, -3, -6, 0.2, -0.25, 0.4), after = jolt(3, 1, 2, 0, -0.05, 0), delay = 0.15 },
	-- A flutter of wings in the face.
	["Moth:Attack0"] = { first = jolt(1.5, -2.5, 2, 0.08, 0, 0.1), after = jolt(-1.5, 2.5, -2, -0.08, 0, 0), delay = 0.1 },
	["Moth:Attack1"] = { first = jolt(-2, 2.5, -2, -0.08, -0.05, 0.1), after = jolt(1, -2, 2, 0.08, 0, 0), delay = 0.1 },
	-- A quick tug at the bag.
	["Snatcher:Attack"] = { first = jolt(-2, 4, 4.5, -0.18, -0.1, -0.2), after = jolt(1, -2, -2, 0.06, 0, 0), delay = 0.12 },
	-- A fist like a door: from the side, or down from above.
	["Brute:Attack0"] = { first = jolt(-4, -10, -9, 0.45, -0.2, 0.5), after = jolt(3, 3, 3, -0.1, 0, 0), delay = 0.2, swung = true },
	["Brute:Attack1"] = { first = jolt(-11, 1, 2, 0, -0.6, 0.35), after = jolt(5, -1, -2, 0, 0.1, 0), delay = 0.2 },
	-- Both blades closing like scissors, or one after the other.
	["Ripper:Attack0"] = { first = jolt(-4.5, 0, 2, 0, -0.14, 0.18), after = jolt(2, 0, -2, 0, 0, 0), delay = 0.13 },
	["Ripper:Attack1"] = { first = jolt(-4, -5, -5, 0.17, -0.14, 0.1), after = jolt(2, 5, 4.5, -0.15, 0, 0.05), delay = 0.2, swung = true },
	["Ripper:Sprint"] = { first = jolt(8, 2, 5.5, 0.12, -0.3, 0.55), after = jolt(-4, -2, -3, -0.06, -0.15, 0), delay = 0.2 },
	-- Up through the ground under the feet.
	["Burrower:Emerge"] = { first = jolt(6, 1, 3, 0.06, 0.45, 0.2), after = jolt(-5, -1, -3, 0, -0.3, 0), delay = 0.18 },
	["Burrower:Wave"] = { first = jolt(2.5, 0, 2.5, 0, 0.3, 0), after = jolt(-2.5, 0, -2.5, 0, -0.25, 0), delay = 0.15 },
}
local KNOCK_DAMPING = 0.45

local player = Players.LocalPlayer

local FirstPerson = {}

-- What the viewmodel moves with. Shares are 0..1; `turn` is the look speed in radians per second (right, up).
FirstPerson.motion = {
	phase = 0, -- grows by one with every footfall
	moving = 0,
	sprint = 0,
	aim = 0,
	through = 0, -- how far the eye is in a scope
	effort = 0,
	turn = Vector2.zero,
	drop = 0, -- studs the body gives way after a landing
	steady = 1, -- below 1 with a heavy load
	peek = 0, -- -1 leaning left .. 1 leaning right
}
local motion = FirstPerson.motion

local bob: Bob = table.clone(BOB.Walk)
local pitchKick, yawKick = Spring.new(4, 0.8), Spring.new(4, 0.7)
local landing = Spring.new(2.2, 0.65)
local climb = 0
local knocks: { [string]: Spring.Spring } = {}
for name in jolt(0, 0, 0, 0, 0, 0) :: any do
	knocks[name] = Spring.new(3.2, KNOCK_DAMPING)
end
local zoomAt: { [string]: number } = {} -- the step each variable scope was left at
local lean = 0
local raise = 0 -- grows evenly while the gun comes up, see Logic/Aim
local clock = 0
local falling = 0
local grounded = true
local lastPitch, lastYaw = 0, 0 -- the camera script carries the look on to the next frame, and this with it
local cleanPitch, cleanYaw = 0, 0
local mouse: TextButton

local function kick(weapon: Weapons.Weapon)
	if weapon.class == "Melee" then
		pitchKick.speed -= 0.35
		return
	end
	local strength = math.rad(math.clamp(weapon.damage * (weapon.pellets or 1) / 34, 0.35, 3))
		* (if State.aim then 0.75 else 1)
		* (if State.crouch then 0.85 else 1)
		* (weapon.kick or 1)
	-- 2.36 / 2.1: how fast to push so that the spring peaks at the wanted angle
	pitchKick.speed += strength * 2.36 * math.sqrt(pitchKick.stiffness)
	yawKick.speed += strength * (math.random() - 0.5) * 2.1 * math.sqrt(yawKick.stiffness)
	climb += strength * CLIMB
end

-- Speed that makes a spring of this damping swing out to about 1.
local KNOCK_PUSH = 1 / 0.57

local function push(shape: Jolt, mirror: number)
	for name, peak in shape :: any do
		local spring = knocks[name]
		local turned = if name == "yaw" or name == "roll" or name == "side" then mirror else 1
		spring.speed += peak * turned * math.sqrt(spring.stiffness) * KNOCK_PUSH
	end
end

local function knock(hit: { key: string, variant: number, side: number })
	local blow = BLOWS[hit.key] or BLOWS[hit.key .. hit.variant]
	if not blow then
		return
	end
	local mirror = if not blow.swung and hit.side > 0.35 then -1 else 1
	push(blow.first, mirror)
	local after = blow.after
	if after then
		task.delay(blow.delay or 0.1, push, after, mirror)
	end
end

local function gait(speed: number): Gait
	if State.crouch then
		return "Crouch"
	elseif speed > (Game.WalkSpeed + Game.SprintSpeed) / 2 then
		return "Sprint"
	end
	return "Walk"
end

local function feet(humanoid: Humanoid, root: BasePart, dt: number): number
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local onFloor = humanoid.FloorMaterial ~= Enum.Material.Air
	if onFloor and not grounded and falling > LAND_FROM then
		landing.speed -= math.min(falling, 70) * 0.085
		State.set("land", falling)
	end
	grounded = onFloor
	falling = if onFloor then 0 else math.max(0, -velocity.Y)

	local walking = onFloor and speed > 1.5 and humanoid.Health > 0
	motion.moving = Spring.ease(motion.moving, if walking then math.min(1, speed / Game.CrouchSpeed) else 0, 9, dt)
	if walking then
		local kind = gait(speed)
		local goal = BOB[kind]
		local blend = 1 - math.exp(-6 * dt)
		for key, value in goal :: any do
			(bob :: any)[key] += (value - (bob :: any)[key]) * blend
		end
		local before = math.floor(motion.phase)
		motion.phase += math.min(speed * dt / bob.step, 0.5)
		local after = math.floor(motion.phase)
		if after ~= before then
			State.set("step", { foot = if after % 2 == 0 then "Left" else "Right", speed = speed, gait = kind })
		end
	end
	return velocity:Dot(workspace.CurrentCamera.CFrame.RightVector)
end

local function opticHeld(): string?
	local stack = State.held()
	return if stack and stack.mods then stack.mods.Optic else nil
end

-- The magnification of the variable scope in hand, or nil.
function FirstPerson.magnification(): number?
	local optic = opticHeld()
	return Scope.magnification(optic, if optic then zoomAt[optic] or 1 else 1)
end

-- Steps a variable scope closer (1) or back (-1). `round`: past the closest it starts over.
function FirstPerson.zoom(by: number, round: boolean?)
	local optic = opticHeld()
	if not optic then
		return
	end
	local now = zoomAt[optic] or 1
	local new = Scope.step(optic, now, by)
	if round and new == now then
		new = 1
	end
	zoomAt[optic] = new
end

local function look(dt: number)
	local camera = workspace.CurrentCamera
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = State.root()
	if State.bench or State.cutscene then
		return
	end
	if not camera or not humanoid or not root or dt <= 0 then
		return
	end
	clock += dt
	local sideways = feet(humanoid, root, dt)
	local alive = humanoid.Health > 0
	lean = Spring.ease(lean, math.clamp(-sideways / Game.WalkSpeed, -1.4, 1.4) * LEAN, 7, dt)
	motion.sprint = Spring.ease(motion.sprint, if State.sprint and motion.moving > 0.5 then 1 else 0, 8, dt)
	local stack, weapon = State.held()
	local optic = if stack and stack.mods then stack.mods.Optic else nil
	raise = Aim.step(raise, State.aim and alive, optic, dt)
	motion.aim, motion.through = Aim.at(raise, optic)
	motion.effort = Spring.ease(motion.effort, if State.exhausted then 1 else 1 - State.stamina, 2, dt)
	motion.drop = Spring.step(landing, dt)
	local run = State.run
	motion.steady = Spring.ease(motion.steady, if run and run.weight > HEAVY_KG then HEAVY_BOB else 1, 6, dt)
	motion.peek = Spring.ease(motion.peek, State.lean, 10, dt)

	-- Lowest when a foot comes down, and over that foot.
	local calm = 1 - (1 - AIM_BOB) * motion.aim
	local weight = motion.moving * calm * motion.steady
	local twice = math.cos(2 * math.pi * motion.phase)
	local once = math.cos(math.pi * motion.phase)
	local up = -twice * bob.up * weight + motion.drop
	local side = once * bob.side * weight
	local pitch = -math.cos(2 * math.pi * (motion.phase - 0.12)) * bob.pitch * weight + motion.drop * 9
	local yaw = -once * bob.yaw * weight
	local roll = lean * calm * motion.steady - once * bob.roll * weight - motion.peek * PEEK_ROLL

	local pant = BREATH + PANT * motion.effort
	pitch += math.sin(clock * (1.5 + 2.6 * motion.effort)) * pant
	-- Behind a strong scope the same hand shake would throw the picture about, so it shrinks with the magnification.
	local power = FirstPerson.magnification()
	local shake = HAND_SWAY * motion.aim * (if State.crouch then 0.5 else 1) * (1 + 0.7 * motion.effort) / math.max(1, (power or 4) / 4)
	pitch += (math.sin(clock * 1.13) + 0.5 * math.sin(clock * 2.71 + 1)) * shake
	yaw += (math.sin(clock * 0.83 + 2) + 0.5 * math.sin(clock * 2.17)) * shake

	local hit = SHAKE * State.shake * State.shake
	pitch += (math.sin(clock * 61) + 0.6 * math.sin(clock * 97 + 1)) * hit * 0.6
	yaw += (math.sin(clock * 53 + 2) + 0.6 * math.sin(clock * 89)) * hit * 0.6
	roll += math.sin(clock * 47) * hit

	pitch += Spring.step(knocks.pitch, dt)
	yaw += Spring.step(knocks.yaw, dt)
	roll += Spring.step(knocks.roll, dt)
	side += Spring.step(knocks.side, dt)
	up += Spring.step(knocks.up, dt)
	local back = Spring.step(knocks.back, dt)

	local offsetPitch = math.rad(pitch) + Spring.step(pitchKick, dt)
	local offsetYaw = math.rad(yaw) + Spring.step(yawKick, dt)

	local frame = camera.CFrame
	local ahead = frame.LookVector
	local nowPitch = math.asin(math.clamp(ahead.Y, -1, 1)) - lastPitch
	local nowYaw = math.atan2(-ahead.X, -ahead.Z) - lastYaw
	local turned = (nowYaw - cleanYaw + math.pi) % (2 * math.pi) - math.pi
	motion.turn = Vector2.new(-turned / dt, (nowPitch - cleanPitch) / dt)
	local rise = math.min(climb, 10 * climb * dt)
	climb -= rise
	cleanPitch, cleanYaw = nowPitch + rise, nowYaw
	local newPitch = math.clamp(cleanPitch + offsetPitch, -STEEPEST, STEEPEST)
	lastPitch = newPitch - cleanPitch
	lastYaw = offsetYaw

	if alive then
		local turn = CFrame.fromEulerAnglesYXZ(newPitch, cleanYaw + offsetYaw, 0)
		local peek = motion.peek * PEEK_STUDS
		if math.abs(peek) > 0.01 then
			-- The eyes stop short of a wall beside the head.
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = { character :: any, camera }
			params.RespectCanCollide = true
			local wall = workspace:Raycast(frame.Position, turn.RightVector * peek * 1.4, params)
			if wall then
				peek = math.sign(peek) * math.max(0, wall.Distance - 0.5)
			end
			side += peek
		end
		camera.CFrame = turn * CFrame.new(side, 0, back) * CFrame.Angles(0, 0, math.rad(roll)) + frame.Position + Vector3.new(0, up, 0)
	end
	local zoom = if power then Scope.fov(power) elseif optic then Attachments.Types[optic].zoom else nil
	local aimed = if zoom then zoom elseif weapon and weapon.class == "Pistol" then PISTOL_FOV else AIM_FOV
	local open = Settings.fov + (SPRINT_FOV - FOV) * motion.sprint
	if Scope.is(optic) then
		-- The whole picture is what the scope shows, so it jumps closer the moment the eyepiece covers the rest.
		local entry = math.max(SCOPE_IN_FOV, aimed) -- a 1x setting must not zoom in on the way
		aimed = if motion.through > 0 then entry + (aimed - entry) * motion.through else SCOPE_UP_FOV
	end
	local field = if motion.through > 0 then aimed else open + (aimed - open) * motion.aim
	camera.FieldOfView = field
	-- A hand movement moves the picture as far as before, however close it is.
	Settings.steady(math.min(1, math.tan(math.rad(field / 2)) / math.tan(math.rad(open / 2))))
end

-- First person locks the mouse. A visible modal button is Roblox's way to let go of it while a window is open.
function FirstPerson.update()
	local menu = Components.menuOpen()
	if menu then
		State.freeMouse = false -- closing the window gives the look back
	end
	mouse.Visible = menu or State.freeMouse
end

-- For whoever wants to click the buttons on the screen.
function FirstPerson.toggleMouse()
	State.freeMouse = not State.freeMouse and not Components.menuOpen()
end

function FirstPerson.start()
	player.CameraMode = Enum.CameraMode.LockFirstPerson
	local _, gui = Components.screen("HotzoneMouse", 0)
	mouse = Instance.new("TextButton")
	mouse.Name = "FreeMouse"
	mouse.Text = ""
	mouse.BackgroundTransparency = 1
	mouse.Size = UDim2.new()
	mouse.Selectable = false
	mouse.Modal = true
	mouse.Visible = false
	mouse.Parent = gui

	State.changed("shot", kick)
	State.changed("struck", knock)
	State.changed("place", function()
		State.freeMouse = false
	end)
	RunService:BindToRenderStep("HotzoneFirstPerson", Enum.RenderPriority.Camera.Value + 1, look)
end

return FirstPerson
