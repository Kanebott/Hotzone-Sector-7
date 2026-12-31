--!strict
-- The stage of a ride (Config/Travel), far from everything and only on this client: scenery, vehicle, and doubles of
-- those who travel. Where the ride and everybody are is a function of the time alone (TravelStage.pose), so tests and
-- renders can look at any moment. Cinematic runs the camera and calls `update`; `destroy` takes everything away again.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Travel = require(ReplicatedStorage.Shared.Config.Travel)
local Rigs = require(ReplicatedStorage.Shared.Config.WeaponRigs)
local WeaponParts = require(ReplicatedStorage.Shared.Models.WeaponParts)
local Types = require(ReplicatedStorage.Shared.Types)
local SurvivorPose = require("../Models/SurvivorPose")
local Theme = require("../UI/Theme")
local Sfx = require("./Sfx")

export type Mode = "Leave" | "Arrive"
export type Gait = "Stand" | "Walk" | "Hop" | "Sit" | "Hold" -- "Hold": standing in the ride, holding on
export type DollState = {
	cf: CFrame, -- the point stood or sat on, in stage coordinates
	gait: Gait,
	seated: boolean, -- in its place in the ride, moving with it
	sit: number, -- 0 upright .. 1 sitting
	speed: number,
	stride: number,
}
export type State = { ride: CFrame, dolls: { DollState } }
export type Stage = { origin: CFrame, update: (t: number) -> CFrame, destroy: () -> () }

local STRIDE = 1.2 -- radians of the step cycle per stud
local SIT_HOP = 0.4 -- how high the little jump into a seat goes
local TURN = 0.15 -- seconds to face a new way
local STAND = 3 -- root part above the floor, unless the rig says otherwise

local v = Vector3.new
local rad = math.rad

local TravelStage = {}

-- Where everything is ----------------------------------------------------------------------------------------

local function ease(a: number): number
	local t = math.clamp(a, 0, 1)
	return t * t * (3 - 2 * t)
end

-- Smooth through the keys without ever overshooting, so a ride that waits really waits.
local function curve(keys: { Travel.Key }, t: number, read: (Travel.Key) -> number): number
	local count = #keys
	if t <= keys[1].time then
		return read(keys[1])
	elseif t >= keys[count].time then
		return read(keys[count])
	end
	local index = 1
	while t > keys[index + 1].time do
		index += 1
	end
	local function slope(i: number): number
		return (read(keys[i + 1]) - read(keys[i])) / (keys[i + 1].time - keys[i].time)
	end
	local function tangent(i: number): number
		if i == 1 or i == count then
			-- At rest in the boarding place; otherwise still under way.
			local at = keys[i]
			return if at.offset.Magnitude < 1e-3 then 0 else slope(if i == 1 then 1 else count - 1)
		end
		local before, after = slope(i - 1), slope(i)
		return if before * after <= 0 then 0 else 2 * before * after / (before + after)
	end
	local from, to = keys[index], keys[index + 1]
	local long = to.time - from.time
	local a = (t - from.time) / long
	local a2, a3 = a * a, a * a * a
	return (2 * a3 - 3 * a2 + 1) * read(from)
		+ (a3 - 2 * a2 + a) * long * tangent(index)
		+ (-2 * a3 + 3 * a2) * read(to)
		+ (a3 - a2) * long * tangent(index + 1)
end

local function pivotOf(ride: Travel.Ride): CFrame
	return CFrame.new(ride.at) * CFrame.Angles(0, rad(ride.yaw), 0)
end

local function rideAt(way: Travel.Way, pivot: CFrame, t: number): CFrame
	local keys = way.keys
	local offset = v(
		curve(keys, t, function(k)
			return k.offset.X
		end),
		curve(keys, t, function(k)
			return k.offset.Y
		end),
		curve(keys, t, function(k)
			return k.offset.Z
		end)
	)
	local yaw = curve(keys, t, function(k)
		return k.yaw
	end)
	local pitch = curve(keys, t, function(k)
		return k.pitch
	end)
	local roll = curve(keys, t, function(k)
		return k.roll
	end)
	return pivot * CFrame.new(offset) * CFrame.fromEulerAnglesYXZ(rad(pitch), rad(yaw), rad(roll))
