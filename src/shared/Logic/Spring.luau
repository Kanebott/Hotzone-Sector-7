--!strict
-- A damped spring for a number. Pushing `speed` makes it swing, `target` is where it comes to rest.
export type Spring = { at: number, speed: number, target: number, stiffness: number, friction: number }

local STEP = 1 / 120

local Spring = {}

-- `perSecond`: how fast it swings; damping 1 = no overshoot.
function Spring.new(perSecond: number, damping: number): Spring
	local omega = 2 * math.pi * perSecond
	return { at = 0, speed = 0, target = 0, stiffness = omega * omega, friction = 2 * damping * omega }
end

function Spring.step(spring: Spring, dt: number): number
	while dt > 0 do
		local slice = math.min(dt, STEP)
		dt -= slice
		spring.speed += ((spring.target - spring.at) * spring.stiffness - spring.speed * spring.friction) * slice
		spring.at += spring.speed * slice
	end
	return spring.at
end

-- Moves a value towards a target, `rate` per second, the same at every frame rate.
function Spring.ease(value: number, target: number, rate: number, dt: number): number
	return target + (value - target) * math.exp(-rate * dt)
end

return Spring
