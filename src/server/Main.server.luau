--!strict
local Players = game:GetService("Players")
local Services = script.Parent.Services
local Systems = script.Parent.Systems

local NetService = require(Services.NetService)
local DataService = require(Services.DataService)
local HideoutService = require(Services.HideoutService)
local Analytics = require(Services.Analytics)
local MatchService = require(Systems.MatchService)
local LootService = require(Systems.LootService)
local AnomalyService = require(Systems.AnomalyService)
local RadiationService = require(Systems.RadiationService)
local ConsumableService = require(Systems.ConsumableService)
local CombatService = require(Systems.CombatService)
local MutantService = require(Systems.MutantService)
local DoorService = require(Systems.DoorService)

-- The client asks for a sync once its listeners exist; data may finish loading before or after that.
NetService.on("ClientReady", function(player)
	MatchService.sync(player)
	DataService.sync(player)
end)

LootService.start()
AnomalyService.start()
RadiationService.start()
ConsumableService.start()
CombatService.start()
MutantService.start()
DoorService.start()
HideoutService.start(MatchService.isInRun)
MatchService.start()

local function join(player: Player)
	if DataService.load(player) then
		Analytics.onboarding(player, "join")
		DataService.sync(player)
	end
end

Players.PlayerAdded:Connect(join)
for _, player in Players:GetPlayers() do
	task.spawn(join, player)
end
Players.PlayerRemoving:Connect(function(player)
	MatchService.leave(player)
	DataService.release(player)
end)
