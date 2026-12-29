--!strict
-- Lobby servers and run servers: who goes where, and what they need to know about each other.
-- Nothing valuable travels: the gear stays in the saved stash until the run server takes it out, after the lobby
-- server has let go of the save. What a player chose is kept in MemoryStore, where clients cannot reach it.
local HttpService = game:GetService("HttpService")
local MemoryStoreService = game:GetService("MemoryStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TeleportService = game:GetService("TeleportService")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Gates = require(Shared.Config.Gates)
local Places = require(Shared.Config.Places)
local Types = require(Shared.Types)
local DataService = require(script.Parent.DataService)
local NetService = require(script.Parent.NetService)
local SquadService = require(script.Parent.SquadService)

export type Ticket = { gate: number, request: any, squad: string?, from: number }
type Entry = { inside: number, endsAt: number, block: string? }
type Passenger = { player: Player, request: any }

local TICKET_SECONDS = 300
local ENTRY_SECONDS = 45
local HEARTBEAT = 10
local TRAVEL_MARGIN = 30 -- a run needs this much more than the minimum, for the way there
local TRIES = 3
local TRAVEL_TIMEOUT = 40

local TravelService = {}

local open: { { [string]: Entry } } = {}
local attempts: { [Player]: number } = {}

local function try(what: string, fn: () -> any): (boolean, any)
	for attempt = 1, TRIES do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		warn(`[Travel] {what}, try {attempt}: {result}`)
		task.wait(attempt)
	end
	return false, nil
end

local function runs(gate: number): MemoryStoreSortedMap
	return MemoryStoreService:GetSortedMap(`Runs{gate}`)
end
local function tickets(): MemoryStoreHashMap
	return MemoryStoreService:GetHashMap("Tickets")
end

-- Sending -----------------------------------------------------------------------------------------------------

local function stay(player: Player)
	attempts[player] = nil
	if player.Parent == Players then
		DataService.setTravelling(player, false)
		NetService.send(player, "Travel", nil)
		NetService.send(player, "Notice", "DepartureFailed")
	end
end

local function send(place: number, players: { Player }, options: TeleportOptions, label: string): boolean
	for _, player in players do
		attempts[player] = 1
		DataService.setTravelling(player, true)
		DataService.saveNow(player)
		NetService.send(player, "Travel", label)
		task.delay(TRAVEL_TIMEOUT, function()
			if attempts[player] then
				stay(player)
			end
		end)
	end
	local ok = try("teleport", function()
		return TeleportService:TeleportAsync(place, players, options)
	end)
	if not ok then
		for _, player in players do
			stay(player)
		end
	end
	return ok
end

TeleportService.TeleportInitFailed:Connect(function(player, result, message, place, options)
	local used = attempts[player]
	if not used then
		return
	end
	warn(`[Travel] {player.Name}: {result.Name} {message}`)
	if used >= TRIES then
		stay(player)
		return
	end
	attempts[player] = used + 1
	task.wait(if result.Name == "Flooded" then 15 else 1)
	if player.Parent == Players and attempts[player] then
		pcall(function()
			TeleportService:TeleportAsync(place, { player }, options)
		end)
	end
end)

-- Lobby servers -----------------------------------------------------------------------------------------------

local function joinable(entry: Entry, extra: number): boolean
	return entry.inside + extra <= Game.MaxPlayers
		and entry.endsAt - workspace:GetServerTimeNow() >= Game.MinTimeToDeploy + TRAVEL_MARGIN
end

-- The run with the most time left that still has room.
local function best(gate: number, extra: number): (string?, Entry?)
	local id: string?, found: Entry? = nil, nil
	local entries: { [string]: Entry } = open[gate] or {}
	for key, entry in entries do
		if joinable(entry, extra) and (not found or entry.endsAt > found.endsAt) then
			id, found = key, entry
		end
	end
	return id, found
end

function TravelService.view(gate: number): Types.GateInfo
	local _, entry = best(gate, 1)
	return {
		status = "Open",
		block = entry and entry.block,
		inside = if entry then entry.inside else 0,
		endsAt = entry and entry.endsAt,
	}
end

function TravelService.depart(gate: number, party: { Passenger })
	local id = best(gate, #party) or HttpService:GenerateGUID(false)
	local players = {}
	for _, passenger in party do
		local ticket: Ticket = {
			gate = gate,
			request = passenger.request,
			squad = SquadService.id(passenger.player),
			from = game.PlaceId, -- the way back leads here, also when the start place is not Places.Lobby
		}
		local ok = try("ticket", function()
			return tickets():SetAsync(`{id}/{passenger.player.UserId}`, ticket, TICKET_SECONDS)
		end)
		if ok and passenger.player.Parent == Players then
			table.insert(players, passenger.player)
		else
			NetService.send(passenger.player, "Notice", "DepartureFailed")
		end
	end
	if #players == 0 then
		return
	end
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = id
	send(Places.Run, players, options, Gates.List[gate].name)
end

local function poll()
	for gate in Gates.List do
		local ok, items = pcall(function()
			return runs(gate):GetRangeAsync(Enum.SortDirection.Descending, 50)
		end)
		if ok then
			local list = {}
			for _, item in items do
				list[item.key] = item.value
			end
			open[gate] = list
		else
			warn(`[Travel] gate {gate}: {items}`)
		end
	end
end

function TravelService.startLobby()
	task.spawn(function()
		while true do
			poll()
			task.wait(HEARTBEAT)
		end
	end)
end

-- Where a player who came back should wake up. From teleport data, so only good for looks.
function TravelService.cameFrom(player: Player): string | number
	local ok, found = pcall(function(): any
		return player:GetJoinData().TeleportData
	end)
	local data: any = found
	if ok and type(data) == "table" then
		if data.died == true then
			return "Beds"
		elseif type(data.gate) == "number" and Gates.List[data.gate] then
			return data.gate
		end
	end
	return "Spawns"
end

-- Run servers -------------------------------------------------------------------------------------------------

function TravelService.ticket(player: Player): Ticket?
	local key = `{game.PrivateServerId}/{player.UserId}`
	local ok, ticket = try("read ticket", function()
		return tickets():GetAsync(key)
	end)
	if not ok or not ticket then
		return nil
	end
	pcall(function()
		tickets():RemoveAsync(key)
	end)
	return ticket
end

function TravelService.sendHome(player: Player, place: number?, gate: number?, died: boolean?)
	if DataService.isTravelling(player) or player.Parent ~= Players then
		return
	end
	local options = Instance.new("TeleportOptions")
	options:SetTeleportData({ gate = gate, died = died == true })
	send(place or Places.Lobby, { player }, options, "Depot 7")
end

-- Tells the lobbies about this run. `view` returns nil once nobody may join any more.
function TravelService.startRun(view: () -> (number?, Entry?))
	task.spawn(function()
		local listed: number?
		while true do
			local gate, entry = view()
			if gate and entry then
				listed = gate
				pcall(function()
					runs(gate):SetAsync(game.PrivateServerId, entry, ENTRY_SECONDS, entry.endsAt)
				end)
			elseif listed then
				pcall(function()
					runs(listed :: number):RemoveAsync(game.PrivateServerId)
				end)
				listed = nil
			end
			task.wait(HEARTBEAT)
		end
	end)
end

Players.PlayerRemoving:Connect(function(player)
	attempts[player] = nil
end)

return TravelService
