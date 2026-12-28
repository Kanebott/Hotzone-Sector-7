--!strict
-- Every ruble that is created or destroyed goes through change().
local DataService = require(script.Parent.DataService)
local Analytics = require(script.Parent.Analytics)

local EconomyService = {}

-- Returns false, and changes nothing, if the player cannot pay.
function EconomyService.change(player: Player, amount: number, reason: string, sku: string?): boolean
	local data = DataService.get(player)
	if not data or data.currencies.rubles + amount < 0 then
		return false
	end
	data.currencies.rubles += amount
	Analytics.economy(player, amount, data.currencies.rubles, reason, sku)
	return true
end

return EconomyService
