--!strict
-- Emotes: short poses worked out in code on top of the running animation. The server writes "<key>:<random>" into the attribute
-- "Emote" of a character, and every client plays it. The player's own camera steps in front of them for as long as it lasts.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Components = require("../UI/Components")
local Sfx = require("./Sfx")
local State = require("./State")

type Pose = { [string]: CFrame } -- by joint
type Emote = { seconds: number, sounds: { { any } }, prop: boolean?, pose: (t: number) -> Pose }
type Playing = {
	character: Model,
	emote: Emote,
	from: number,
	heard: number, -- sounds played so far
	hidden: { BasePart }, -- the weapon in the hand
	prop: Model?,
}
type Own = { body: { [BasePart]: number }, look: CFrame, at: CFrame, benched: boolean }

local BLEND = 0.28 -- seconds in and out
local WALKING = 3 -- studs per second: whoever walks off has stopped
local CAMERA_BACK, CAMERA_UP = 7.5, 0.9
-- Which limb a joint sits in.
local LIMBS: { [string]: string } = {
	RightShoulder = "RightUpperArm",
	RightElbow = "RightLowerArm",
	RightWrist = "RightHand",
	LeftShoulder = "LeftUpperArm",
	LeftElbow = "LeftLowerArm",
	LeftWrist = "LeftHand",
	Neck = "Head",
	Waist = "UpperTorso",
}

local Emotes = {}

local player = Players.LocalPlayer
local playing: { [Player]: Playing } = {}
local own: Own?

