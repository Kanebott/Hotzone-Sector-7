--!strict
-- Decides how many mutants a run should have and which kind comes next.
local Mutants = require("../Config/Mutants")

local Director = {}

-- redShare: 0..1, how much of the block is red this run. scale: from the danger of the map.
function Director.wanted(players: number, seconds: number, redShare: number, scale: number): number
	local config = Mutants.Director
	local ramp = config.perMinute * seconds / 60 * (0.5 + redShare)
	return math.min(config.cap, (config.base + config.perPlayer * players + ramp) * scale)
end

-- Kinds that may spawn at a place now. A marker can ask for one kind; the time rule still counts.
function Director.allowed(zone: string, seconds: number, only: string?): { string }
	local result = {}
	for _, id in Mutants.Order do
		local config = Mutants.Types[id]
		if seconds >= config.notBefore and (if only then only == id else config.zones[zone]) then
			table.insert(result, id)
		end
	end
	return result
end

function Director.groupSize(id: string, room: number, random: () -> number): number
	local config = Mutants.Types[id]
	local size = config.group.min + math.floor(random() * (config.group.max - config.group.min + 1))
	size = math.min(size, math.floor(room / config.cost))
	return if size < config.group.min then 0 else size
end

return Director
