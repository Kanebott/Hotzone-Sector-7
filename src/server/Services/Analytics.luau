--!strict
local AnalyticsService = game:GetService("AnalyticsService")
local DataService = require(script.Parent.DataService)

local Analytics = {}

local ONBOARDING = {
	"join",
	"spawn",
	"first_container_opened",
	"first_loot",
	"first_rad_ping",
	"first_extraction_attempt",
	"first_extraction_success",
	"loop_2x",
}

-- Analytics must never break the game, so failures only warn.
local function log(fn: () -> ...any)
	local ok, err = pcall(fn)
	if not ok then
		warn(`[Analytics] {err}`)
	end
end

function Analytics.onboarding(player: Player, step: string)
	local data = DataService.get(player)
	-- The training run is not the first real one.
	if not data or step ~= "join" and DataService.needsTraining(player) then
		return
	end
	local seen = data.settings.funnel or {}
	data.settings.funnel = seen
	if seen[step] then
		return
	end
	seen[step] = true
	log(function()
		AnalyticsService:LogOnboardingFunnelStepEvent(player, table.find(ONBOARDING, step) :: number, step)
	end)
end

function Analytics.economy(player: Player, change: number, balance: number, reason: string, sku: string?)
	log(function()
		AnalyticsService:LogEconomyEvent(
			player,
			if change >= 0 then Enum.AnalyticsEconomyFlowType.Source else Enum.AnalyticsEconomyFlowType.Sink,
			"Rubles",
			math.abs(change),
			balance,
			reason,
			sku
		)
	end)
end

function Analytics.custom(player: Player, event: string, value: number, fields: { string })
	log(function()
		local custom = {}
		for index, field in fields do
			custom[(Enum.AnalyticsCustomFieldKeys :: any)[`CustomField0{index}`].Name] = field
		end
		AnalyticsService:LogCustomEvent(player, event, value, custom)
	end)
end

return Analytics
