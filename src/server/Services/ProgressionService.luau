--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Friends = require(ReplicatedStorage.Shared.Logic.Friends)
local Levels = require(ReplicatedStorage.Shared.Logic.Levels)
local DataService = require(script.Parent.DataService)

local ProgressionService = {}

-- `amount` is what was earned; friends in the server make it more. Returns the levels gained and the XP really added,
-- which is what everything that shows XP has to count.
function ProgressionService.addXp(player: Player, amount: number): (number, number)
	local data = DataService.get(player)
	if not data or player:GetAttribute("TestRaid") then
		return 0, 0
	end
	local added = math.floor(amount * Friends.multiplier((player:GetAttribute("Friends") :: number?) or 0))
	local progression = data.progression
	local gained
	progression.level, progression.xp, gained = Levels.add(progression.level, progression.xp, added)
	return gained, added
end

return ProgressionService
