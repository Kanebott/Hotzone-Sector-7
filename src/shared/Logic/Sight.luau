--!strict
-- Can something that can be looted be seen? Asked by the server before it lets anyone open it,
-- and by the client, which shows no prompt for what cannot.
local Box = require("./Box")

local OWN_MARGIN = 0.5

local Sight = {}

-- `part` is the marker of a container, `eye` the eyes of the player, `ignore` the characters.
-- Walls, floors and shut doors block the view.
function Sight.sees(part: BasePart, eye: Vector3, ignore: { Instance }): boolean
	local frame, half = part.CFrame, part.Size / 2
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore

	-- A part that fits inside the marker is the container itself, and a part the middle of the marker
	-- is stuck in (a few toolboxes stand inside a pillar) cannot hide it.
	local function own(hit: BasePart): boolean
		if hit == part then
			return true
		end
		local inner = hit.CFrame:PointToObjectSpace(frame.Position)
		local size = hit.Size / 2
		if math.abs(inner.X) <= size.X and math.abs(inner.Y) <= size.Y and math.abs(inner.Z) <= size.Z then
			return true
		end
		local at = frame:PointToObjectSpace(hit.Position)
		return hit.Size.Magnitude <= part.Size.Magnitude + 1
			and math.abs(at.X) <= half.X + OWN_MARGIN
			and math.abs(at.Y) <= half.Y + OWN_MARGIN
			and math.abs(at.Z) <= half.Z + OWN_MARGIN
	end
	local function open(from: Vector3, to: Vector3): boolean
		local hit = workspace:Raycast(from, to - from, params)
		return not hit or own(hit.Instance :: BasePart)
	end
	-- The nearest point, the middle and the top: seeing any of them is enough. A marker may reach
	-- through a wall, so the point has to be on the same side of it as the middle.
	for _, target in { Box.closest(frame, part.Size * 0.8, eye), frame.Position, frame:PointToWorldSpace(Vector3.new(0, half.Y * 0.9, 0)) } do
		if open(eye, target) and open(frame.Position, target) then
			return true
		end
	end
	return false
end

return Sight
