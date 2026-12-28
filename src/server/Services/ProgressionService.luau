--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Levels = require(ReplicatedStorage.Shared.Logic.Levels)
local DataService = require(script.Parent.DataService)

local ProgressionService = {}

function ProgressionService.addXp(player: Player, amount: number): number
	local data = DataService.get(player)
	if not data then
		return 0
	end
	local progression = data.progression
	local gained
	progression.level, progression.xp, gained = Levels.add(progression.level, progression.xp, amount)
	return gained
end

return ProgressionService
