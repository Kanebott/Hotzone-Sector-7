--!strict
-- How other players look: the gun held in both hands close to the body, and ducking on one knee. Pure maths from the
-- rig's own joints (two-bone reach for arms and legs), so the hands meet the gun and the feet stay on the floor.
-- All places are in studs, -Z is forward. A joint's child stands at parent * C0 * turn * C1:Inverse().

export type Joint = { C0: CFrame, C1: CFrame }
export type Input = {
	joints: { [string]: Joint }, -- by the name of the Motor6D
	floor: number, -- height of the ground under the root part, as seen from its middle (negative)
	low: number, -- 0 standing .. 1 ducked
	speed: number, -- studs per second over the ground
	stride: number, -- radians, one full cycle of steps per 2 pi
	clock: number,
	hold: ("Stock" | "Pistol" | "Fist")?, -- WeaponRigs' grip, or nothing in the hands
	left: ("Support" | "Cup")?,
	leftAt: Vector3?, -- where the left hand goes, seen from the right hand's grip
	palm: Vector3, -- where the grip lies in the right hand
	swing: number?, -- 0..1 while a hand weapon swings
}

local SurvivorPose = {}

local RUNNING = 17 -- studs per second: faster than this the gun is carried across the chest
local KNEEL_STILL = 1 -- below this speed a ducked player rests on one knee

-- A whole R15 body; anything less is left to its own animations.
local NEEDED = {
	"Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow", "LeftWrist",
	"RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle",
}

local v = Vector3.new
local rad = math.rad

local function angles(x: number, y: number?, z: number?): CFrame
	return CFrame.fromEulerAnglesYXZ(rad(x), rad(y or 0), rad(z or 0))
end

local function basis(direction: Vector3, pole: Vector3): CFrame
	local x = direction.Unit
	local y = pole - x * pole:Dot(x)
	y = if y.Magnitude > 1e-4 then y.Unit else x:Cross(Vector3.xAxis).Unit
	return CFrame.fromMatrix(Vector3.zero, x, y, x:Cross(y))
end

-- The turn that lays `rest` along `want`, with the bend of the limb towards `pole`.
local function aim(rest: Vector3, restPole: Vector3, want: Vector3, pole: Vector3): CFrame
	return basis(want, pole) * basis(rest, restPole):Inverse()
end

-- The shortest turn from one direction to another: it adds no roll, so the shoulder pad stays on top of the shoulder.
local function swing(from: Vector3, to: Vector3): CFrame
	local axis = from.Unit:Cross(to.Unit)
	if axis.Magnitude < 1e-4 then
		return CFrame.identity
	end
	return CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(from.Unit:Dot(to.Unit), -1, 1)))
end

-- Turns of two joints so that the third one lands on `goal` (or as near as the limb reaches). `goal` and `pole` are
-- in the space of the parent of the first joint. Returns both turns and the parent's view of the lower limb.
local function reach(
	first: Joint,
	second: Joint,
	third: Joint,
	goal: Vector3,
	pole: Vector3,
	restPole: Vector3,
	loose: boolean? -- a ball joint at the root: the upper limb takes no roll of its own
): (CFrame, CFrame, CFrame)
	local start = first.C0.Position
	local upper = second.C0.Position - first.C1.Position
	local lower = third.C0.Position - second.C1.Position
	local a, b = upper.Magnitude, lower.Magnitude
	local to = goal - start
	local distance = math.clamp(to.Magnitude, math.abs(a - b) + 0.02, a + b - 0.005)
	local ahead = to.Unit
	local along = (a * a - b * b + distance * distance) / (2 * distance)
	local out = math.sqrt(math.max(0, a * a - along * along))
	local side = pole - ahead * pole:Dot(ahead)
	side = if side.Magnitude > 1e-4 then side.Unit else ahead:Cross(Vector3.xAxis).Unit
	local middle = ahead * along + side * out
	local upperTurn = if loose then swing(upper, middle) else aim(upper, restPole, middle, side)
	local lowerTurn = aim(lower, restPole, ahead * distance - middle, side)
	local bend: CFrame = upperTurn:Inverse() * lowerTurn
	return upperTurn, bend, lowerTurn
end

-- Both arms --------------------------------------------------------------------------------------------------

local function arm(
	turns: { [string]: CFrame },
	joints: { [string]: Joint },
	side: string,
	grip: Vector3, -- where the palm goes, seen from the upper torso
	hand: CFrame, -- how the hand is turned there
	palm: Vector3,
	pole: Vector3
)
	local shoulder, elbow, wrist = joints[side .. "Shoulder"], joints[side .. "Elbow"], joints[side .. "Wrist"]
	local goal = grip - hand:VectorToWorldSpace(palm - wrist.C1.Position)
	local upper, bend, lower = reach(shoulder, elbow, wrist, goal, pole, Vector3.zAxis, true)
	turns[side .. "Shoulder"] = upper
	turns[side .. "Elbow"] = bend
	turns[side .. "Wrist"] = lower:Inverse() * hand
end

-- The farthest the left hand gets along the gun from the grip towards the fore-end.
local function alongGun(joints: { [string]: Joint }, grip: CFrame, leftAt: Vector3): Vector3
	local start = joints.LeftShoulder.C0.Position
	local length = (joints.LeftElbow.C0.Position - joints.LeftShoulder.C1.Position).Magnitude
		+ (joints.LeftWrist.C0.Position - joints.LeftElbow.C1.Position).Magnitude
		+ 0.12 -- the palm sits beyond the wrist
	local share = 1
	while share > 0.3 and (grip:PointToWorldSpace(leftAt * share) - start).Magnitude > length do
		share -= 0.05
	end
	local point: Vector3 = grip:PointToWorldSpace(leftAt * share)
	return point
