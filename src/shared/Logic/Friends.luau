--!strict
-- The XP bonus for friends.
local Friends = require("../Config/Friends")

local Logic = {}

function Logic.multiplier(count: number): number
	local index = math.min(math.floor(count), #Friends.Multipliers)
	return if index >= 1 then Friends.Multipliers[index] else 1
end

-- The multiplier by number of friends, for signs.
function Logic.all(): { number }
	return Friends.Multipliers
end

-- 1.5 -> "x1.5", 2 -> "x2"
function Logic.text(multiplier: number): string
	return `x{string.format("%g", multiplier)}`
end

return Logic
