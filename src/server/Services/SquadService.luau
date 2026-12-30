--!strict
-- Squads of up to three. The attribute "Squad" on a player is the squad's id; the server alone sets it.
-- Mates start next to each other, cannot hurt each other and see each other's names.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Squads = require(ReplicatedStorage.Shared.Config.Squads)
local NetService = require(script.Parent.NetService)

local SquadService = {}

type Invite = { from: Player, untilTime: number }
local invites: { [Player]: Invite } = {}

function SquadService.id(player: Player): string?
	return player:GetAttribute("Squad") :: string?
end

local function colorTaken(id: string, color: number, by: Player): boolean
	for _, other in Players:GetPlayers() do
		if other ~= by and SquadService.id(other) == id and other:GetAttribute("SquadColor") == color then
			return true
		end
	end
	return false
end

-- Every member gets a colour of their own ("SquadColor", an index of Squads.Colors) and keeps it. `wanted` is the
-- one they had on the server they come from.
function SquadService.set(player: Player, id: string?, wanted: number?)
	if not id then
		player:SetAttribute("Squad", nil)
		player:SetAttribute("SquadColor", nil)
		return
	end
	local color = wanted or if SquadService.id(player) == id then player:GetAttribute("SquadColor") :: number? else nil
	if not color or colorTaken(id, color, player) then
		color = 1
		while colorTaken(id, color :: number, player) do
			color = (color :: number) + 1
		end
	end
	player:SetAttribute("SquadColor", color)
	player:SetAttribute("Squad", id)
end

function SquadService.areMates(a: Player, b: Player): boolean
	local id = SquadService.id(a)
	return id ~= nil and id == SquadService.id(b)
end

local function members(id: string): { Player }
	local list = {}
	for _, player in Players:GetPlayers() do
		if SquadService.id(player) == id then
			table.insert(list, player)
		end
	end
	return list
end

-- A squad of one is no squad.
local function leave(player: Player)
	local id = SquadService.id(player)
	SquadService.set(player, nil)
	if id then
		local rest = members(id)
		if #rest == 1 then
			SquadService.set(rest[1], nil)
		end
	end
end

-- `canChange` is false for players in a run or on their way.
function SquadService.start(canChange: (Player) -> boolean)
	NetService.on("InviteSquad", function(player, userId: number)
		local other = Players:GetPlayerByUserId(userId)
		if not other or other == player or not canChange(player) or not canChange(other) then
			return false, "NotReady"
		end
		if SquadService.id(other) then
			return false, "HasSquad"
		end
		local id = SquadService.id(player)
		if id and #members(id) >= Squads.Size then
			return false, "SquadFull"
		end
		local open = invites[other]
		if open and open.untilTime > os.clock() and open.from ~= player then
			return false, "Busy"
		end
		invites[other] = { from = player, untilTime = os.clock() + Squads.InviteSeconds }
		NetService.send(other, "SquadInvite", { name = player.DisplayName, seconds = Squads.InviteSeconds })
		return true
	end)
	NetService.on("AnswerSquad", function(player, yes: boolean)
		local invite = invites[player]
		invites[player] = nil
		if not invite or not yes then
			return true
		end
		local host = invite.from
		if invite.untilTime < os.clock() or host.Parent ~= Players or not canChange(host) or not canChange(player) then
			return false, "InviteGone"
		end
		local id = SquadService.id(host)
		if id and #members(id) >= Squads.Size then
			return false, "SquadFull"
		end
		local squad = id or HttpService:GenerateGUID(false)
		leave(player)
		SquadService.set(host, squad)
		SquadService.set(player, squad)
		return true
	end)
	NetService.on("LeaveSquad", function(player)
		if not canChange(player) then
			return false, "InRun"
		end
		leave(player)
		return true
	end)
	Players.PlayerRemoving:Connect(function(player)
		invites[player] = nil
		leave(player)
	end)
end

return SquadService
