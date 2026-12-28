--!strict
local Progression = require("../Config/Progression")
local Game = require("../Config/Game")

local Levels = {}

function Levels.needed(level: number): number
	return Progression.BaseXp + Progression.XpGrowth * (level - 1)
end

-- Returns the new level, the xp left over, and how many levels were gained.
function Levels.add(level: number, xp: number, gained: number): (number, number, number)
	local start = level
	xp += gained
	while level < Progression.MaxLevel and xp >= Levels.needed(level) do
		xp -= Levels.needed(level)
		level += 1
	end
	return level, xp, level - start
end

function Levels.carryKg(level: number): number
	local bonus = Progression.CarryBonus
	return Game.BaseCarryKg + (if level >= bonus.level then bonus.kg else 0)
end

return Levels
