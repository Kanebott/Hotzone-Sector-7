--!strict
-- What comes out of the Relief Crate, and when it opens again.
local Crate = require("../Config/Crate")

local Relief = {}

-- `random` returns 0 <= x < 1. Every set of one chance is equally likely.
function Relief.roll(random: () -> number): { { id: string, n: number } }
	local at = random() * 100
	for _, prize in Crate.Prizes do
		at -= prize.chance
		if at < 0 then
			return prize.sets[math.floor(random() * #prize.sets) + 1]
		end
	end
	return Crate.Prizes[1].sets[1]
end

function Relief.day(now: number): number
	return now // Crate.Day
end

-- Unix time at which the crate opens for this player again; 0 = now.
function Relief.readyAt(lastClaimDay: number, now: number): number
	return if lastClaimDay >= Relief.day(now) then (Relief.day(now) + 1) * Crate.Day else 0
end

return Relief