local function turn(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

-- 0 before `from`, 1 after `to`, soft in between.
local function ease(t: number, from: number, to: number): number
	local x = math.clamp((t - from) / (to - from), 0, 1)
	return x * x * (3 - 2 * x)
end

-- An arm by the three angles of its shoulder and the bend of its elbow. Angles are for the right one, the left mirrors them.
type Arm = { number }
local function arm(pose: Pose, side: "Left" | "Right", a: Arm, b: Arm?, blend: number?, wrist: number?)
	local q = table.clone(a)
	if b then
		for index, value in b do
			q[index] += (value - q[index]) * (blend or 0)
		end
	end
	local way = if side == "Right" then 1 else -1
	pose[side .. "Shoulder"] = turn(q[1], q[2] * way, q[3] * way)
	pose[side .. "Elbow"] = turn(q[4], 0, 0)
	pose[side .. "Wrist"] = turn(wrist or 0, 0, 0)
end

-- Worked out for the outfit's own arms (assets/source/character).
local WAVE, SALUTE = { 79, 9, 68, 85 }, { 50, 33, 70, 114 }
local FIST_LOW, FIST_HIGH = { 84, 24, 66, 80 }, { 103, 45, 57, 48 }
local HOLD, TAP, TAP_OFF = { 5, 56, 17, 97 }, { 19, 55, 12, 86 }, { 21, 48, 14, 97 }
local WARM, BLOW = { -3, 53, 23, 98 }, { 18, 54, 22, 114 }

local TAPS = { 0.75, 1.0, 1.25, 2.55, 2.75 }

local EMOTES: { [string]: Emote } = {
	EmoteWave = {
		seconds = 2.6,
		sounds = { { 0, "Cloth" }, { 2.2, "Cloth" } },
		pose = function(t)
			local pose: Pose = {}
			local swing = math.sin(t * 2 * math.pi * 1.7) * ease(t, 0.25, 0.5)
			arm(pose, "Right", { WAVE[1], WAVE[2], WAVE[3] - 5 * swing, WAVE[4] + 21 * swing }, nil, nil, 10 * swing)
			pose.Neck = turn(2, 0, -6 + 2 * swing)
			pose.Waist = turn(0, 0, -3)
			return pose
		end,
	},
	EmoteSalute = {
		seconds = 2.4,
		sounds = { { 0, "Cloth" }, { 0.2, "StepHard" }, { 1.95, "Cloth" } },
		pose = function(t)
			local pose: Pose = {}
			-- Up a little too far, then still. Down in one cut.
			local over = math.sin(math.clamp((t - 0.22) / 0.25, 0, 1) * math.pi) * 6
			local cut = ease(t, 1.9, 2.15)
			arm(pose, "Right", { SALUTE[1] + over, SALUTE[2], SALUTE[3] + over, SALUTE[4] }, { 62, 12, 24, 40 }, cut)
			arm(pose, "Left", { 2, 0, -4, 4 })
			pose.Neck = turn(5, 0, 0)
			pose.Waist = turn(3, 0, 0)
			return pose
		end,
	},
	EmoteCounter = {
		seconds = 3.8,
		sounds = { { 0, "Cloth" }, { 0.75, "Shell" }, { 1.0, "Shell" }, { 1.25, "Shell" }, { 1.5, "Geiger" }, { 1.72, "Geiger" }, { 1.86, "Geiger" }, { 2.15, "Geiger" }, { 2.55, "Shell" }, { 2.75, "Shell" }, { 2.86, "Geiger" }, { 2.95, "Geiger" }, { 3.03, "Geiger" }, { 3.1, "Geiger" }, { 3.16, "Geiger" }, { 3.22, "Geiger" }, { 3.3, "Geiger" } },
		prop = true,
		pose = function(t)
			local pose: Pose = {}
			local hit = 0
			for _, at in TAPS do
				hit = math.max(hit, 1 - math.abs(t - at) / 0.11)
			end
			-- Between the taps the head comes down to listen.
			local listen = ease(t, 1.35, 1.6) * (1 - ease(t, 2.3, 2.5)) + ease(t, 2.8, 3)
			arm(pose, "Left", { HOLD[1] + 6 * listen, HOLD[2], HOLD[3], HOLD[4] + 8 * listen - 2 * hit })
			arm(pose, "Right", TAP_OFF, TAP, hit)
			pose.Neck = turn(-24 - 5 * listen, -10 * listen, 16 * listen)
			pose.Waist = turn(-5 - 3 * listen, 0, 0)
			return pose
		end,
	},
	EmoteMadeIt = {
		seconds = 2.9,
		sounds = { { 0, "Cloth" }, { 0.3, "Gasp" }, { 0.95, "Cloth" }, { 1.5, "Cloth" }, { 2.6, "Exhale" } },
		pose = function(t)
			local pose: Pose = {}
			-- Three pumps, each a little smaller.
			local pump = math.abs(math.sin(math.clamp((t - 0.25) / 1.65, 0, 1) * 3 * math.pi)) * (1 - 0.18 * t)
			local rest = ease(t, 1.85, 2.2)
			arm(pose, "Right", FIST_LOW, FIST_HIGH, math.max(pump, rest))
			arm(pose, "Left", FIST_LOW, FIST_HIGH, math.max(pump, rest))
			pose.Neck = turn(10 + 14 * rest, 0, 0)
			pose.Waist = turn(4 + 5 * rest - 4 * pump, 0, 0)
			return pose
		end,
	},
	EmoteWarm = {
		seconds = 3.8,
		sounds = { { 0, "Cloth" }, { 0.5, "Cloth" }, { 1.0, "Cloth" }, { 1.75, "Exhale" }, { 2.6, "Cloth" }, { 3.05, "Cloth" } },
		pose = function(t)
			local pose: Pose = {}
			local blow = ease(t, 1.35, 1.65) * (1 - ease(t, 2.3, 2.55))
			local rub = math.sin(t * 2 * math.pi * 2.6) * (1 - blow)
			local shiver = math.sin(t * 2 * math.pi * 9) * 0.7
			for _, side in { "Left", "Right" } :: { "Left" | "Right" } do
				local way = if side == "Right" then rub else -rub
				arm(pose, side, { WARM[1] + 7 * way, WARM[2], WARM[3], WARM[4] - 5 * way }, BLOW, blow)
			end
			pose.Neck = turn(-10 - 14 * blow, 0, shiver)
			pose.Waist = turn(-7 - 4 * blow, shiver, 0)
			return pose
		end,
	},
}

-- A small Geiger counter in the left hand.
local function geiger(hand: BasePart): Model
	local model = Instance.new("Model")
	model.Name = "EmoteProp"
	local function add(size: Vector3, at: CFrame, color: Color3, material: Enum.Material)
		local part = Instance.new("Part")
		part.Size = size
		part.Color = color
		part.Material = material
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.Massless = true
		local offset = CFrame.new(0.13, -0.16, 0) * at
		part.CFrame = hand.CFrame * offset
		local weld = Instance.new("Weld")
		weld.Part0 = hand
		weld.Part1 = part
		weld.C0 = offset
		weld.Parent = part
		part.Parent = model
	end
	add(Vector3.new(0.17, 0.42, 0.28), CFrame.identity, Color3.fromRGB(196, 158, 38), Enum.Material.SmoothPlastic)
	add(Vector3.new(0.18, 0.13, 0.2), CFrame.new(0.005, -0.09, 0), Color3.fromRGB(150, 220, 130), Enum.Material.Neon)
	add(Vector3.new(0.19, 0.03, 0.3), CFrame.new(0, 0.03, 0), Color3.fromRGB(28, 29, 30), Enum.Material.SmoothPlastic)
	add(Vector3.new(0.06, 0.16, 0.06), CFrame.new(0, -0.28, -0.08), Color3.fromRGB(28, 29, 30), Enum.Material.Metal)
	model.Parent = workspace.CurrentCamera -- only this client sees it
	return model
end

-- The own camera ------------------------------------------------------------------------------------------------

local function stepBack(character: Model, root: BasePart)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local camera = workspace.CurrentCamera
	local ahead = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z).Unit
	local aim = root.Position + Vector3.new(0, 0.7, 0)
	local reach = ahead * CAMERA_BACK + ahead:Cross(Vector3.yAxis) * 1.6 + Vector3.new(0, CAMERA_UP, 0)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character :: any, camera }
	local wall = workspace:Raycast(aim, reach, params)
	if wall then
		reach = reach.Unit * math.max(2, (wall.Position - aim).Magnitude - 0.6)
	end
	local body: { [BasePart]: number } = {}
	for _, part in character:GetDescendants() do
		if part:IsA("BasePart") then
			body[part] = part.LocalTransparencyModifier
		end
	end
	own = { body = body, look = camera.CFrame, at = CFrame.lookAt(aim + reach, aim), benched = State.bench }
	if humanoid then
		humanoid.AutoRotate = false -- in first person the body follows the camera, which now looks the other way
	end
	State.set("bench", true) -- the first person camera pauses
