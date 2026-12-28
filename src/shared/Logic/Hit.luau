--!strict
-- Hit tests on plain numbers, so the server does not depend on where physics parts are at that instant.
export type Target = { position: Vector3, radius: number }

local Hit = {}

-- The nearest target a ray passes through, and how far along the ray it is.
function Hit.ray(from: Vector3, direction: Vector3, range: number, targets: { Target }): (number?, number)
	local best: number?
	local bestDistance = range
	for index, target in targets do
		local offset = target.position - from
		local along = offset:Dot(direction)
		if along > 0 and along - target.radius < bestDistance then
			local miss = (offset - direction * along).Magnitude
			if miss <= target.radius then
				best, bestDistance = index, math.max(0, along - target.radius)
			end
		end
	end
	return best, bestDistance
end

-- The nearest target within reach and within 60 degrees of where the attacker aims.
function Hit.swing(from: Vector3, direction: Vector3, reach: number, targets: { Target }): number?
	local best: number?
	local bestDistance = math.huge
	for index, target in targets do
		local offset = target.position - from
		local distance = offset.Magnitude - target.radius
		if distance <= reach and distance < bestDistance then
			if offset.Magnitude < 0.5 or offset.Unit:Dot(direction) >= 0.5 then
				best, bestDistance = index, distance
			end
		end
	end
	return best
end

-- Turns a direction by a random angle of up to `degrees`.
function Hit.spread(direction: Vector3, degrees: number, random: () -> number): Vector3
	if degrees <= 0 then
		return direction
	end
	local up = if math.abs(direction.Y) > 0.95 then Vector3.new(1, 0, 0) else Vector3.new(0, 1, 0)
	local right = direction:Cross(up).Unit
	local top = right:Cross(direction)
	local angle = random() * 2 * math.pi
	local offset = math.tan(math.rad(degrees)) * math.sqrt(random())
	return (direction + right * math.cos(angle) * offset + top * math.sin(angle) * offset).Unit
end

return Hit
