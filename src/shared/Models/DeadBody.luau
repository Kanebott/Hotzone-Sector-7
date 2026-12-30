--!strict
-- How a dead player lies: turns the joints of a character into places for its parts, with the lowest one on the floor.
-- Pure maths on parts and joints, so tests and the pictures in assets/source/character/dead.py use the same poses.
export type Pose = { lie: Vector3, joints: { [string]: Vector3 } } -- degrees; `lie` turns the whole body

local SINK = 0.06 -- studs a body presses into the floor

local v = Vector3.new

local DeadBody = {}

DeadBody.Poses = {
	-- On the back, one arm thrown out, one knee up.
	{
		lie = v(88, 0, 0),
		joints = {
			Waist = v(-4, 0, 5),
			Neck = v(-6, 38, 0),
			RightShoulder = v(-6, 0, 82),
			RightElbow = v(4, 0, 24),
			LeftShoulder = v(-2, 0, -22),
			LeftElbow = v(48, 0, 58),
			RightHip = v(2, 0, 14),
			RightKnee = v(-4, 0, 0),
			LeftHip = v(34, 0, -12),
			LeftKnee = v(-62, 0, 0),
			LeftAnkle = v(22, 0, 0),
		},
	},
	-- Face down, reaching ahead.
	{
		lie = v(-90, 0, 0),
		joints = {
			Waist = v(2, 0, -6),
			Neck = v(4, -62, 0),
			RightShoulder = v(0, 0, 148),
			RightElbow = v(14, 0, 0),
			LeftShoulder = v(2, 0, -42),
			LeftElbow = v(4, 0, -10),
			RightHip = v(0, 0, 10),
			RightKnee = v(-8, 0, 0),
			LeftHip = v(4, 0, -26),
			LeftKnee = v(-10, 0, 0),
			RightAnkle = v(-48, 0, 0),
			LeftAnkle = v(-44, 0, 0),
		},
	},
	-- Curled up on the right side.
	{
		lie = v(0, 0, -86),
		joints = {
			Waist = v(-16, 0, 0),
			Neck = v(-18, 0, -8),
			RightShoulder = v(84, 0, -4),
			RightElbow = v(30, 0, 0),
			LeftShoulder = v(46, 0, 38),
			LeftElbow = v(34, 0, 26),
			RightHip = v(28, 0, 0),
			RightKnee = v(-46, 0, 0),
			LeftHip = v(58, 0, 20),
			LeftKnee = v(-70, 0, 0),
		},
	},
} :: { Pose }

local function turn(degrees: Vector3?): CFrame
	return if degrees then CFrame.Angles(math.rad(degrees.X), math.rad(degrees.Y), math.rad(degrees.Z)) else CFrame.new()
end

-- Where every part of the character goes. `floor` is a point on the ground, its Y axis points away from the ground.
function DeadBody.solve(character: Instance, pose: Pose, floor: CFrame): { [BasePart]: CFrame }
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart
	local places: { [BasePart]: CFrame } = { [root] = turn(pose.lie) }
	local parts: { BasePart } = {}
	local joints: { any } = {}
	for _, item in character:GetDescendants() do
		if item:IsA("BasePart") then
			table.insert(parts, item)
		elseif item.ClassName == "Motor6D" or item.ClassName == "Weld" or item.ClassName == "WeldConstraint" then
			table.insert(joints, item)
		end
	end
	-- From the root outwards; a joint may be listed before the one it hangs on.
	local found = true
	while found do
		found = false
		for _, joint in joints do
			local a, b = joint.Part0 :: BasePart?, joint.Part1 :: BasePart?
			if not a or not b or (not places[a]) == (not places[b]) then
				continue
			end
			local step = if joint.ClassName == "WeldConstraint"
				then a.CFrame:ToObjectSpace(b.CFrame)
				else joint.C0 * turn(if joint.ClassName == "Motor6D" then pose.joints[joint.Name] else nil) * joint.C1:Inverse()
			if places[a] then
				places[b] = places[a] * step
			else
				places[a] = places[b] * step:Inverse()
			end
			found = true
		end
	end
	local lowest = math.huge
	for _, part in parts do
		local at = places[part] or places[root] * root.CFrame:ToObjectSpace(part.CFrame) -- not joined to anything
		places[part] = at
		if part ~= root and part.Transparency < 1 then
			local half = part.Size / 2
			lowest = math.min(lowest, at.Y - math.abs(at.RightVector.Y) * half.X - math.abs(at.UpVector.Y) * half.Y - math.abs(at.LookVector.Y) * half.Z)
		end
	end
	local lift = floor * CFrame.new(0, if lowest == math.huge then 0 else -lowest - SINK, 0)
	for part, at in places do
		places[part] = lift * at
	end
	return places
end

return DeadBody