end

local function hands(turns: { [string]: CFrame }, input: Input, chest: CFrame)
	local joints = input.joints
	local hold = input.hold
	if not hold then
		return
	end
	local breath = math.sin(input.clock * 1.9)
	local running = input.speed > RUNNING
	-- `chest` is how the upper torso is turned; the gun still has to point where the character looks.
	local back = chest:Inverse()
	local weapon: CFrame -- the gun's grip, seen from the upper torso; -Z is the muzzle

	if hold == "Fist" then
		local swing = input.swing
		if swing then
			-- From over the head down to the hip.
			turns.RightShoulder = angles(90 + 80 * math.cos(swing * math.pi), 0, 6)
			turns.RightElbow = angles(20 + 30 * math.sin(swing * math.pi))
			turns.RightWrist = angles(-25 * math.sin(swing * math.pi))
		else
			weapon = back * angles(8 + breath * 2, 8, -10)
			local at = back:PointToWorldSpace(v(0.82, -0.25 + breath * 0.02, -0.72))
			arm(turns, joints, "Right", at, weapon * angles(90), input.palm, v(1, -0.6, 0.6))
		end
		return
	end

	local at: Vector3
	if hold == "Pistol" and input.left == "Cup" then
		at = back:PointToWorldSpace(if running then v(0.35, -0.3, -0.8) else v(0.28, 0.3 + breath * 0.02, -1.15))
		weapon = back * angles(if running then -40 else -3 + breath * 0.6, if running then 20 else 0)
	else
		at = back:PointToWorldSpace(if running then v(0.45, -0.3, -0.62) else v(0.56, 0.02 + breath * 0.02, -0.66))
		weapon = back * angles(if running then 24 else -6 + breath * 0.7, if running then 52 else 6, if running then 8 else 0)
	end
	local gun = CFrame.new(at) * weapon
	arm(turns, joints, "Right", at, weapon * angles(90), input.palm, v(0.45, -1, 0.3))
	if input.left then
		local palm = v(-input.palm.X, input.palm.Y, input.palm.Z)
		if input.left == "Cup" then
			local grip = gun:PointToWorldSpace(v(-0.1, -0.08, 0.02))
			arm(turns, joints, "Left", grip, weapon * angles(90, -30), palm, v(-0.45, -1, 0))
		else
			local grip = alongGun(joints, gun, (input.leftAt or v(0, 0, -1)) + v(-0.06, -0.1, 0))
			arm(turns, joints, "Left", grip, weapon * angles(75, -55, -20), palm, v(-0.35, -1, 0))
		end
	end
end

-- Returns the turn of every joint this pose decides. Legs are only there while ducking; the caller blends them over
-- the walking animation by `input.low`.
function SurvivorPose.solve(input: Input): { [string]: CFrame }
	local joints = input.joints
	local turns: { [string]: CFrame } = {}
	for _, name in NEEDED do
		if not joints[name] then
			return turns
		end
	end
	local low = input.low
	local moving = math.clamp((input.speed - KNEEL_STILL) / 3, 0, 1)
	local armed = input.hold == "Stock" or input.hold == "Pistol"

	-- Shoulders turned a little so that the left hand gets to the fore-end, and tipped forward when ducked.
	local blade = if input.hold == "Stock" then -24 elseif armed then -6 else 0
	local lean = -16 * low
	local chest = CFrame.identity
	if armed or low > 0 then
		turns.Waist = angles(lean, blade)
		turns.Neck = angles(-lean * 0.9, -blade)
		chest = turns.Waist
	end
	hands(turns, input, chest)

	if low <= 0 then
		return turns
	end

	-- The body rides a little higher while creeping, or the knees would have nowhere to go.
	local bob = math.abs(math.sin(input.stride)) * 0.08 * moving
	turns.Root = CFrame.new(0, 0.3 * moving + bob, 0.12) * angles(-4)
	local pelvis = joints.Root.C0 * turns.Root * joints.Root.C1:Inverse()

	for _, side in { "Right", "Left" } do
		local way = if side == "Right" then 1 else -1
		local hip, knee, ankle = joints[side .. "Hip"], joints[side .. "Knee"], joints[side .. "Ankle"]
		local socket = pelvis:PointToWorldSpace(hip.C0.Position)
		-- Where the ankle is above the ground on a straight, standing leg.
		local sole = 0.29
		-- Still: left foot out in front, right knee on the ground. Creeping: short low steps.
		local still = if side == "Right" then v(socket.X + 0.05, sole + 0.17, 0.34) else v(socket.X - 0.12, sole, -0.82)
		local phase = input.stride + (if side == "Right" then 0 else math.pi)
		local step = v(socket.X + 0.08 * way, sole + math.max(0, math.cos(phase)) * 0.28, 0.12 - math.sin(phase) * 0.55)
		local foot = still:Lerp(step, moving)
		local goal = pelvis:PointToObjectSpace(v(foot.X, input.floor + foot.Y, foot.Z))
		local pole = pelvis:VectorToObjectSpace(v(way * 0.22, if side == "Right" then -0.35 * (1 - moving) else 0, -1))
		local upper, bend, lower = reach(hip, knee, ankle, goal, pole, -Vector3.zAxis)
		turns[side .. "Hip"] = upper
		turns[side .. "Knee"] = bend
		-- The foot stays flat on the ground; the kneeling one stands on its toes.
		local tiptoe = if side == "Right" then -55 * (1 - moving) else 0
		turns[side .. "Ankle"] = (pelvis.Rotation * lower):Inverse() * angles(tiptoe, -8 * way)
	end
	return turns
end

return SurvivorPose
