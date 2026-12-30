--!strict
-- Animation from code: bone rotations (degrees) from the state, the steps and the time in that state.
-- X tilts up or swings a limb forward, Y turns left, Z rolls; see MutantRigs.
export type Pose = { [string]: Vector3 }
export type Motion = {
	state: string,
	phase: number, -- radians, one full cycle of steps per 2 pi
	speed: number, -- 0..1, how much the legs swing
	time: number, -- seconds in this state
	clock: number,
	variant: number?, -- attacks take turns between two swings
}

local v = Vector3.new
local sin, cos, max = math.sin, math.cos, math.max
local PI = math.pi

local function ease(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- 0 before `from`, 1 after `to`.
local function ramp(time: number, from: number, to: number): number
	return ease((time - from) / (to - from))
end

-- Both sides: x of the right and of the left, y and z mirrored.
local function pair(pose: Pose, name: string, right: number, left: number, y: number?, z: number?)
	pose[name .. "R"] = v(right, y or 0, z or 0)
	pose[name .. "L"] = v(left, -(y or 0), -(z or 0))
end

local function random(n: number): number
	local x = sin(n * 127.1) * 43758.5453
	return (x - math.floor(x)) * 2 - 1
end

-- Holds still, then snaps to a new angle: heads that listen do not move smoothly.
local function snap(clock: number, every: number, quick: number): number
	local n = math.floor(clock / every)
	return random(n - 1) + (random(n) - random(n - 1)) * ease((clock / every - n) * every / quick)
end

-- One leg while walking: thigh and knee for a point in the cycle.
local function walk(phase: number, swing: number, lift: number): (number, number)
	return sin(phase) * swing, -max(0, cos(phase)) * lift
end

local Poses: { [string]: (Motion) -> (Pose, Vector3, boolean) } = {}

-- Second result: X tilt in degrees, Y height in studs, Z roll in degrees of the whole body.
-- Third result: true while the feet keep it on the ground, false in the air or below it.
function Poses.BlindOne(motion: Motion): (Pose, Vector3, boolean)
	local state, time, clock = motion.state, motion.time, motion.clock
	local breath = sin(clock * 2.4)
	local pose: Pose = {}
	local twitch = if random(math.floor(clock * 11)) > 0.8 then random(math.floor(clock * 23)) * 7 else 0
	if state == "Run" then
		-- On all fours, front and back pair in turn.
		local a, b = motion.phase, motion.phase + PI * 0.85
		local flex = sin(a + 0.6) * 9
		pose.hips = v(-46 + flex, 0, 0)
		pose.spine = v(-6 - flex, 0, 0)
		pose.chest = v(-8 - flex, 0, sin(a) * 5)
		pose.neck = v(26, 0, 0)
		pose.head = v(30 + flex * 0.5, twitch * 0.5, twitch)
		pose.jaw = v(4 + breath * 4, 0, 0)
		local armR, elbowR = walk(b, 40, 34)
		local armL, elbowL = walk(b + 0.5, 40, 34)
		pair(pose, "arm", 50 + armR, 50 + armL, 0, 4)
		pair(pose, "fore", 12 - elbowR * 0.6, 12 - elbowL * 0.6)
		pair(pose, "hand", 20 - armR * 0.5, 20 - armL * 0.5)
		local legR, kneeR = walk(a, 40, 58)
		local legL, kneeL = walk(a + 0.45, 40, 58)
		pair(pose, "leg", 52 + legR, 52 + legL, 0, 5)
		pair(pose, "shin", -14 + kneeR, -14 + kneeL)
		pair(pose, "foot", 4 - legR * 0.4, 4 - legL * 0.4)
		return pose, v(0, max(0, sin(a - 0.5)) * 0.35, 0), true
	end

	-- A shuffle: the right leg drags.
	local s = motion.speed
	local legR, kneeR = walk(motion.phase, 15 * s, 18 * s)
	local legL, kneeL = walk(motion.phase + PI, 27 * s, 42 * s)
	local listen = if state == "Idle" then snap(clock, 1.7, 0.16) else snap(clock, 2.6, 0.3) * 0.5
	pose.hips = v(-3 * s, legL * 0.25, sin(motion.phase) * 4 * s)
	pose.spine = v(-breath, 0, -sin(motion.phase) * 3 * s)
	pose.chest = v(breath * 2, -legL * 0.4, -sin(motion.phase) * 4 * s)
	pose.neck = v(-4 + breath, listen * 24, 0)
	pose.head = v(4 + twitch * 0.4, listen * 30, listen * 22 + twitch)
	pose.jaw = v(17 + breath * 4, 0, 0)
	pair(pose, "arm", 4 - legR * 0.5 + breath, 4 - legL * 0.5 + breath, 0, 3)
	pair(pose, "fore", 8 + sin(motion.phase - 0.7) * 7 * s, 8 - sin(motion.phase - 0.7) * 7 * s)
	pair(pose, "hand", sin(clock * 1.3) * 8 + twitch, sin(clock * 1.7) * 8 - twitch)
	pair(pose, "leg", legR + 3 * s, legL + 3 * s)
	pair(pose, "shin", kneeR, kneeL)
	pair(pose, "foot", -(legR + kneeR) * 0.6, -(legL + kneeL) * 0.6)

	if state == "Attack" then
		-- The blow lands at 0.45 s (Config/Mutants), and is followed through.
		if motion.variant == 1 then
			-- Stretches up to its full height, then brings both claws down on the head.
			local up = ramp(time, 0, 0.3) - ramp(time, 0.37, 0.46)
			local down = ramp(time, 0.37, 0.46) - ramp(time, 0.75, 1.1)
			local shiver = sin(clock * 55) * 3 * up
			pose.hips = v(14 * up - 24 * down, 0, 0)
			pose.spine = v(14 * up - 18 * down, shiver, 0)
			pose.chest = v(20 * up - 26 * down, 0, 0)
			pose.neck = v(-4 - 14 * up + 14 * down, 0, 0)
			pose.head = v(-6 * up + 26 * down, shiver * 2, twitch)
			pose.jaw = v(17 - 36 * max(up, down), 0, 0)
			pair(pose, "arm", 4 + 168 * up + 62 * down, 4 + 160 * up + 56 * down, 0, 26 * up - 10 * down)
			pair(pose, "fore", 8 + 46 * up - 4 * down, 8 + 50 * up - 4 * down)
			pair(pose, "hand", 40 * up - 38 * down, 40 * up - 38 * down)
			pair(pose, "leg", -8 * up + 34 * down, -8 * up + 20 * down)
			pair(pose, "shin", -44 * down, -40 * down)
		else
			-- Winds up far out to the right and tears across.
			local wind = ramp(time, 0, 0.3) - ramp(time, 0.35, 0.49)
			local cut = ramp(time, 0.35, 0.49) - ramp(time, 0.72, 1.1)
			pose.hips = v(6 * wind - 12 * cut, -16 * wind + 18 * cut, 0)
			pose.spine = v(4 * wind - 8 * cut, -20 * wind + 24 * cut, 0)
			pose.chest = v(8 * wind - 14 * cut, -26 * wind + 34 * cut, 10 * wind - 14 * cut)
			pose.neck = v(-4, 24 * wind - 26 * cut, 0)
			pose.head = v(6 + 12 * cut, 28 * wind - 34 * cut, -20 * wind + 24 * cut + twitch)
			pose.jaw = v(17 - 30 * max(wind, cut), 0, 0)
			pose.armR = v(4 + 72 * wind + 98 * cut, -30 * wind + 36 * cut, 3 + 92 * wind - 42 * cut)
			pose.foreR = v(8 + 52 * wind + 6 * cut, 0, 0)
			pose.handR = v(34 * wind - 30 * cut, 0, 0)
			pose.armL = v(4 - 22 * wind + 30 * cut, 0, -3 - 26 * wind - 34 * cut)
			pose.foreL = v(8 + 40 * wind + 34 * cut, 0, 0)
			pair(pose, "leg", -6 * wind + 30 * cut, 10 * wind - 8 * cut)
			pair(pose, "shin", -10 * wind - 30 * cut, -12 * cut)
		end
	elseif state == "Shriek" then
		-- Fills its lungs, then screams with the whole body.
		local gasp = ramp(time, 0, 0.4) - ramp(time, 0.42, 0.52)
		local scream = ramp(time, 0.42, 0.52) - ramp(time, 1.35, 1.6)
		local shake = sin(clock * 71) * 2.6 * scream
		-- Then it cocks its head and listens.
		local listen = ramp(time, 1.6, 2)
		pose.hips = v(-10 * gasp + 8 * scream, 0, shake * 0.5)
		pose.spine = v(-10 * gasp + 9 * scream, 0, 0)
		pose.chest = v(-12 * gasp + 18 * scream, shake, 0)
		pose.neck = v(-10 * gasp + 16 * scream, 18 * listen, 0)
		pose.head = v(-14 * gasp + 20 * scream + shake, shake * 1.5 + 24 * listen, shake + 20 * listen)
		pose.jaw = v(17 - 5 * gasp - 32 * scream, 0, 0)
		pair(pose, "arm", 10 - 26 * scream, 10 - 26 * scream, 0, 8 * gasp + 42 * scream)
		pair(pose, "fore", 8 + 24 * gasp + 20 * scream, 8 + 24 * gasp + 20 * scream)
		pair(pose, "hand", -30 * scream + shake * 2, -30 * scream - shake * 2)
		pair(pose, "leg", 12 * gasp - 6 * scream, 12 * gasp - 6 * scream, 0, 5 * scream)
		pair(pose, "shin", -14 * gasp, -14 * gasp)
	elseif state == "Dead" then
		local fall = ramp(time, 0, 0.55)
		pose = {
			spine = v(-10, 0, 4),
			chest = v(-12, 10, 0),
			neck = v(-6, 14, 0),
			head = v(6, 18, 14),
			jaw = v(-6, 0, 0),
		}
		pose.armR, pose.armL = v(52 * fall, 0, -34 * fall), v(62 * fall, 0, 30 * fall)
		pose.foreR, pose.foreL = v(24 * fall, 0, -14 * fall), v(46 * fall, 0, 22 * fall)
		pair(pose, "leg", 58 * fall, 22 * fall)
		pair(pose, "shin", -64 * fall, -30 * fall)
	end
	return pose, v(0, 0, 0), true
end

function Poses.PackHunter(motion: Motion): (Pose, Vector3, boolean)
	local state, time, clock = motion.state, motion.time, motion.clock
	local breath = sin(clock * 5)
	local pose: Pose = {}
	pose.tail = v(-8 + sin(clock * 1.9) * 5, sin(clock * 2.3) * 12, 0)
	pose.tail2 = v(6, sin(clock * 2.3 - 0.9) * 18, 0)
	if state == "Run" then
		-- Gathers, then stretches out; the back does half the work.
		local a = motion.phase
		local flex = sin(a + 0.9)
		pose.hips = v(-flex * 11, 0, 0)
		pose.chest = v(flex * 17, 0, 0)
		pose.neck = v(-14 - flex * 12, 0, 0)
		pose.head = v(8 + flex * 8, 0, 0)
		pose.jaw = v(-4 + breath * 5, 0, 0)
		local frontR, wristR = walk(a + PI, 48, 72)
		local frontL, wristL = walk(a + PI + 0.55, 48, 72)
		pair(pose, "front", frontR + 6, frontL + 6)
		pair(pose, "frontLow", wristR, wristL)
		pair(pose, "frontPaw", -wristR * 0.3 - frontR * 0.4, -wristL * 0.3 - frontL * 0.4)
		local hindR, kneeR = walk(a, 46, 46)
		local hindL, kneeL = walk(a + 0.4, 46, 46)
		pair(pose, "hind", hindR + flex * 9, hindL + flex * 9)
		pair(pose, "hindLow", kneeR, kneeL)
		pair(pose, "hindPaw", -kneeR * 0.8 - hindR * 0.5, -kneeL * 0.8 - hindL * 0.5)
		pose.tail = v(16 - flex * 14, 0, 0)
		return pose, v(0, max(0, sin(a - 0.4)) * 0.5, 0), true
	end

	-- Walking: head low, diagonal pairs.
	local s = motion.speed
	local frontR, wristR = walk(motion.phase, 24 * s, 40 * s)
	local frontL, wristL = walk(motion.phase + PI, 24 * s, 40 * s)
	local hindR, kneeR = walk(motion.phase + PI + 0.5, 24 * s, 26 * s)
	local hindL, kneeL = walk(motion.phase + 0.5, 24 * s, 26 * s)
	local look = if state == "Idle" then snap(clock, 2.2, 0.35) else 0
	pose.hips = v(0, sin(motion.phase) * 3 * s, 0)
	pose.chest = v(breath * 0.8, -sin(motion.phase) * 5 * s, sin(motion.phase) * 3 * s)
	pose.neck = v(-20 + breath * 1.5, look * 26, 0)
	pose.head = v(12, look * 24, look * 9)
	pose.jaw = v(8 + breath * 4, 0, 0)
	pair(pose, "front", frontR, frontL)
	pair(pose, "frontLow", wristR, wristL)
	pair(pose, "frontPaw", -(frontR + wristR) * 0.6, -(frontL + wristL) * 0.6)
	pair(pose, "hind", hindR, hindL)
	pair(pose, "hindLow", kneeR, kneeL)
	pair(pose, "hindPaw", -(hindR + kneeR) * 0.7, -(hindL + kneeL) * 0.7)

	if state == "Howl" then
		local up = ramp(time, 0, 0.45) - ramp(time, 2.1, 2.5)
		local shake = sin(clock * 38) * 1.5 * up
		pose.hips = v(5 * up, 0, 0)
		pose.chest = v(6 * up, 0, 0)
		pose.neck = v(-20 + 58 * up, shake, 0)
		pose.head = v(12 + 26 * up, shake, 0)
		pose.jaw = v(8 - 22 * up, 0, 0)
		pair(pose, "front", -10 * up, -10 * up)
		pair(pose, "hind", -4 * up, -4 * up)
	elseif state == "Attack" then
		-- The blow lands at 0.35 s.
		if motion.variant == 1 then
			-- Rears up on its hind legs and slashes across with a paw.
			local rear = ramp(time, 0, 0.26) - ramp(time, 0.42, 0.72)
			local slash = ramp(time, 0.29, 0.38) - ramp(time, 0.55, 0.8)
			pose.hips = v(4 * rear, -10 * rear + 14 * slash, 0)
			pose.chest = v(10 * rear - 8 * slash, -20 * rear + 30 * slash, 0)
			pose.neck = v(-20 - 6 * rear, 18 * rear - 24 * slash, 0)
			pose.head = v(12 - 8 * rear + 10 * slash, 0, -22 * slash)
			pose.jaw = v(8 - 30 * rear, 0, 0)
			pose.frontR = v(132 * rear - 92 * slash, 0, 40 * rear - 74 * slash)
			pose.frontLowR = v(-46 * rear + 30 * slash, 0, 0)
			pose.frontPawR = v(30 * rear - 40 * slash, 0, 0)
			pose.frontL = v(58 * rear, 0, -10 * rear)
			pose.frontLowL = v(-84 * rear, 0, 0)
			pose.frontPawL = v(30 * rear, 0, 0)
			pair(pose, "hind", -30 * rear, -26 * rear)
			pair(pose, "hindLow", -14 * rear, -10 * rear)
			pair(pose, "hindPaw", 10 * rear, 10 * rear)
			pose.tail = v(-24 * rear, 0, 0)
			return pose, v(32 * rear - 10 * slash, 0.2 * rear, -8 * slash), true
		end
		-- Gathers itself flat, then snaps forward and shakes what it has got hold of.
		local crouch = ramp(time, 0, 0.26) - ramp(time, 0.28, 0.36)
		local bite = ramp(time, 0.28, 0.36) - ramp(time, 0.55, 0.8)
		local shake = sin(clock * 34) * ramp(time, 0.36, 0.42) * bite
		pose.hips = v(-4 * crouch - 3 * bite, 0, 0)
		pose.chest = v(-14 * crouch - 4 * bite, shake * 9, 0)
		pose.neck = v(-20 + 2 * crouch + 8 * bite, shake * 18, 14 * bite)
		pose.head = v(12 + 18 * crouch - 6 * bite, shake * 14, 24 * bite + shake * 16)
		local open = ramp(time, 0.1, 0.3) - ramp(time, 0.34, 0.4)
		pose.jaw = v(4 - 40 * open + 14 * bite, 0, 0)
		pair(pose, "front", 40 * crouch + 36 * bite, 40 * crouch + 16 * bite)
		pair(pose, "frontLow", -78 * crouch - 10 * bite, -78 * crouch - 10 * bite)
		pair(pose, "frontPaw", 40 * crouch - 20 * bite, 40 * crouch)
		pair(pose, "hind", 30 * crouch - 40 * bite, 30 * crouch - 40 * bite)
		pair(pose, "hindLow", -44 * crouch + 18 * bite, -44 * crouch + 18 * bite)
		pair(pose, "hindPaw", 14 * crouch, 14 * crouch)
		pose.tail = v(18 * bite, shake * 14, 0)
		return pose, v(-5 * bite, max(0, sin(math.clamp((time - 0.27) / 0.3, 0, 1) * PI)) * 0.55, 0), true
	elseif state == "Pounce" then
		-- 0.4 s flat on the ground, then half a second through the air (Config/Mutants, Abilities).
		local crouch = ramp(time, 0, 0.3) - ramp(time, 0.4, 0.48)
		local fly = ramp(time, 0.4, 0.5) - ramp(time, 0.82, 0.92)
		local land = ramp(time, 0.82, 0.92) - ramp(time, 1.1, 1.4)
		local wag = sin(clock * 26) * 4 * crouch
		pose.hips = v(-2 * crouch + 8 * fly - 9 * land, wag, 0)
		pose.chest = v(-8 * crouch + 12 * fly - 7 * land, 0, 0)
		pose.neck = v(-20 + 18 * crouch + 14 * fly, 0, 0)
		pose.head = v(12 + 14 * crouch + 16 * fly, 0, 0)
		pose.jaw = v(6 - 6 * crouch - 26 * fly, 0, 0)
		pair(
			pose,
			"front",
			48 * crouch + 72 * fly + 24 * land,
			48 * crouch + 60 * fly + 24 * land,
			0,
			7 * fly
		)
		pair(pose, "frontLow", -96 * crouch + 8 * fly - 50 * land, -96 * crouch + 14 * fly - 50 * land)
		pair(pose, "frontPaw", 48 * crouch + 26 * fly + 26 * land, 48 * crouch + 26 * fly + 26 * land)
		pair(pose, "hind", 42 * crouch - 62 * fly + 24 * land, 42 * crouch - 50 * fly + 24 * land)
		pair(pose, "hindLow", -52 * crouch + 26 * fly - 30 * land, -52 * crouch + 20 * fly - 30 * land)
		pair(pose, "hindPaw", 10 * crouch - 26 * fly + 6 * land, 10 * crouch - 26 * fly + 6 * land)
		pose.tail = v(20 * fly, 0, 0)
		local arc = math.clamp((time - 0.4) / 0.5, 0, 1)
		return pose, v(0, 4 * arc * (1 - arc) * 2, 0), true
	elseif state == "Dead" then
		local fall = ramp(time, 0, 0.5)
		pose = {
			chest = v(-6, 10, 0),
			neck = v(-24, 16, 0),
			head = v(-10, 20, 0),
			jaw = v(-8, 0, 0),
			tail = v(-10, 10, 0),
		}
		pair(pose, "front", 28 * fall, 52 * fall)
		pair(pose, "frontLow", -50 * fall, -24 * fall)
		pair(pose, "hind", 30 * fall, 8 * fall)
		pair(pose, "hindLow", -20 * fall, 10 * fall)
	end
	return pose, v(0, 0, 0), true
end

function Poses.Ripper(motion: Motion): (Pose, Vector3, boolean)
	local state, time, clock = motion.state, motion.time, motion.clock
	local breath = sin(clock * 4)
	local click = if random(math.floor(clock * 9)) > 0.55 then 9 else 0
	local pose: Pose = {}
	if state == "Run" or state == "Sprint" then
		-- Throws itself forward over its blades.
		local wild = if state == "Sprint" then 1 else 0.7
		local a = motion.phase
		local flex = sin(a + 0.9) * wild
		pose.hips = v(-8 - flex * 15, 0, 0)
		pose.spine = v(flex * 13, 0, 0)
		pose.chest = v(-4 + flex * 14, 0, sin(a) * 5 * wild)
		pose.neck = v(4 - flex * 9, 0, 0)
		pose.head = v(12 - flex * 4, 0, 0)
		pair(pose, "jaw", 0, 0, -10 - 14 * wild - click)
		local armR, elbowR = walk(a + PI, 50 * wild, 52 * wild)
		local armL, elbowL = walk(a + PI + 0.6, 50 * wild, 52 * wild)
		pair(pose, "arm", armR + 12, armL + 12, 0, 6)
		pair(pose, "fore", -elbowR * 0.9, -elbowL * 0.9)
		pair(pose, "blade", 14 + elbowR * 0.5, 14 + elbowL * 0.5)
		local legR, kneeR = walk(a, 52 * wild, 40 * wild)
		local legL, kneeL = walk(a + 0.5, 52 * wild, 40 * wild)
		pair(pose, "leg", legR + flex * 10, legL + flex * 10, 0, 4)
		pair(pose, "shin", kneeR, kneeL)
		pair(pose, "foot", -kneeR * 0.6 - legR * 0.35, -kneeL * 0.6 - legL * 0.35)
		pair(pose, "toe", -legR * 0.3, -legL * 0.3)
		return pose, v(0, max(0, sin(a - 0.4)) * 0.7 * wild, 0), true
	end

	-- Stalks upright with folded blades.
	local s = motion.speed
	local legR, kneeR = walk(motion.phase, 24 * s, 30 * s)
	local legL, kneeL = walk(motion.phase + PI, 24 * s, 30 * s)
	local look = snap(clock, 1.3, 0.12) * (if state == "Idle" then 1 else 0.35)
	pose.hips = v(8 - 4 * s, sin(motion.phase) * 5 * s, 0)
	pose.spine = v(4 + breath, 0, 0)
	pose.chest = v(4 + breath * 2, -sin(motion.phase) * 8 * s, 0)
	pose.neck = v(-12, look * 22, 0)
	pose.head = v(-6, look * 30, look * 20)
	pair(pose, "jaw", 0, 0, 9 - click)
	pair(pose, "arm", 14 - legR * 0.3, 14 - legL * 0.3, 0, 5)
	pair(pose, "fore", 34 + breath * 2, 34 - breath * 2)
	pair(pose, "blade", 46 + click * 0.5, 46 - click * 0.5)
	pair(pose, "leg", -10 + legR, -10 + legL)
	pair(pose, "shin", 6 + kneeR, 6 + kneeL)
	pair(pose, "foot", -4 - (legR + kneeR) * 0.6, -4 - (legL + kneeL) * 0.6)

	if state == "Attack" then
		-- The blow lands at 0.3 s.
		if motion.variant == 1 then
			-- One blade from high over the right shoulder down across, then the other comes back the opposite way.
			local first = ramp(time, 0, 0.2) - ramp(time, 0.24, 0.34)
			local cut = ramp(time, 0.24, 0.34) - ramp(time, 0.42, 0.56)
			local back = ramp(time, 0.42, 0.54) - ramp(time, 0.66, 0.9)
			pose.hips = v(8 - 12 * cut - 10 * back, -14 * first + 18 * cut - 16 * back, 0)
			pose.chest = v(4 + 10 * first - 16 * cut - 12 * back, -30 * first + 38 * cut - 36 * back, 12 * first - 14 * cut)
			pose.neck = v(-12 + 10 * cut, 22 * first - 28 * cut + 24 * back, 0)
			pose.head = v(-6 + 10 * cut, 0, -18 * cut + 18 * back)
			pair(pose, "jaw", 0, 0, 9 - 40 * max(first, cut) - 20 * back)
			pose.armR = v(14 + 134 * first + 40 * cut + 20 * back, 30 * cut, 5 + 58 * first - 40 * cut)
			pose.foreR = v(34 - 4 * first - 24 * cut, 0, 0)
			pose.bladeR = v(46 + 24 * first - 46 * cut, 0, 0)
			pose.armL = v(14 + 10 * first + 40 * cut + 92 * back, -30 * back, -5 - 30 * first - 72 * cut + 30 * back)
			pose.foreL = v(34 + 20 * cut - 26 * back, 0, 0)
			pose.bladeL = v(46 - 36 * back, 0, 0)
			pair(pose, "leg", -10 + 30 * cut - 8 * back, -10 - 8 * first + 30 * back)
			pair(pose, "shin", 6 - 16 * cut, 6 - 16 * back)
			return pose, v(0, 0, 0), true
		end
		-- Opens the blades wide and high, then closes them like scissors and falls in behind them.
		local open = ramp(time, 0, 0.22) - ramp(time, 0.25, 0.34)
		local cut = ramp(time, 0.25, 0.34) - ramp(time, 0.55, 0.9)
		pose.hips = v(8 + 8 * open - 20 * cut, 0, 0)
		pose.spine = v(4 + 8 * open - 8 * cut, 0, 0)
		pose.chest = v(4 + 18 * open - 22 * cut, 0, 0)
		pose.neck = v(-12 + 22 * cut, 0, 0)
		pose.head = v(-6 + 14 * open + 14 * cut, 0, sin(clock * 29) * 5 * cut)
		pair(pose, "jaw", 0, 0, 9 - 48 * open - 30 * cut)
		pair(pose, "arm", 14 + 96 * open + 56 * cut, 14 + 96 * open + 70 * cut, 0, 76 * open - 34 * cut)
		pair(pose, "fore", 34 - 18 * open - 12 * cut, 34 - 18 * open - 12 * cut)
		pair(pose, "blade", 46 + 20 * open - 36 * cut, 46 + 20 * open - 36 * cut)
		pair(pose, "leg", -10 - 10 * open + 40 * cut, -10 - 10 * open - 8 * cut)
		pair(pose, "shin", 6 - 24 * cut, 6 - 4 * cut)
	elseif state == "Shriek" then
		-- The warning before a sprint: blades wide, jaws open, then it drops low.
		local rise = ramp(time, 0, 0.22) - ramp(time, 0.45, 0.68)
		local low = ramp(time, 0.45, 0.68)
		local shake = sin(clock * 62) * 3 * rise
		pose.hips = v(8 + 14 * rise - 18 * low, 0, 0)
		pose.spine = v(4 + 10 * rise - 4 * low, 0, 0)
		pose.chest = v(4 + 16 * rise - 6 * low, shake, 0)
		pose.neck = v(-12 + 18 * rise + 16 * low, 0, 0)
		pose.head = v(-6 + 14 * rise + 14 * low, shake * 2, shake)
		pair(pose, "jaw", 0, 0, 9 - 46 * rise - 24 * low)
		pair(pose, "arm", 14 + 30 * rise + 14 * low, 14 + 30 * rise + 14 * low, 0, 58 * rise + 4 * low)
		pair(pose, "fore", 34 - 6 * rise - 34 * low, 34 - 6 * rise - 34 * low)
		pair(pose, "blade", 46 - 34 * low, 46 - 34 * low)
		pair(pose, "leg", -10 - 12 * rise + 30 * low, -10 - 12 * rise + 6 * low)
		pair(pose, "shin", 6 - 18 * low, 6 - 18 * low)
	elseif state == "Tired" then
		-- Hangs on its blades and gasps. This is the moment to shoot.
		local down = ramp(time, 0, 0.35)
		local gasp = sin(clock * 8.5)
		pose.hips = v(-10 * down, 0, 0)
		pose.spine = v(-6 * down + gasp * 3, 0, 0)
		pose.chest = v(-8 * down + gasp * 5, 0, 0)
		pose.neck = v(-26 * down - gasp * 3, 0, 0)
		pose.head = v(-18 * down, 0, sin(clock * 1.7) * 8)
		pair(pose, "jaw", 0, 0, -16 - gasp * 8)
		pair(pose, "arm", 26 * down - gasp * 3, 26 * down - gasp * 3, 0, 14)
		pair(pose, "fore", 0, 0)
		pair(pose, "blade", 4, 4)
		pair(pose, "leg", 12 * down, 12 * down, 0, 6)
		pair(pose, "shin", -12 * down, -12 * down)
	elseif state == "Dead" then
		local fall = ramp(time, 0, 0.5)
		pose = {
			hips = v(6, 0, 0),
			spine = v(-16, 8, 0),
			chest = v(-14, 14, 0),
			neck = v(-26, 18, 0),
			head = v(-20, 24, 0),
		}
		pair(pose, "jaw", 0, 0, -26)
		pair(pose, "arm", 40 * fall, 74 * fall, 0, 10)
		pair(pose, "fore", 70 * fall, 40 * fall)
		pair(pose, "blade", 40 * fall, 50 * fall)
		-- The arm below is tucked in, or the body would rest on its elbow.
		pose.armL, pose.foreL = v(60 * fall, 0, 60 * fall), v(50 * fall, 0, 30 * fall)
		pair(pose, "leg", 30 * fall, 4 * fall)
		pair(pose, "shin", -26 * fall, -48 * fall)
	end
	return pose, v(0, 0, 0), true
end

function Poses.Burrower(motion: Motion): (Pose, Vector3, boolean)
	local state, time, clock = motion.state, motion.time, motion.clock
	local dig = sin(clock * 9)
	local breath = sin(clock * 1.8)
	local s = motion.speed
	local stepR, stepL = sin(motion.phase) * 22 * s, -sin(motion.phase) * 22 * s
	local pose: Pose = {
		chest = v(breath * 1.5, 0, 0),
		head = v(breath * 4, snap(clock, 1.9, 0.5) * 20, 0),
		jaw = v(-3 - breath * 4, 0, 0),
		tail = v(0, sin(clock * 1.4) * 12, 0),
	}
	pair(pose, "arm", 0, 0, stepR * 0.6, 2 + breath)
	pair(pose, "fore", stepR * 0.4, stepL * 0.4)
	pair(pose, "leg", stepL, stepR)
	if state == "Emerge" then
		-- Only the claws, the feelers and the thorns break the surface until the strike.
		local up = ramp(time, 0, 1.3)
		pose.head = v(16, dig * 7, dig * 4)
		pose.jaw = v(-6 + dig * 6, 0, 0)
		pair(pose, "arm", 44 + dig * 22, 44 - dig * 22, 0, 10)
		pair(pose, "claw", 20 - dig * 26, 20 + dig * 26)
		return pose, v(20, -4.6 + 2 * up, dig * 1.5), false
	elseif state == "Attack" and time < 0.85 then
		-- Bursts out of the ground with its claws wide, hangs there, and crashes down on whoever stood above it.
		local rise = ramp(time, 0, 0.16)
		local slam = ramp(time, 0.28, 0.42)
		local settle = ramp(time, 0.55, 0.85)
		local up = rise * (1 - slam)
		local down = slam * (1 - settle)
		local thrash = sin(clock * 48) * 6 * up
		pose.chest = v(20 * up - 14 * down, thrash * 0.6, thrash * 0.4)
		pose.head = v(26 * up - 22 * down, thrash, 0)
		pose.jaw = v(-44 * up - 6 * down, 0, 0)
		pose.tail = v(30 * down - 12 * up, thrash * 2, 0)
		pair(pose, "arm", 44 * (1 - rise) + 96 * up - 30 * down, 44 * (1 - rise) + 96 * up - 30 * down, 0, 46 * up - 12 * down)
		pair(pose, "fore", 20 * up - 16 * down, 20 * up - 16 * down)
		pair(pose, "claw", 44 * up - 30 * down, 44 * up - 30 * down)
		pair(pose, "leg", -30 * up + 18 * down, -30 * up + 18 * down, 0, 12 * up)
		-- Ends flat on the ground, where the surfaced pose takes over.
		local tilt = 20 * (1 - rise) + 52 * up - 12 * down
		local height = -2.6 * (1 - rise) + 2.3 * up
		return pose, v(tilt, height, 0), false
	elseif state == "Shriek" then
		-- Rears up: the warning before the shockwave (0.9 s).
		local up = ramp(time, 0, 0.7)
		local shake = sin(clock * 47) * 2 * up
		pose.body = v(26 * up, 0, shake)
		pose.chest = v(16 * up, 0, 0)
		pose.head = v(12 * up, shake * 2, 0)
		pose.jaw = v(-20 * up + shake, 0, 0)
		pair(pose, "arm", 62 * up, 62 * up, 0, 22 * up)
		pair(pose, "claw", 34 * up, 34 * up)
		pair(pose, "leg", -24 * up, -24 * up)
	elseif state == "Pounce" then
		-- Comes down with all its weight.
		local fall = ramp(time, 0, 0.13)
		local press = fall - ramp(time, 0.3, 0.6)
		local up = 1 - fall
		pose.body = v(26 * up - 5 * press, 0, 0)
		pose.chest = v(16 * up - 7 * press, 0, 0)
		pose.head = v(12 * up - 6 * press, 0, 0)
		pose.jaw = v(-20 * up - 14 * press, 0, 0)
		pair(pose, "arm", 62 * up, 62 * up, 0, 22 * up - 4 * press)
		pair(pose, "claw", 34 * up + 6 * press, 34 * up + 6 * press)
		pair(pose, "leg", -24 * up + 5 * press, -24 * up + 5 * press)
	elseif state == "Dead" then
		local fall = ramp(time, 0, 0.7)
		pose = {
			chest = v(-6 * fall, 0, 0),
			head = v(-20 * fall, 14, 10),
			jaw = v(-16, 0, 0),
			tail = v(-10 * fall, 20, 0),
		}
		pair(pose, "arm", 0, 0, -16 * fall, 24 * fall)
		pair(pose, "leg", -30 * fall, -30 * fall, 0, 20 * fall)
	end
	return pose, v(0, 0, 0), true
end

return Poses
