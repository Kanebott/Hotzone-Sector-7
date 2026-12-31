--!strict
-- Times the journey's cutscenes (Config/Cutscenes). The client moves its own camera; the server only says which one
-- and holds the departure or the deployment until it is over. Both functions yield.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Cutscenes = require(ReplicatedStorage.Shared.Config.Cutscenes)
local Travel = require(ReplicatedStorage.Shared.Config.Travel)
local Types = require(ReplicatedStorage.Shared.Types)
local Rigs = require(ReplicatedStorage.Shared.Config.WeaponRigs)
local DataService = require(script.Parent.Parent.Services.DataService)
local NetService = require(script.Parent.Parent.Services.NetService)

local CutsceneService = {}

-- The gun somebody chose to take along, for their double on the ride.
local function gunOf(player: Player, request: any): string?
	local data = DataService.get(player)
	local items = if type(request) == "table" then request.items else nil
	if not data or type(items) ~= "table" then
		return nil
	end
	for _, chosen in items do
		for _, stack in DataService.stash(data) do
			local rig = Rigs[stack.id]
			if type(chosen) == "table" and stack.uid == chosen.uid and rig and rig.grip ~= "Fist" then
				return stack.id
			end
		end
	end
	return nil
end

function CutsceneService.party(passengers: { { player: Player, request: any } }): { Types.TravelMember }
	local list = {}
	for _, passenger in passengers do
		local player = passenger.player
		table.insert(list, { id = player.UserId, name = player.DisplayName, gun = gunOf(player, passenger.request) })
	end
	return list
end

-- The way out: the ride of the map, or while that is not known the gate in the hall. `hall` false: there is no hall
-- here (a run server), so only a ride can be shown.
function CutsceneService.leave(players: { Player }, gate: number, block: string?, party: { Types.TravelMember }?, hall: boolean?)
	local ride = block ~= nil and Travel.Maps[block] ~= nil
	local seconds: number
	if ride then
		seconds = Travel.seconds(block :: string, "Leave")
	elseif hall ~= false and Cutscenes.Leave[gate] then
		seconds = Cutscenes.seconds(Cutscenes.Leave[gate])
	else
		return
	end
	for _, player in players do
		NetService.send(player, "Cutscene", { kind = "Leave", gate = gate, block = if ride then block else nil, party = party })
	end
	task.wait(seconds)
end

-- Over the loaded block, before the players are deployed into it. Without a character nothing streams, so the block
-- is streamed around the first view for as long as the camera looks at it.
function CutsceneService.map(players: { Player }, block: string?)
	local scene = block and Cutscenes.Maps[block]
	if not scene then
		return
	end
	local focus = Instance.new("Part")
	focus.Name = "CutsceneFocus"
	focus.Anchored = true
	focus.CanCollide = false
	focus.CanQuery = false
	focus.CanTouch = false
	focus.Transparency = 1
	focus.Position = scene.shots[1].look
	focus.Parent = workspace
	for _, player in players do
		if player.Parent == Players then
			player.ReplicationFocus = focus
			NetService.send(player, "Cutscene", { kind = "Map", block = block })
		end
	end
	task.wait(Cutscenes.seconds(scene))
	for _, player in players do
		if player.Parent == Players then
			player.ReplicationFocus = nil :: any
		end
	end
	focus:Destroy()
end

return CutsceneService