end

local function yawOf(direction: Vector3, otherwise: number): number
	if v(direction.X, 0, direction.Z).Magnitude < 0.05 then
		return otherwise
	end
	return math.atan2(-direction.X, -direction.Z)
end

local function turn(from: number, to: number, a: number): number
	return from + ((to - from + math.pi) % (2 * math.pi) - math.pi) * math.clamp(a, 0, 1)
end

type Stretch = { from: Vector3, to: Vector3, seconds: number, hop: number? }

local function standing(at: Vector3, yaw: number): DollState
	return { cf = CFrame.new(at) * CFrame.Angles(0, yaw, 0), gait = "Stand", seated = false, sit = 0, speed = 0, stride = 0 }
end

-- Along the parts, `t` seconds after setting off. Nil once they are all behind.
local function along(parts: { Stretch }, t: number, yaw: number): (DollState?, number)
	local walked = 0
	for _, part in parts do
		local way = part.to - part.from
		local heading = yawOf(way, yaw)
		if t < part.seconds then
			local a = t / part.seconds
			local hop = part.hop
			local at = part.from:Lerp(part.to, a) + v(0, if hop then 4 * hop * a * (1 - a) else 0, 0)
			local state = standing(at, turn(yaw, heading, t / TURN))
			state.gait = if hop then "Hop" else "Walk"
			state.speed = if hop then 0 else way.Magnitude / part.seconds
			state.stride = (walked + (if hop then 0 else way.Magnitude * a)) * STRIDE
			return state, heading
		end
		t -= part.seconds
		walked += if part.hop then 0 else way.Magnitude
		yaw = heading
	end
	return nil, yaw
end

local function seated(seat: Travel.Seat, rideCf: CFrame): DollState
	local sitting = seat.pose == "Sit"
	return {
		cf = rideCf * CFrame.new(seat.at) * CFrame.Angles(0, rad(seat.yaw), 0),
		gait = if sitting then "Sit" else "Hold",
		seated = true,
		sit = if sitting then 1 else 0,
		speed = 0,
		stride = 0,
	}
end

local function boarding(ride: Travel.Ride, index: number, t: number, pivot: CFrame, rideCf: CFrame): DollState
	local spot, legs, seat = ride.spots[index], ride.routes[index], ride.seats[index]
	local first = yawOf(legs[1].to - spot, 0)
	local after = t - ride.starts[index]
	if after < 0 then
		return standing(spot, first)
	end
	local parts: { Stretch } = {}
	local from = spot
	for _, leg in legs do
		local seconds = if leg.hop then ride.hopSeconds else (leg.to - from).Magnitude / ride.walkSpeed
		table.insert(parts, { from = from, to = leg.to, seconds = seconds, hop = leg.hop })
		from = leg.to
	end
	local state, yaw = along(parts, after, first)
	if state then
		return state
	end
	for _, part in parts do
		after -= part.seconds
	end
	if after >= ride.hopSeconds then
		return seated(seat, rideCf)
	end
	-- Into the seat: a small jump, turning and sitting down on the way.
	local a = after / ride.hopSeconds
	local goal = seated(seat, pivot)
	local at = from:Lerp(goal.cf.Position, a) + v(0, 4 * SIT_HOP * a * (1 - a), 0)
	local hopping = standing(at, turn(yaw, rad(ride.yaw + seat.yaw), a))
	hopping.gait = "Hop"
	hopping.sit = goal.sit * ease(a)
	return hopping
end

