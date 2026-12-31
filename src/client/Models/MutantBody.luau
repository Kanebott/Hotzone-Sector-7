--!strict
-- Turns a pose into the place of every bone, measured from the point on the ground below the mutant, looking along Z-.
local Poses = require("./MutantPoses")
local Rigs = require("./MutantRigs")

export type Frames = { [string]: CFrame }

local THICK = 0.22 -- studs around a joint that lies on the ground
-- degrees a body falls to the side
local ROLL = { BlindOne = 82, PackHunter = 84, Ripper = 78, Burrower = 0, StillOne = 0, Moth = 70, Snatcher = 84, Crier = 84, Brute = 74 }

local Body = {}

local function angles(turn: Vector3): CFrame
	return CFrame.Angles(math.rad(turn.X), math.rad(turn.Y), math.rad(turn.Z))
end

-- `turns` gets the rotation of every bone against its parent.
function Body.solve(
	kind: string,
	pose: Poses.Pose,
	body: Vector3,
	grounded: boolean,
	dead: number,
	frames: Frames,
	turns: Frames
): Frames
	local rig = Rigs[kind]
	local root = CFrame.Angles(math.rad(body.X), 0, math.rad(body.Z + ROLL[kind] * dead))
	for _, entry in rig.bones do
		local turn = angles(pose[entry.name] or Vector3.zero)
		turns[entry.name] = turn
		local parent = if entry.bone.parent then frames[entry.bone.parent] else root
		frames[entry.name] = parent * CFrame.new(entry.bone.at) * turn
	end
	local lift = body.Y
	if grounded then
		local lowest = math.huge
		if dead > 0 then
			for _, frame in frames do
				lowest = math.min(lowest, frame.Position.Y - THICK)
			end
		end
		if dead < 1 then
			local touching = math.huge
			for _, point in rig.touch do
				touching = math.min(touching, (frames[point.bone] * point.at).Y)
			end
			lowest = if dead > 0 then lowest * dead + touching * (1 - dead) else touching
		end
		lift -= lowest
	end
	local up = Vector3.new(0, lift, 0)
	for name, frame in frames do
		frames[name] = frame + up
	end
	return frames
end

-- Fades from one pose to the next, so that a change of state does not jump.
function Body.mix(from: Poses.Pose, to: Poses.Pose, share: number): Poses.Pose
	local result: Poses.Pose = {}
	for name, turn in to do
		result[name] = (from[name] or Vector3.zero):Lerp(turn, share)
	end
	for name, turn in from do
		if not to[name] then
			result[name] = turn * (1 - share)
		end
	end
	return result
end

return Body
