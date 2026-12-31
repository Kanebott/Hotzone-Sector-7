--!strict
-- Bringing a gun up to the face: how long it takes, the way it goes, and when the eye is behind the glass. No instances in here.
-- Drawn by assets/source/weapons/sight_design; the numbers are those of the approved video.
local Scope = require("./Scope")

type Behind = { rear: number, eye: number } -- studs from an optic's middle to its rear glass, and from there to the eye

local OPTICS: { [string]: Behind } = {
	RedDot = { rear = 0.05, eye = 0.293 },
	HoloSight = { rear = 0, eye = 0.3 },
	Scope = { rear = 0.571, eye = 0.27 },
	ScopeShort = { rear = 0.438, eye = 0.27 },
	ScopeVariable = { rear = 0.635, eye = 0.27 },
	ScopeLong = { rear = 0.660, eye = 0.27 },
}
local SECONDS, SCOPE_SECONDS = 0.33, 0.43
local DOWN = 1.4 -- how much faster the gun goes down again
local RAISED = 0.77 -- share of a scope's time until the eye reaches it; the rest is looking in
local EYE_TO_GRIP: { [string]: number } = { Long = 0.5, Short = 1.15 } -- studs, over iron sights

local Aim = {}

-- 1 at the hip. Up at the eye everything in the hands is this much bigger and farther away, which looks the same but keeps it
-- clear of the camera's near plane: up to half a stud from the eye nothing is drawn.
Aim.Bigger = 1.9

local function smooth(value: number, from: number, to: number): number
	local t = math.clamp((value - from) / (to - from), 0, 1)
	return t * t * (3 - 2 * t)
end

-- `raise` grows evenly from 0 at the hip to 1 at the eye.
function Aim.step(raise: number, up: boolean, optic: string?, dt: number): number
	local change = dt / (if Scope.is(optic) then SCOPE_SECONDS else SECONDS)
	return math.clamp(raise + (if up then change else -change * DOWN), 0, 1)
end

-- How far the gun is up, and how far the eye has come into a scope. Both 0..1.
function Aim.at(raise: number, optic: string?): (number, number)
	local t, through = raise, 0
	if Scope.is(optic) then
		t = math.min(1, raise / RAISED)
		through = math.max(0, (raise - RAISED) / (1 - RAISED))
	end
	return 1 - (1 - t) ^ 1.6, 1 - (1 - through) ^ 2
end

-- Where the grip is, seen from the eye, when the eye is behind an optic. `eye`: the optic's line of sight from the grip.
function Aim.behind(optic: string, eye: Vector3, scale: number): CFrame
	local behind = OPTICS[optic]
	return CFrame.new(-eye.X, -eye.Y, -eye.Z - behind.rear * scale - behind.eye)
end

-- The same over iron sights.
function Aim.over(rear: Vector3, front: Vector3, long: boolean): CFrame
	return CFrame.new(0, 0, rear.Z - EYE_TO_GRIP[if long then "Long" else "Short"]) * CFrame.lookAt(rear, front):Inverse()
end

-- Up and in, a little forward on the way, level at the end, and a small settle.
function Aim.path(hip: CFrame, eye: CFrame, up: number): CFrame
	local from, to = hip.Position, eye.Position
	local over = math.sin(math.pi * smooth(up, 0, 0.8))
	local dip = 0.05 * math.sin(math.pi * smooth(up, 0, 0.5))
	local last = math.max(0, (up - 0.78) / 0.22)
	local settle = 0.012 * math.sin(2 * math.pi * last) * (1 - last)
	local position = Vector3.new(
		from.X + (to.X - from.X) * smooth(up, 0, 0.72),
		from.Y + (to.Y - from.Y) * smooth(up, 0.05, 0.85) - dip + settle,
		from.Z + (to.Z - from.Z) * smooth(up, 0.25, 1) - 0.11 * over
	)
	local turn = hip.Rotation:Lerp(eye.Rotation, smooth(up, 0, 0.75))
	return CFrame.new(position) * turn * CFrame.Angles(math.rad(5 * over), 0, math.rad(-5 * over))
end

return Aim
