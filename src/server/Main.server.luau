--!strict
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local Services = script.Parent.Services
local Systems = script.Parent.Systems

local NetService = require(Services.NetService)
local DataService = require(Services.DataService)
local HideoutService = require(Services.HideoutService)
local SquadService = require(Services.SquadService)
local TravelService = require(Services.TravelService)
local TradeService = require(Services.TradeService)
local FriendService = require(Services.FriendService)
local Analytics = require(Services.Analytics)
local ShopService = require(Services.ShopService)
local Role = require(Services.Role)
local LobbyService = require(Systems.LobbyService)
local GateService = require(Systems.GateService)
local CrateService = require(Systems.CrateService)
local CutsceneService = require(Systems.CutsceneService)
local EventService = require(Systems.EventService)
local MatchService = require(Systems.MatchService)
local AdminService = require(Systems.AdminService)
local Outfit = require(Systems.Outfit)
local LootService = require(Systems.LootService)
local AnomalyService = require(Systems.AnomalyService)
local RadiationService = require(Systems.RadiationService)
local ConsumableService = require(Systems.ConsumableService)
local CombatService = require(Systems.CombatService)
local MutantService = require(Systems.MutantService)
local DoorService = require(Systems.DoorService)
local RunEnd = require(Systems.RunEnd)
local TutorialService = require(Systems.TutorialService)
local Tutorial = require(game:GetService("ReplicatedStorage").Shared.Config.Tutorial)

local READY_TIMEOUT = 20
local HOME_AFTER = 45 -- seconds on the result screen before a run server sends a player home by itself

local hasLobby, hasRun = Role ~= "Run", Role ~= "Lobby"
workspace:SetAttribute("Role", Role)

local ready: { [Player]: boolean } = {}
local came: { [Player]: { gate: number, from: number, died: boolean, home: TravelService.Home?, block: string? } } = {} -- run servers: how a player's run went

-- What the last extraction brought out, shown once in the depot.
local function showHaul(player: Player)
	local data = DataService.get(player)
	if hasLobby and ready[player] and data and data.haul then
		NetService.send(player, "HaulSync", data.haul)
		data.haul = nil
	end
end

-- The guide talks to players who stand in the depot and whose client is listening.
local function welcome(player: Player)
	if hasLobby and ready[player] and LobbyService.isHere(player) then
		TutorialService.welcome(player)
	end
end

-- The client asks for a sync once its listeners exist; data may finish loading before or after that.
NetService.on("ClientReady", function(player)
	ready[player] = true
	if hasRun then
		MatchService.sync(player)
		TutorialService.sync(player)
	end
	if hasLobby then
		GateService.sync(player)
	end
	DataService.sync(player)
	showHaul(player)
	welcome(player)
end)

local function isAway(player: Player): boolean
	return MatchService.isInRun(player) or DataService.isTravelling(player)
end

FriendService.start(Role == "Run")
HideoutService.start(MatchService.isInRun)
ShopService.start(MatchService.isInRun)
SquadService.start(function(player)
	return hasLobby and not isAway(player)
end)
if hasRun then
	LootService.start()
	AnomalyService.start()
	RadiationService.start()
	ConsumableService.start()
	CombatService.start()
	MutantService.start()
	DoorService.start()
	MatchService.start(Role == "Run")
end
if hasLobby then
	LobbyService.start()
	CrateService.start()
	EventService.start()
	local lobby = workspace:FindFirstChild("Lobby") :: Instance
	TradeService.start(lobby, LobbyService.origin(), function(player)
		return LobbyService.isHere(player) and not isAway(player)
	end)
end

CutsceneService.start()
AdminService.start()

if Role == "Combined" then
	-- One block at a time: the first player at a gate decides which one.
	GateService.start({
		view = MatchService.gateInfo,
		want = MatchService.want,
		isReady = MatchService.isLoaded,
		depart = function(gate, party)
			local riders = {}
			for _, passenger in party do
				table.insert(riders, passenger.player)
			end
			local _, info = MatchService.gate()
			CutsceneService.map(riders, info.block)
			local group = HttpService:GenerateGUID(false) -- they start next to each other
			for _, passenger in party do
				task.spawn(function()
					local ok, code = MatchService.deploy(passenger.player, passenger.request, group)
					if not ok and passenger.player.Parent == Players then
						NetService.send(passenger.player, "Notice", code)
					end
				end)
			end
		end,
	})
	RunEnd.closed = function(player, died)
		local gate, info = MatchService.gate()
		LobbyService.spawn(player, if died then "Beds" elseif gate == Tutorial.Gate then nil else gate, info.block)
		showHaul(player)
		welcome(player)
	end
	TutorialService.start(function(player)
		-- Everybody trains alone, so the block has to be free first.
		while player.Parent == Players and DataService.needsTraining(player) and not isAway(player) do
			MatchService.want(Tutorial.Gate)
			local _, info = MatchService.gate()
			if MatchService.isLoaded(Tutorial.Gate) and info.inside == 0 and MatchService.deploy(player, Tutorial.Request) then
				break
			end
			task.wait(0.5)
		end
		MatchService.want(nil)
	end)
