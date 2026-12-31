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
local Travel = require(Shared.Config.Travel)
local Types = require(Shared.Types)
local DataService = require(script.Parent.DataService)
local NetService = require(script.Parent.NetService)
local SquadService = require(script.Parent.SquadService)

-- Where a group came from: a public lobby server (job), or the reserved lobby of an earlier meeting (server).
export type Home = { group: string, size: number, job: string?, server: string? }
export type Ticket = {
	gate: number,
	request: any,
	squad: string?,
	color: number?,
	from: number,
	home: Home?,
	ride: boolean?, -- the lobby has shown the ride to the map already
	members: { Types.TravelMember }?, -- who left together, for the ride
}
type Entry = { inside: number, endsAt: number, block: string? }
type Passenger = { player: Player, request: any }

local TICKET_SECONDS = 300
local ENTRY_SECONDS = 45
local HEARTBEAT = 10
local TRAVEL_MARGIN = 30 -- a run needs this much more than the minimum, for the way there
local TRIES = 3
local TRAVEL_TIMEOUT = 40
local HOME_SECONDS = 3600 -- longer than a run, so the last one home still finds the others
local GONE = { GameFull = true, GameEnded = true, GameNotFound = true }

local TravelService = {}

local open: { { [string]: Entry } } = {}
local attempts: { [Player]: number } = {}
local leaving: { [Player]: boolean } = {}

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
local function lobbies(): MemoryStoreSortedMap
	return MemoryStoreService:GetSortedMap("Lobbies")
end
local function homes(): MemoryStoreHashMap
	return MemoryStoreService:GetHashMap("Homes")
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

-- Groups come home together -----------------------------------------------------------------------------------

-- Is the public lobby the group left still running, with room for all of them?
local function hasRoom(job: string, size: number): boolean
	local ok, found = pcall(function()
		return lobbies():GetAsync(job)
	end)
	local lobby: any = found
	return ok and lobby ~= nil and lobby.players + size <= lobby.max
end

-- The first one back decides where the group meets; everybody after gets the same answer. That is the lobby they
-- left while it still runs, otherwise a reserved lobby of their own (the group's id), which can always be joined.
-- `lost` is a destination that turned out to be full or gone.
local function meetingPlace(home: Home, lost: string?): Home
	local function usable(found: any): boolean
		if not found then
			return false
		elseif found.server then
			return found.server ~= lost
		end
		return found.job ~= lost and hasRoom(found.job, 1)
	end
	local ok, stored: any = try("read meeting place", function()
		return homes():GetAsync(home.group)
	end)
	if ok and usable(stored) then
		return stored
	end
	local choice: any = { server = home.group }
	if not stored and home.server and home.server ~= lost then
		choice = { server = home.server }
	elseif not stored and home.job and home.job ~= lost and hasRoom(home.job, home.size) then
		choice = { job = home.job }
	end
	local wrote, winner = try("meeting place", function()
		return homes():UpdateAsync(home.group, function(old: any): any
			-- Somebody else was quicker: theirs counts.
			if old and (not stored or old.job ~= stored.job or old.server ~= stored.server) then
				return old
			end
			return choice
		end, HOME_SECONDS)
	end)
	return if wrote and winner then winner else choice
end

local function optionsHome(found: Home?, gate: number?, died: boolean?, block: string?): TeleportOptions
	local options = Instance.new("TeleportOptions")
	options:SetTeleportData({ gate = gate, died = died == true, block = block })
	if found and found.server then
		options.ReservedServerId = found.server
	elseif found and found.job then
		options.ServerInstanceId = found.job
	end
	return options
end

-- Who is on the way to a meeting place, to pick another one if it is full or gone.
local meeting: { [Player]: { home: Home, gate: number?, died: boolean?, block: string? } } = {}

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
	local way = meeting[player]
	if way and GONE[result.Name] then
		local lost = options.ReservedServerId
		if lost == "" then
			lost = options.ServerInstanceId
		end
		options = optionsHome(meetingPlace(way.home, lost), way.gate, way.died, way.block)
	end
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

-- The map of the run a party of this size would join; a new run's map is not known here.
function TravelService.map(gate: number, count: number): string?
	local _, entry = best(gate, count)
	return entry and entry.block
end

function TravelService.depart(gate: number, party: { Passenger }, seen: { ride: boolean, members: { Types.TravelMember } }?)
	local id = best(gate, #party) or HttpService:GenerateGUID(false)
	local players = {}
	local home: Home? = nil
	if #party > 1 then
		-- A reserved lobby is found by its own id again, a public one by the server's.
		local private = game.PrivateServerId
		home = {
			group = HttpService:GenerateGUID(false),
			size = #party,
			job = if private == "" then game.JobId else nil,
			server = (if private == "" then nil else private) :: string?,
		}
	end
	for _, passenger in party do
		local ticket: Ticket = {
			gate = gate,
			request = passenger.request,
			squad = SquadService.id(passenger.player),
			color = passenger.player:GetAttribute("SquadColor") :: number?,
			from = game.PlaceId, -- the way back leads here, also when the start place is not Places.Lobby
			home = home,
			ride = if seen then seen.ride else nil,
			members = if seen then seen.members else nil,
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
	local to = Gates.List[gate]
	send(Places.Run, players, options, if to then to.name else "Training Ground")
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
			if game.PrivateServerId == "" then
				pcall(function()
					local here = { players = #Players:GetPlayers(), max = Players.MaxPlayers }
					lobbies():SetAsync(game.JobId, here, ENTRY_SECONDS)
				end)
			end
			poll()
			task.wait(HEARTBEAT)
		end
	end)
end

-- Where a player who came back should wake up, and from which map. From teleport data, so only good for looks.
function TravelService.cameFrom(player: Player): (string | number, string?)
	local ok, found = pcall(function(): any
		return player:GetJoinData().TeleportData
	end)
	local data: any = found
	if ok and type(data) == "table" then
		if data.died == true then
			return "Beds", nil
		elseif type(data.gate) == "number" and Gates.List[data.gate] then
			local block = data.block
			return data.gate, if type(block) == "string" and Travel.Maps[block] then block else nil
		end
	end
	return "Spawns", nil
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

function TravelService.sendHome(player: Player, place: number?, gate: number?, died: boolean?, home: Home?, block: string?)
	if DataService.isTravelling(player) or player.Parent ~= Players or leaving[player] then
		return
	end
	local to = place or Places.Lobby
	local found: Home? = nil
	if home then
		leaving[player] = true -- finding the place yields
		found = meetingPlace(home)
		leaving[player] = nil
		if player.Parent ~= Players then
			return
		end
		meeting[player] = { home = home, gate = gate, died = died, block = block }
	end
	send(to, { player }, optionsHome(found, gate, died, block), "Depot 7")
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
	leaving[player] = nil
	meeting[player] = nil
end)

return TravelService
