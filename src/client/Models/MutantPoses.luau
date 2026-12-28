--!strict
-- Procedural animation: bone rotations (degrees) from the state, the gait phase and the time in that state.
export type Pose = { [string]: Vector3 }
export type Motion = {
	state: string,
	phase: number, -- grows with the distance walked, one step per pi
	speed: number, -- 0..1, how much the legs swing
	time: number, -- seconds in this state
	clock: number,
}

local v = Vector3.new

local function ease(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local Poses: { [string]: (Motion) -> (Pose, Vector3) } = {}

-- The second result moves the whole body: X tilt in degrees, Y height in studs, Z roll in degrees.
function Poses.BlindOne(motion: Motion): (Pose, Vector3)
	local swing = math.sin(motion.phase) * motion.speed
	local breath = math.sin(motion.clock * 2.2)
	local listen = if motion.state == "Idle" then math.sin(motion.clock * 1.3) * 25 else 0
	local pose: Pose = {
		chest = v(breath * 2, swing * 8, 0),
		neck = v(-breath * 2, listen, listen * 0.6),
		jaw = v(-8 - breath * 4, 0, 0),
		armL = v(12 + swing * 38, 0, -8),
		armR = v(12 - swing * 38, 0, 8),
		foreL = v(18, 0, 0),
		foreR = v(18, 0, 0),
		legL = v(12 - swing * 40, 0, 0),
		legR = v(12 + swing * 40, 0, 0),
		shinL = v(-14 - math.max(0, swing) * 35, 0, 0),
		shinR = v(-14 - math.max(0, -swing) * 35, 0, 0),
	}
	if motion.state == "Attack" then
		-- Rears up during the windup (0.45 s), then rakes down.
		local raise = ease(motion.time / 0.4) - 1.6 * ease((motion.time - 0.42) / 0.14)
		pose.armL = v(20 + 130 * raise, 0, -25)
		pose.armR = v(20 + 130 * raise, 0, 25)
		pose.chest = v(25 * raise, 0, 0)
		pose.jaw = v(-35, 0, 0)
	end
	return pose, v(0, math.abs(math.cos(motion.phase)) * 0.12 * motion.speed, swing * 3)
end

function Poses.Burrower(motion: Motion): (Pose, Vector3)
	local dig = math.sin(motion.clock * 9)
	local breath = math.sin(motion.clock * 1.8)
	local pose: Pose = {
		head = v(breath * 4, math.sin(motion.clock * 0.9) * 12, 0),
		jaw = v(-10 - breath * 5, 0, 0),
		armL = v(0, 0, breath * 3),
		armR = v(0, 0, -breath * 3),
		tail = v(0, math.sin(motion.clock * 1.4) * 8, 0),
	}
	local lift = 0
	local tilt = 0
	if motion.state == "Emerge" then
		-- Only the claws and the snout break the surface until the strike.
		lift = -4.2 + 1.9 * ease(motion.time / 1.3)
		tilt = 24
		pose.armL = v(30 + dig * 25, 0, 0)
		pose.armR = v(30 - dig * 25, 0, 0)
		pose.head = v(10, dig * 6, 0)
	elseif motion.state == "Attack" then
		local rise = ease(motion.time / 0.16)
		lift = -2.3 + 3.2 * rise - 0.9 * ease((motion.time - 0.25) / 0.25)
		tilt = 24 + 14 * rise - 38 * ease((motion.time - 0.25) / 0.25)
		pose.jaw = v(-45, 0, 0)
		pose.armL = v(70 - 80 * ease((motion.time - 0.2) / 0.2), 0, -15)
		pose.armR = v(70 - 80 * ease((motion.time - 0.2) / 0.2), 0, 15)
	end
	return pose, v(tilt, lift, 0)
end

function Poses.PackHunter(motion: Motion): (Pose, Vector3)
	local run = motion.state == "Run"
	local a = math.sin(motion.phase) * motion.speed
	-- Walking moves diagonal pairs, running gathers and stretches both pairs.
	local b = if run then math.sin(motion.phase + 0.6) * motion.speed else -a
	local hind = if run then -a else b
	local reach = if run then 48 else 30
	local breath = math.sin(motion.clock * 3)
	local pose: Pose = {
		neck = v((if run then -14 else -4) + breath * 2, 0, 0),
		head = v(if run then 8 else -6, if motion.state == "Idle" then math.sin(motion.clock) * 14 else 0, 0),
		jaw = v(-10 - breath * 6, 0, 0),
		tail = v(-28 + a * 10, math.sin(motion.clock * 2) * 8, 0),
		frontL = v(a * reach, 0, 0),
		frontR = v(b * reach, 0, 0),
		hindL = v(18 + hind * reach, 0, 0),
		hindR = v(18 + (if run then -b else a) * reach, 0, 0),
		frontLowL = v(-math.max(0, -a) * 50, 0, 0),
		frontLowR = v(-math.max(0, -b) * 50, 0, 0),
		hindLowL = v(-22 - math.max(0, hind) * 40, 0, 0),
		hindLowR = v(-22 - math.max(0, if run then -b else a) * 40, 0, 0),
	}
	local tilt, lift = if run then a * 7 else 0, if run then math.abs(a) * 0.35 else 0
	if motion.state == "Howl" then
		local up = ease(motion.time / 0.5) - ease((motion.time - 2.1) / 0.4)
		pose.neck = v(42 * up, 0, 0)
		pose.head = v(38 * up, 0, 0)
		pose.jaw = v(-30 * up, 0, 0)
	elseif motion.state == "Attack" then
		-- Crouches back, then snaps forward at 0.35 s.
		local crouch = ease(motion.time / 0.28) - ease((motion.time - 0.3) / 0.1)
		local snap = ease((motion.time - 0.3) / 0.1) - ease((motion.time - 0.5) / 0.3)
		tilt = -10 * crouch + 8 * snap
		lift = -0.45 * crouch + 0.3 * snap
		pose.neck = v(-22 * crouch + 18 * snap, 0, 0)
		pose.jaw = v(-15 - 30 * math.max(crouch, 0), 0, 0)
		pose.frontL = v(-20 * crouch + 45 * snap, 0, 0)
		pose.frontR = v(-20 * crouch + 45 * snap, 0, 0)
	end
	return pose, v(tilt, lift, 0)
end

return Poses