elseif Role == "Lobby" then
	TravelService.startLobby()
	GateService.start({ view = TravelService.view, map = TravelService.map, depart = TravelService.depart })
	TutorialService.start(function(player)
		if not isAway(player) then
			TravelService.depart(Tutorial.Gate, { { player = player, request = Tutorial.Request } })
		end
	end)
else
	TutorialService.start(nil)
	local function home(player: Player)
		local how = came[player]
		if how and not MatchService.isInRun(player) then
			TravelService.sendHome(player, how.from, how.gate, how.died, how.home, how.block)
		end
	end
	RunEnd.closed = function(player, died)
		if came[player] then
			came[player].died = died
			local _, info = MatchService.gate()
			came[player].block = info.block
		end
		-- Without a result screen, after a training run that has to start over, there is nothing to wait for.
		task.delay(if DataService.needsTraining(player) then 0 else HOME_AFTER, home, player)
	end
	NetService.on("ReturnToLobby", home)
	TravelService.startRun(function()
		local gate, info = MatchService.gate()
		local endsAt = info.endsAt
		if info.status ~= "Open" or not endsAt or gate == Tutorial.Gate then
			return nil, nil
		end
		return gate, { inside = info.inside, endsAt = endsAt, block = info.block }
	end)
end

-- A player who arrives on a run server goes straight into the block.
local function arrive(player: Player)
	local ticket = TravelService.ticket(player)
	if not ticket then
		TravelService.sendHome(player)
		return
	end
	came[player] = { gate = ticket.gate, from = ticket.from, died = false, home = ticket.home }
	SquadService.set(player, ticket.squad, ticket.color)
	MatchService.open(ticket.gate)
	local waited = 0
	while not ready[player] and waited < READY_TIMEOUT do
		waited += task.wait(0.2)
	end
	local _, info = MatchService.gate()
	-- A group skips only together, also those of it who are still on the way.
	local crew: CutsceneService.Crew? = nil
	if ticket.home and ticket.members then
		local ids = {}
		for _, member in ticket.members do
			table.insert(ids, member.id)
		end
		crew = { key = ticket.home.group, ids = ids }
	end
	-- The lobby did not know the map of a new run, so the ride to it is shown here, once.
	if not ticket.ride and ticket.gate ~= Tutorial.Gate then
		CutsceneService.leave({ player }, ticket.gate, info.block, ticket.members, crew)
	end
	CutsceneService.map({ player }, info.block, crew)
	local ok, code = MatchService.deploy(player, ticket.request, if ticket.home then ticket.home.group else nil)
	if not ok and player.Parent == Players then
		NetService.send(player, "Notice", code)
		TravelService.sendHome(player, ticket.from, ticket.gate, nil, ticket.home)
	end
end

local function join(player: Player)
	Outfit.prepare(player)
	if not DataService.load(player) then
		return
	end
	Analytics.onboarding(player, "join")
	ShopService.join(player)
	DataService.sync(player)
	if Role == "Run" then
		arrive(player)
	else
		local where: (string | number)?, block: string? = nil, nil
		if Role == "Lobby" then
			where, block = TravelService.cameFrom(player)
		end
		LobbyService.spawn(player, where, block)
		showHaul(player)
		welcome(player)
	end
end

Players.PlayerAdded:Connect(join)
for _, player in Players:GetPlayers() do
	task.spawn(join, player)
end
Players.PlayerRemoving:Connect(function(player)
	if hasLobby then
		TradeService.leave(player)
		GateService.remove(player)
		LobbyService.leave(player)
	end
	TutorialService.leave(player)
	MatchService.leave(player)
	DataService.release(player)
	ready[player] = nil
	came[player] = nil
end)
