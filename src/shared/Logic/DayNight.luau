--!strict
-- What time it is in the sector. Pure functions.
local Config = require("../Config/DayNight")

local DayNight = {}

-- ClockTime (0..24) and darkness (0..1) at a moment of the server's clock. `forced` is "Day", "Night" or anything else.
function DayNight.at(seconds: number, forced: any): (number, number)
	local fixed = (Config.Forced :: any)[forced]
	if fixed then
		return fixed[1], fixed[2]
	end
	local share = seconds % Config.CycleSeconds / Config.CycleSeconds
	local keys = Config.Keys
	for index = 2, #keys do
		local from, to = keys[index - 1], keys[index]
		if share <= to[1] then
			local t = (share - from[1]) / (to[1] - from[1])
			return (from[2] + (to[2] - from[2]) * t) % 24, from[3] + (to[3] - from[3]) * t
		end
	end
	return keys[1][2], keys[1][3]
end

return DayNight
