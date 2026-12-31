--!strict
-- The four gates: who waits at which one, the countdown, and the departure. What happens on departure, and whether a
-- gate is open, is up to the backend: the block in this server, or run servers (TravelService).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Gates = require(Shared.Config.Gates)
local Travel = require(Shared.Config.Travel)
local Levels = require(Shared.Logic.Levels)
local loadout = require(Shared.Logic.Loadout)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local DataService = require(script.Parent.Parent.Services.DataService)
local LobbyService = require(script.Parent.LobbyService)
local CutsceneService = require(script.Parent.CutsceneService)

export type Passenger = { player: Player, request: any }
export type Backend = {
	view: (gate: number) -> Types.GateInfo,
	want: ((gate: number?) -> ())?, -- the first player waits at a gate, or the last one left (nil)
	isReady: ((gate: number) -> boolean)?, -- false holds the departure back
	map: ((gate: number, count: number) -> string?)?, -- the map the party is off to, where `view` cannot tell
	depart: (gate: number, party: { Passenger }, seen: Seen) -> (), -- may yield
}
-- What the party has been shown on the way out.
export type Seen = { ride: boolean, members: { Types.TravelMember } }
type Gate = { party: { Passenger }, startsAt: number?, leaving: boolean }

local GateService = {}

local backend: Backend
local gates: { Gate } = {}
local MAX_HOLD = 30 -- seconds a departure waits for its map
local sent = ""

local function find(player: Player): (number?, number?)
	for number, gate in gates do
		for index, passenger in gate.party do
			if passenger.player == player then
				return number, index
			end
		end
	end
	return nil, nil
end

local function views(): { Types.GateView }
	local list = {}
	for number, gate in gates do
		local waiting = {}
		for index, passenger in gate.party do
			waiting[index] = passenger.player.UserId
		end
		list[number] = { info = backend.view(number), waiting = waiting, startsAt = gate.startsAt }
	end
	return list
end

-- Everything that matters as text, so unchanged gates are not sent again.
local function fingerprint(list: { Types.GateView }): string
	local parts = {}
	for _, view in list do
		local info = view.info
		table.insert(parts, `{info.status},{info.block},{info.inside},{info.endsAt},{view.startsAt},{table.concat(view.waiting, " ")}`)
	end
	return table.concat(parts, "|")
end

function GateService.refresh()
	local list = views()
	local text = fingerprint(list)
	if text ~= sent then
		sent = text
		NetService.sendAll("GateSync", list)
	end
end

function GateService.sync(player: Player)
	NetService.send(player, "GateSync", views())
end

function GateService.remove(player: Player)
	local number, index = find(player)
	if number and index then
		local gate = gates[number]
		if gate.leaving then
			return
		end
		table.remove(gate.party, index)
		if #gate.party == 0 then
			gate.startsAt = nil
			if backend.want then
				backend.want(nil)
			end
		end
		GateService.refresh()
	end
end

local function join(player: Player, number: number, request: any): (boolean, string?)
	local data = DataService.get(player)
	local gate = gates[number]
	if not data or not gate or not LobbyService.isHere(player) or DataService.isTravelling(player) then
		return false, "NotReady"
	end
	if DataService.needsTraining(player) then
		return false, "TrainingFirst"
	end
	local before = find(player)
	if gate.leaving or before and gates[before].leaving then
		return false, "Busy"
	end
	local stash = DataService.stash(data)
	if DataService.stored(data) > DataService.stashSlots(data) then
		return false, "StashFull"
	end
	-- The same check runs again at departure, on the stash as it is then.
	local gear, _, problem = loadout(stash, request, Levels.carryKg(data.progression.level), function()
		return 0
	end)
	if not gear then
		return false, problem
	end
	-- Somebody who waits alone keeps the other gates closed, but not for themselves.
	if before and before ~= number and #gates[before].party == 1 then
		GateService.remove(player)
	end
	local info = backend.view(number)
	if info.status ~= "Open" then
		return false, "GateClosed"
	end
	local others = #gate.party - (if before == number then 1 else 0)
	if info.inside + others >= Game.MaxPlayers then
		return false, "GateFull"
	end
	local first = #gate.party == 0
	if before == number then
		for _, passenger in gate.party do
			if passenger.player == player then
				passenger.request = request
			end
		end
	else
		GateService.remove(player)
		table.insert(gate.party, { player = player, request = request })
	end
	if first and backend.want then
		backend.want(number)
	end
	gate.startsAt = gate.startsAt or workspace:GetServerTimeNow() + Gates.Countdown
	if LobbyService.distanceToGate(player, number) > 0 then
		LobbyService.moveToGate(player, number)
	end
	GateService.refresh()
	return true, nil
end

local function depart(number: number, gate: Gate)
	gate.leaving = true
	local party = gate.party
	local ok, err: any = pcall(function(): any
		local riders = {}
		for _, passenger in party do
			table.insert(riders, passenger.player)
		end
		local map = backend.map
		local block = if map then map(number, #party) else backend.view(number).block
		local members = CutsceneService.party(party)
		CutsceneService.leave(riders, number, block, members)
		for index = #party, 1, -1 do
			if party[index].player.Parent ~= Players then
				table.remove(party, index)
			end
		end
		backend.depart(number, party, { ride = block ~= nil and Travel.Maps[block] ~= nil, members = members })
		return nil
	end)
	if not ok then
		warn(`[Gate] departure failed: {err}`)
		for _, passenger in party do
			NetService.send(passenger.player, "Notice", "DepartureFailed")
		end
	end
	gate.party = {}
	gate.startsAt = nil
	gate.leaving = false
	if backend.want then
		backend.want(nil)
	end
	GateService.refresh()
end

local function step()
	local now = workspace:GetServerTimeNow()
	for number, gate in gates do
		if gate.leaving or #gate.party == 0 then
			continue
		end
		local status = backend.view(number).status
		-- While the map is made ready for the next run they keep their place; isReady holds the departure back.
		if status ~= "Open" and not (status == "Resetting" and backend.isReady) then
			for _, passenger in table.clone(gate.party) do
				NetService.send(passenger.player, "Notice", "GateClosed")
				GateService.remove(passenger.player)
			end
			continue
		end
		for _, passenger in table.clone(gate.party) do
			if LobbyService.distanceToGate(passenger.player, number) > Gates.LeaveDistance then
				NetService.send(passenger.player, "Notice", "LeftGate")
				GateService.remove(passenger.player)
			end
		end
		if gate.startsAt and now >= gate.startsAt then
			local isReady = backend.isReady
			if not isReady or isReady(number) then
				task.spawn(depart, number, gate)
			elseif now > gate.startsAt + MAX_HOLD then
				for _, passenger in table.clone(gate.party) do
					NetService.send(passenger.player, "Notice", "DepartureFailed")
					GateService.remove(passenger.player)
				end
			end
		end
	end
	GateService.refresh()
end

function GateService.start(chosen: Backend)
	backend = chosen
	for number in Gates.List do
		gates[number] = { party = {}, startsAt = nil, leaving = false }
	end
	NetService.on("JoinGate", join)
	NetService.on("LeaveGate", function(player)
		GateService.remove(player)
	end)
	task.spawn(function()
		while true do
			task.wait(Game.Tick)
			step()
		end
	end)
end

return GateService