end

local function stepIn(character: Model)
	local view = own
	if not view then
		return
	end
	own = nil
	for part, clear in view.body do
		part.LocalTransparencyModifier = clear
	end
	for _, part in workspace.CurrentCamera:GetDescendants() do
		if part:IsA("BasePart") then
			part.LocalTransparencyModifier = 0
		end
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.AutoRotate = true
	end
	State.set("bench", view.benched)
	workspace.CurrentCamera.CFrame = view.look -- the camera script goes on from here
end

-- Playing -------------------------------------------------------------------------------------------------------

local function motor(character: Instance, joint: string): Motor6D?
	local limb = character:FindFirstChild(LIMBS[joint])
	local found = limb and limb:FindFirstChild(joint)
	return if found and found:IsA("Motor6D") then found else nil
end

local function stop(who: Player)
	local show = playing[who]
	if not show then
		return
	end
	playing[who] = nil
	for _, part in show.hidden do
		part.LocalTransparencyModifier = 0
	end
	if show.prop then
		show.prop:Destroy()
	end
	for joint in LIMBS do
		local found = motor(show.character, joint)
		if found then
			found.Transform = CFrame.identity
		end
	end
	if who == player then
		stepIn(show.character)
	end
end

local function begin(who: Player, character: Model, key: string)
	stop(who)
	local emote = EMOTES[key]
	local root = character:FindFirstChild("HumanoidRootPart")
	if not emote or not root or not root:IsA("BasePart") then
		return
	end
	local hidden: { BasePart } = {}
	local held = character:FindFirstChild("HeldWeapon")
	for _, part in (if held then held:GetDescendants() else {}) :: { Instance } do
		if part:IsA("BasePart") then
			table.insert(hidden, part)
		end
	end
	local hand = character:FindFirstChild("LeftHand")
	local show: Playing = {
		character = character,
		emote = emote,
		from = os.clock(),
		heard = 0,
		hidden = hidden,
		prop = if emote.prop and hand and hand:IsA("BasePart") then geiger(hand) else nil,
	}
	if who == player then
		if State.bench or Components.menuOpen() then
			-- A window has the camera or covers the picture: only the others watch.
			playing[who] = show
			return
		end
		stepBack(character, root)
	end
	playing[who] = show