local function leaving(ride: Travel.Ride, index: number, count: number, t: number, pivot: CFrame, rideCf: CFrame): DollState
	local spot, legs, seat = ride.spots[index], ride.routes[index], ride.seats[index]
	local start = ride.out + (count - index) * Travel.ArriveGap -- the last in is the first out
	local after = t - start
	if after < 0 then
		return seated(seat, rideCf)
	end
	local goal = seated(seat, pivot)
	local from = legs[#legs].to
	local yaw = rad(ride.yaw + seat.yaw)
	if after < ride.hopSeconds then
		local a = after / ride.hopSeconds
		local at = goal.cf.Position:Lerp(from, a) + v(0, 4 * SIT_HOP * a * (1 - a), 0)
		local hopping = standing(at, turn(yaw, yawOf(from - goal.cf.Position, yaw), a))
		hopping.gait = "Hop"
		hopping.sit = goal.sit * (1 - ease(a))
		return hopping
	end
	after -= ride.hopSeconds
	local parts: { Stretch } = {}
	local walkLong, hops = 0, ride.hopSeconds
	for i = #legs, 1, -1 do
		local to = if i > 1 then legs[i - 1].to else spot
		local hop = legs[i].hop
		if hop then
			hops += ride.hopSeconds
		else
			walkLong += (to - from).Magnitude
		end
		table.insert(parts, { from = from, to = to, seconds = 0, hop = hop })
		from = to
	end
	-- Quick enough to be out before the scene ends.
	local left = 0
	for _, part in ride.arrive.shots do
		left += part.seconds
	end
	local budget = math.max(0.1, left - start - hops - 0.2)
	local speed = math.clamp(walkLong / budget, ride.walkSpeed, Travel.ArriveMaxSpeed)
	for _, part in parts do
		part.seconds = if part.hop then ride.hopSeconds else (part.to - part.from).Magnitude / speed
	end
	local state, last = along(parts, after, yawOf(parts[1].to - parts[1].from, yaw))
	return state or standing(spot, last)
end

-- Where the ride and the dolls are `t` seconds into the scene, in stage coordinates. `pivot`: the model's own "Pivot",
-- `count`: how many travel.
function TravelStage.pose(map: string, mode: Mode, t: number, pivot: CFrame?, count: number?): State
	local ride = Travel.Maps[map]
	local at = pivot or pivotOf(ride)
	local way = if mode == "Leave" then ride.leave else ride.arrive
	local rideCf = rideAt(way, at, t)
	local dolls = {}
	local many = math.clamp(count or Travel.Seats, 1, Travel.Seats)
	for index = 1, many do
		dolls[index] = if mode == "Leave"
			then boarding(ride, index, t, at, rideCf)
			else leaving(ride, index, many, t, at, rideCf)
	end
	return { ride = rideCf, dolls = dolls }
end

-- Turns of a spinning part: `keys` are { time, turns per second }, straight between them.
local function spun(keys: { { number } }, t: number): number
	local total, last, speed = 0, 0, keys[1][2]
	for _, key in keys do
		local time, goal = key[1], key[2]
		if t <= time then
			local now = speed + (goal - speed) * (if time > last then (t - last) / (time - last) else 1)
			return (total + (speed + now) / 2 * (t - last)) * 2 * math.pi
		end
		total += (speed + goal) / 2 * (time - last)
		last, speed = time, goal
	end
	return (total + speed * (t - last)) * 2 * math.pi
end

-- How far the doors are open, 0..1.
local function open(ride: Travel.Ride, mode: Mode, t: number): number
	local way = if mode == "Leave" then ride.leave else ride.arrive
	local a = ease((t - way.doors.from) / math.max(0.01, way.doors.to - way.doors.from))
	return if mode == "Leave" then 1 - a else a
end

-- Stand-ins --------------------------------------------------------------------------------------------------

local function block(parent: Instance, name: string, size: Vector3, at: CFrame, color: Color3, material: Enum.Material?): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = at
	part.Color = color
	part.Material = material or Enum.Material.Metal
	part.Parent = parent
	return part
end

local function model(parent: Instance, name: string): Model
	local made = Instance.new("Model")
	made.Name = name
	made.Parent = parent
	return made
end

-- Until ReplicatedStorage.Travel has the map: a floor, a box of a vehicle with a bed, its doors and what turns.
local function standIn(ride: Travel.Ride): Model
	local root = Instance.new("Model")
	local set = model(root, "Set")
	local ground = Color3.fromRGB(72, 70, 66)
	if ride.water then
		block(set, "Quay", v(56, 2, 120), CFrame.new(33, -1, 0), ground, Enum.Material.Concrete)
		block(set, "Water", v(64, 0.5, 120), CFrame.new(-27, -2, 0), Color3.fromRGB(34, 58, 56), Enum.Material.Glass)
	else
		block(set, "Floor", v(120, 1, 120), CFrame.new(0, -0.5, 0), ground, Enum.Material.Concrete)
	end
	local body = model(root, "Ride")
	local pivot = pivotOf(ride)
	local function add(name: string, size: Vector3, at: CFrame, color: Color3, parent: Instance?): Part
		return block(parent or body, name, size, pivot * at, color)
	end
	local mark = add("Pivot", v(1, 1, 1), CFrame.identity, ride.color)
	mark.Transparency = 1
	local wide, long, deck = ride.size.X, ride.size.Z, ride.floor
	add("Deck", v(wide, 0.6, long), CFrame.new(0, deck - 0.3, 0), ride.color)
	add("Wall", v(0.3, 1.4, long), CFrame.new(-wide / 2, deck + 0.7, 0), ride.color)
	add("Cab", v(wide, math.min(5, ride.size.Y - deck), 2), CFrame.new(0, deck + math.min(5, ride.size.Y - deck) / 2, -long / 2), ride.color)
	for _, seat in ride.seats do
		if seat.pose == "Sit" and seat.at.Y - deck > 0.4 then
			local high = seat.at.Y - deck
			add("Bench", v(1.6, high, 1.8), CFrame.new(seat.at.X, deck + high / 2, seat.at.Z), Color3.fromRGB(56, 44, 34))
		end
	end
	for name, door in ride.doors do
		local group = model(body, name)
		add("Panel", door.size, CFrame.new(door.middle), ride.color:Lerp(Color3.new(), 0.25), group)
		local axis = add("Axis", v(0.2, 0.2, 0.2), CFrame.new(door.hinge), ride.color, group)
		if name == "DoorTail" then
			axis.CFrame = pivot * CFrame.new(door.hinge) * CFrame.Angles(0, 0, -math.pi / 2) -- hinge across
		end
		axis.Transparency = 1
	end
	-- What turns: the helicopter's rotors, otherwise wheels.
	local function turning(name: string, size: Vector3, at: Vector3, axis: CFrame)
		local group = model(body, name)
		add("Blade", size, CFrame.new(at), Color3.fromRGB(30, 30, 32), group)
		local mid = add("Axis", v(0.2, 0.2, 0.2), CFrame.new(at) * axis, ride.color, group)
		mid.Transparency = 1
	end
	if ride.spins.SpinRotor then
		turning("SpinRotor", v(30, 0.2, 1.2), v(0, ride.size.Y + 0.8, 0), CFrame.identity)
		turning("SpinTail", v(0.2, 4.5, 0.5), v(1, 5, long / 2 + 5), CFrame.Angles(0, 0, -math.pi / 2))
		add("Boom", v(1.6, 1.6, 10), CFrame.new(0, 5, long / 2 + 2), ride.color)
	elseif not ride.water and ride.vehicle ~= "Freight container" then
		local radius = ride.wheel
		local index = 0
		for _, x in { -wide / 2, wide / 2 } do
			for _, z in { -long / 2 + 3, long / 2 - 3 } do
				index += 1
				turning(`SpinWheel{index}`, v(1.2, radius * 1.6, radius * 1.6), v(x, radius, z), CFrame.Angles(0, 0, -math.pi / 2))
			end
		end
	elseif ride.vehicle == "Freight container" then
		add("Cable", v(0.4, 30, 0.4), CFrame.new(0, ride.size.Y + 15, 0), Color3.fromRGB(30, 30, 32))
		add("Roof", v(wide, 0.4, long), CFrame.new(0, ride.size.Y, 0), ride.color)
	end
	return root
end

-- The map's own model, if it is complete enough to use.
local function source(map: string, ride: Travel.Ride): (Model, BasePart)
	local folder = ReplicatedStorage:FindFirstChild("Travel")
	local found = folder and folder:FindFirstChild(map)
	local body = found and found:FindFirstChild("Ride")
	local mark = body and body:FindFirstChild("Pivot", true)
	if found and found:IsA("Model") and mark and mark:IsA("BasePart") then
		local copy = found:Clone()
		return copy, (copy:FindFirstChild("Ride") :: Instance):FindFirstChild("Pivot", true) :: BasePart
	end
	local made = standIn(ride)
	return made, (made:FindFirstChild("Ride") :: Instance):FindFirstChild("Pivot") :: BasePart
end

-- Dolls ------------------------------------------------------------------------------------------------------

type Doll = {
	model: Model,
	joints: { [string]: SurvivorPose.Joint },
	motors: { [string]: Motor6D },
	stand: number, -- root above the floor
	hip: number, -- hip joint seen from the root's middle
	gun: string,
	palm: Vector3,
}

local function original(): Model?
	local starter = StarterPlayer:FindFirstChild("StarterCharacter")
	if starter and starter:IsA("Model") then
		return starter:Clone()
	end
	local character = Players.LocalPlayer.Character
	if not character then
		return nil
	end
	local before = character.Archivable
	character.Archivable = true
	local copy = character:Clone()
	character.Archivable = before
	return copy
end

local function plain(): Model
	local made = Instance.new("Model")
	local cloth = Color3.fromRGB(70, 76, 58)
	local root = block(made, "HumanoidRootPart", v(2, 2, 1), CFrame.new(), cloth, Enum.Material.Fabric)
	root.Transparency = 1
	block(made, "Torso", v(2, 4, 1), CFrame.new(0, -0.8, 0), cloth, Enum.Material.Fabric)
	block(made, "Head", v(1.2, 1.2, 1.2), CFrame.new(0, 1.8, 0), Color3.fromRGB(196, 156, 122), Enum.Material.SmoothPlastic)
	return made
end

local function gunFor(member: Types.TravelMember): string
	if member.gun and Rigs[member.gun] then
		return member.gun
	end
	local player = Players:GetPlayerByUserId(member.id)
	local held = player and player.Character and player.Character:FindFirstChild("HeldWeapon")
	local id = held and held:GetAttribute("Weapon")
	return if type(id) == "string" and Rigs[id] then id else "AssaultRifle"
end

local function hold(doll: Model, hand: BasePart, id: string, palm: Vector3)
	local grip = CFrame.new(palm) * CFrame.Angles(-math.pi / 2, 0, 0)
	local gun = model(doll, "HeldWeapon")
	for _, placed in WeaponParts.build(id, nil, false, nil) do
		local offset = grip * placed.at
		placed.part.Anchored = false
		placed.part.CFrame = hand.CFrame * offset
		local weld = Instance.new("Weld")
		weld.Part0 = hand
		weld.Part1 = placed.part
		weld.C0 = offset
		weld.Parent = placed.part
		placed.part.Parent = gun
	end
end

local function nameTag(root: BasePart, name: string, own: boolean)
	local board = Instance.new("BillboardGui")
	board.Name = "Tag"
	board.Adornee = root
	board.Size = UDim2.fromOffset(160, 20)
	board.StudsOffsetWorldSpace = v(0, 3.4, 0)
	board.AlwaysOnTop = true
	board.LightInfluence = 0
	local text = Instance.new("TextLabel")
	text.BackgroundTransparency = 1
	text.Size = UDim2.fromScale(1, 1)
	text.Font = Theme.Title
	text.TextSize = 15
	text.Text = name
	text.TextColor3 = if own then Theme.Yellow else Theme.Text
	text.TextStrokeTransparency = 0.4
	text.Parent = board
	board.Parent = root
end

local function makeDoll(member: Types.TravelMember, parent: Instance): Doll
	local made = original()
	if not made or not made:FindFirstChild("HumanoidRootPart") then
		made = plain()
	end
	local body = made :: Model
	body.Name = `Doll{member.id}`
	local root = body:FindFirstChild("HumanoidRootPart") :: BasePart
	body.PrimaryPart = root
	local old = body:FindFirstChild("HeldWeapon")
	if old then
		old:Destroy()
	end
	local joints, motors = {}, {}
	for _, object in body:GetDescendants() do
		if object:IsA("Motor6D") and object.C0 and object.C1 then
			joints[object.Name] = { C0 = object.C0, C1 = object.C1 }
			motors[object.Name] = object
		end
	end
	local rigged = next(motors) ~= nil
	for _, object in body:GetDescendants() do
		if object:IsA("BaseScript") or object:IsA("Animator") or object:IsA("Sound") or object:IsA("ForceField") then
			object:Destroy()
		elseif object:IsA("BasePart") then
			-- Jointed parts follow the anchored root; loose ones are moved with the model.
			object.Anchored = not rigged or object == root
			object.CanCollide = false
			object.CanTouch = false
			object.CanQuery = false
			object.LocalTransparencyModifier = 0
		end
	end
	local humanoid = body:FindFirstChildOfClass("Humanoid")
	local stand = STAND
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		humanoid.EvaluateStateMachine = false
		if humanoid.RigType == Enum.HumanoidRigType.R15 then
			stand = math.clamp(root.Size.Y / 2 + humanoid.HipHeight, 2, 4.5)
		end
	end
	-- The same face as they wear now.
	local player = Players:GetPlayerByUserId(member.id)
	local worn = player and player.Character
	if worn then
		for _, part in body:GetChildren() do
			if part:IsA("BasePart") and part.Name:match("^Face") then
				local same = worn:FindFirstChild(part.Name)
				if same and same:IsA("BasePart") then
					part.Transparency = same.Transparency
				end
			end
		end
	end
	local hip = -0.8
	local rootJoint, rightHip = joints.Root, joints.RightHip
	if rootJoint and rightHip then
		hip = (rootJoint.C0 * rootJoint.C1:Inverse()):PointToWorldSpace(rightHip.C0.Position).Y
	end
	local gun = gunFor(member)
	local hand = body:FindFirstChild("RightHand")
	local palm = hand and hand:GetAttribute("Palm")
	local at = if typeof(palm) == "Vector3" then palm else v(0, -0.3, -0.1)
	if hand and hand:IsA("BasePart") then
		hold(body, hand, gun, at)
	end
	nameTag(root, member.name, member.id == Players.LocalPlayer.UserId)
	body.Parent = parent
	return { model = body, joints = joints, motors = motors, stand = stand, hip = hip, gun = gun, palm = at }
end

local function angles(x: number, y: number?, z: number?): CFrame
	return CFrame.fromEulerAnglesYXZ(rad(x), rad(y or 0), rad(z or 0))
end

-- Arms as SurvivorPose holds the gun; legs walking, sitting or braced.
local function pose(doll: Doll, state: DollState, t: number)
	if next(doll.motors) == nil then
		return
	end
	local rig = Rigs[doll.gun]
	local gait = state.gait
	local turns = SurvivorPose.solve({
		joints = doll.joints,
		floor = -doll.stand,
		low = 0,
		speed = state.speed,
		stride = state.stride,
		clock = t,
		hold = rig.grip,
		left = if gait == "Hold" then nil else rig.left, -- that hand is on the rail
		leftAt = rig.leftAt,
		palm = doll.palm,
	})
	local sit = state.sit
	for _, side in { "Right", "Left" } do
		local offset = if side == "Right" then 0 else math.pi
		local hip, knee, ankle = 0, 0, 0
		if gait == "Walk" then
			local phase = state.stride + offset
			local amount = math.clamp(state.speed / 11, 0.6, 1.3)
			hip = 32 * math.sin(phase) * amount
			knee = -(6 + 52 * math.max(0, math.cos(phase)) * amount)
			ankle = -(hip + knee) * 0.6
		elseif gait == "Hop" then
			hip, knee, ankle = 42, -72, 20
		elseif gait == "Hold" then
			hip, knee, ankle = if side == "Right" then 8 else -8, -10, 2
		end
		-- Sitting down blends over whatever the legs did.
		turns[side .. "Hip"] = angles(hip + (88 - hip) * sit, 0, if side == "Right" then 4 * sit else -4 * sit)
		turns[side .. "Knee"] = angles(knee + (-86 - knee) * sit)
		turns[side .. "Ankle"] = angles(ankle * (1 - sit))
	end
	if gait == "Walk" then
		turns.Root = CFrame.new(0, math.abs(math.cos(state.stride)) * 0.14 - 0.07, 0)
	elseif gait == "Hold" then
		turns.LeftShoulder = angles(148, 0, -12)
		turns.LeftElbow = angles(24)
		turns.LeftWrist = CFrame.identity
	end
	for name, motor in doll.motors do
		motor.Transform = turns[name] or CFrame.identity
	end
end

-- The stage --------------------------------------------------------------------------------------------------

-- Own player first, then the own squad, then whoever else departs: four at most.
function TravelStage.order(party: { Types.TravelMember }?): { Types.TravelMember }
	local own = Players.LocalPlayer
	local squad = own:GetAttribute("Squad")
	local me: Types.TravelMember = { id = own.UserId, name = own.DisplayName }
	local mates, others = {}, {}
	for _, member in party or {} do
		if member.id == own.UserId then
			me = member
		else
			local player = Players:GetPlayerByUserId(member.id)
			table.insert(if squad and player and player:GetAttribute("Squad") == squad then mates else others, member)
		end
	end
	local list = { me }
	for _, group in { mates, others } do
		for _, member in group do
			if #list < Travel.Seats then
				table.insert(list, member)
			end
		end
	end
	return list
end

type Moving = { part: BasePart, at: CFrame, group: string? } -- `at`: seen from the pivot
type Group = { axis: CFrame, spin: { { number } }?, door: Travel.Door? }

local function groupOf(part: Instance, body: Instance): Instance?
	local found: Instance? = nil
	local current = part.Parent
	while current and current ~= body do
		if current.Name:match("^Spin") or current.Name:match("^Door") then
			found = current
		end
		current = current.Parent
	end
	return found
end

local function still(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	if part.Name == "Pivot" or part.Name == "Axis" then
		part.Transparency = 1
	end
end

function TravelStage.build(map: string, mode: Mode, party: { Types.TravelMember }?): Stage
	local ride = Travel.Maps[map]
	local way = if mode == "Leave" then ride.leave else ride.arrive
	local origin = CFrame.new(Travel.Origin)
	local folder = Instance.new("Folder")
	folder.Name = "TravelStage"

	local made, mark = source(map, ride)
	local pivot = mark.CFrame
	local body = made:FindFirstChild("Ride") :: Instance
	local moving: { Moving } = {}
	local groups: { [string]: Group } = {}
	for _, object in made:GetDescendants() do
		if not object:IsA("BasePart") then
			continue
		end
		still(object)
		if not object:IsDescendantOf(body) then
			object.CFrame = origin * object.CFrame
			continue
		end
		local group = groupOf(object, body)
		local name = if group then group.Name else nil
		if group and name and not groups[name] then
			local axis = group:FindFirstChild("Axis")
			local spin: { { number } }? = nil
			for prefix, keys in ride.spins do
				if name:sub(1, #prefix) == prefix then
					spin = keys
				end
			end
			if axis and axis:IsA("BasePart") then
				groups[name] = { axis = pivot:ToObjectSpace(axis.CFrame), spin = spin, door = ride.doors[name] }
			end
		end
		table.insert(moving, { part = object, at = pivot:ToObjectSpace(object.CFrame), group = name })
	end
	made.Name = map
	made.Parent = folder

	local function carrier(name: string, at: Vector3, onRide: boolean): BasePart
		local part = block(folder, name, v(0.2, 0.2, 0.2), origin * CFrame.new(at), Color3.new())
		still(part)
		part.Transparency = 1
		if onRide then
			table.insert(moving, { part = part, at = CFrame.new(at) })
		end
		return part
	end
	local lamps: { { light: PointLight, lamp: Travel.Lamp } } = {}
	for _, lamp in ride.lamps do
		local light = Instance.new("PointLight")
		light.Color = lamp.color
		light.Range = lamp.range
		light.Brightness = lamp.brightness
		light.Shadows = false
		light.Parent = carrier("Lamp", lamp.at, lamp.ride)
		table.insert(lamps, { light = light, lamp = lamp })
	end
	local clouds: { { emitter: ParticleEmitter, dust: Travel.Dust } } = {}
	for _, dust in way.dust do
		local emitter = Instance.new("ParticleEmitter")
		emitter.Color = ColorSequence.new(dust.color)
		emitter.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, dust.size * 0.5), NumberSequenceKeypoint.new(1, dust.size * 2) })
		emitter.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) })
		emitter.Lifetime = NumberRange.new(0.5, 1.2)
		emitter.Speed = NumberRange.new(dust.rise, dust.rise * 2)
		emitter.SpreadAngle = Vector2.new(70, 70)
		emitter.Rate = 36
		emitter.Enabled = false
		emitter.Parent = carrier("Dust", dust.at, dust.ride)
		table.insert(clouds, { emitter = emitter, dust = dust })
	end

	local dolls: { Doll } = {}
	for index, member in TravelStage.order(party) do
		dolls[index] = makeDoll(member, folder)
	end

	local playing: { Sfx.Playing } = {}
	local nextAt: { number } = {}
	for index, sound in way.sounds do
		nextAt[index] = sound.time
	end
	local steps = 0

	local function update(t: number): CFrame
		local state = TravelStage.pose(map, mode, t, pivot, #dolls)
		local rolled = pivot:ToObjectSpace(state.ride).Z
		local opened = open(ride, mode, t)
		local shift: { [string]: CFrame } = {}
		for name, group in groups do
			local axis, door = group.axis, group.door
			local by = CFrame.identity
			local angle: number? = nil
			if name:match("^Spin") then
				local keys = group.spin
				angle = if keys then spun(keys, t) else (if axis.UpVector.X < 0 then -rolled else rolled) / ride.wheel
			elseif door then
				if door.slide then
					by = CFrame.new(door.slide * opened)
				end
				if door.turn then
					angle = rad(door.turn) * opened
				end
			end
			if angle then
				by = CFrame.new(axis.Position) * CFrame.fromAxisAngle(axis.UpVector, angle) * CFrame.new(-axis.Position)
			end
			shift[name] = by
		end
		local base = origin * state.ride
		local parts, frames = {}, {}
		for index, entry in moving do
			local by = if entry.group then shift[entry.group] else nil
			parts[index] = entry.part
			frames[index] = if by then base * by * entry.at else base * entry.at
		end
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)

		for index, doll in dolls do
			local now = state.dolls[index]
			local height = doll.stand + (0.45 - doll.hip - doll.stand) * now.sit
			doll.model:PivotTo(origin * now.cf * CFrame.new(0, height, 0))
			pose(doll, now, t)
		end
		for _, entry in lamps do
			local lamp = entry.lamp
			entry.light.Enabled = lamp.period <= 0 or (t + lamp.phase) % lamp.period < lamp.period * lamp.duty
		end
		for _, entry in clouds do
			entry.emitter.Enabled = t >= entry.dust.time and t < entry.dust.time + entry.dust.seconds
		end
		for index, sound in way.sounds do
			local due = nextAt[index]
			if t >= due then
				local playingNow = Sfx.play(sound.name, { volume = sound.volume, pitch = sound.pitch })
				if playingNow then
					table.insert(playing, playingNow)
				end
				local again = sound.every and t + sound.every
				nextAt[index] = if again and again < (sound.til or 0) then again else math.huge
			end
		end
		local first = state.dolls[1]
		if first.gait == "Walk" then
			local step = math.floor(first.stride / math.pi)
			if step ~= steps then
				steps = step
				Sfx.play(ride.step, { volume = 0.45 })
			end
		end
		return base
	end

	local function destroy()
		for _, sound in playing do
			sound.stop()
		end
		table.clear(playing)
		folder:Destroy()
	end

	-- Everything in place before the curtain lifts.
	local ok, err = pcall(update, 0)
	if not ok then
		destroy()
		error(err)
	end
	folder.Parent = workspace
	return { origin = origin, update = update, destroy = destroy }
end

return TravelStage
