--!strict
-- Distance and direction to rotated box volumes (rad zones, extraction points, containers).
local Box = {}

function Box.closest(cframe: CFrame, size: Vector3, point: Vector3): Vector3
	local p = cframe:PointToObjectSpace(point)
	local half = size / 2
	return cframe:PointToWorldSpace(
		Vector3.new(
			math.clamp(p.X, -half.X, half.X),
			math.clamp(p.Y, -half.Y, half.Y),
			math.clamp(p.Z, -half.Z, half.Z)
		)
	)
end

function Box.distance(cframe: CFrame, size: Vector3, point: Vector3): number
	return (Box.closest(cframe, size, point) - point).Magnitude
end

return Box