end

local function over(who: Player, show: Playing, t: number): boolean
	local character = show.character
	local root = character:FindFirstChild("HumanoidRootPart")
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if t >= show.emote.seconds or who.Parent ~= Players or who.Character ~= character or not root or not humanoid or humanoid.Health <= 0 then
		return true
	end
	if who == player then
		return humanoid.MoveDirection.Magnitude > 0.1 or Components.menuOpen() and own ~= nil
	end
	local speed = (root :: BasePart).AssemblyLinearVelocity
	return Vector3.new(speed.X, 0, speed.Z).Magnitude > WALKING
end

local function step()
	local now = os.clock()
	for who, show in table.clone(playing) do
		local t = now - show.from
		if over(who, show, t) then
			stop(who)
			continue
		end
		for _, part in show.hidden do
			part.LocalTransparencyModifier = 1
		end
		local due = show.emote.sounds[show.heard + 1]
		if due and t >= due[1] then
			show.heard += 1
			Sfx.play(due[2], { at = show.character:FindFirstChild("HumanoidRootPart"), metres = 7 })
		end
		local weight = ease(t, 0, BLEND) * (1 - ease(t, show.emote.seconds - BLEND, show.emote.seconds))
		for joint, target in show.emote.pose(t) do
			local found = motor(show.character, joint)
			if found then
				found.Transform = found.Transform:Lerp(target, weight)
			end
		end
	end
end

-- Every frame after the first person camera: where it stands while the own character plays an emote.
function Emotes.camera(): CFrame?
	local view = own
	if not view then
		return nil
	end
	for part in view.body do
		part.LocalTransparencyModifier = 0
	end
	local show = playing[player]
	for _, part in (if show then show.hidden else {}) :: { BasePart } do
		part.LocalTransparencyModifier = 1
	end
	-- The first person weapon hangs on the camera.
	local prop = show and show.prop
	for _, part in workspace.CurrentCamera:GetDescendants() do
		if part:IsA("BasePart") and part.Parent ~= prop then
			part.LocalTransparencyModifier = 1
		end
	end
	return view.at
end

local function follow(who: Player)
	local function watch(character: Model)
		stop(who)
		character:GetAttributeChangedSignal("Emote"):Connect(function()
			local value = character:GetAttribute("Emote")
			if type(value) == "string" and who.Character == character then
				begin(who, character, value:split(":")[1])
			end
		end)
	end
	who.CharacterAdded:Connect(watch)
	if who.Character then
		watch(who.Character)
	end
end

function Emotes.start()
	-- After the animations of the frame, and after WeaponFx, which raises the arms of whoever holds a weapon.
	RunService.PreSimulation:Connect(function()
		if next(playing) then
			task.defer(step)
		end
	end)
	Players.PlayerAdded:Connect(follow)
	Players.PlayerRemoving:Connect(stop)
	for _, who in Players:GetPlayers() do
		follow(who)
	end
end

return Emotes
