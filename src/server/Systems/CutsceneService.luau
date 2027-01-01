--!strict
-- Times the journey's cutscenes (Config/Cutscenes). The client moves its own camera; the server only says which one
-- and holds the departure or the deployment until it is over, or until everybody who travels together has voted to
-- skip it. `leave` and `map` yield.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Cutscenes = require(ReplicatedStorage.Shared.Config.Cutscenes)
local Travel = require(ReplicatedStorage.Shared.Config.Travel)
local Types = require(ReplicatedStorage.Shared.Types)
local Rigs = require(ReplicatedStorage.Shared.Config.WeaponRigs)
local DataService = require(script.Parent.Parent.Services.DataService)
local NetService = require(script.Parent.Parent.Services.NetService)

local CutsceneService = {}

-- Those who travel together. `key` is the same for all of them also where they arrive one by one; `ids` are their
-- user ids, including those who are not here yet.
export type Crew = { key: string, ids: { number } }

-- One cutscene of one crew. A member who has seen it to the end or has left counts no more.
type Vote = { ids: { number }, yes: { [number]: boolean }, out: { [number]: boolean }, watching: { [Player]: boolean }, skipped: boolean }

local shared: { [string]: Vote } = {} -- by crew key and cutscene
local current: { [Player]: Vote } = {}

local function count(vote: Vote): (number, number)
	local yes, needed = 0, 0
	for _, id in vote.ids do
		if not vote.out[id] then
			needed += 1
			if vote.yes[id] then
				yes += 1
			end
		end
	end
	return yes, needed
end

-- Skips once everybody who counts said yes; otherwise tells the watchers how many have.
local function settle(vote: Vote)
	if vote.skipped then
		return
	end
	local yes, needed = count(vote)
	vote.skipped = yes > 0 and yes == needed
	if not vote.skipped and #vote.ids < 2 then
		return -- alone there is nothing to count
	end
	for player in vote.watching do
		NetService.send(player, "Cutscene", if vote.skipped then { kind = "Skip" } else { kind = "Votes", votes = yes, needed = needed })
	end
end

-- Shows `order` to the players and waits until it is over or skipped.
local function show(players: { Player }, order: Types.CutsceneOrder, seconds: number, crew: Crew?)
	local name = if crew then `{crew.key}:{order.kind}` else nil
	local vote = if name then shared[name] else nil
	if not vote then
		local ids = if crew then table.clone(crew.ids) else {}
		vote = { ids = ids, yes = {}, out = {}, watching = {}, skipped = false }
		if name then
			shared[name] = vote
		end
	end
	local session = vote :: Vote
	for _, player in players do
		if player.Parent == Players then
			if not table.find(session.ids, player.UserId) then
				table.insert(session.ids, player.UserId)
			end
			session.watching[player] = true
			current[player] = session
			NetService.send(player, "Cutscene", order)
		end
	end
	settle(session)
	local started = os.clock()
	while os.clock() - started < seconds and not session.skipped do
		task.wait(0.1)
	end
	for _, player in players do
		session.watching[player] = nil
		session.out[player.UserId] = true
		if current[player] == session then
			current[player] = nil
		end
	end
	-- Somebody who still watches may now be the only one left to ask.
	if next(session.watching) then
		settle(session)
	end
end

function CutsceneService.start()
	NetService.on("SkipCutscene", function(player)
		local vote = current[player]
		if vote and not vote.yes[player.UserId] then
			vote.yes[player.UserId] = true
			settle(vote)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		local vote = current[player]
		current[player] = nil
		if vote then
			vote.watching[player] = nil
			vote.out[player.UserId] = true
			settle(vote)
		end
	end)
end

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

-- The way out: the ride of the map. Nothing while the map is not known (a new run on a separate lobby, which the run
-- server shows instead) or has no ride (the tutorial).
function CutsceneService.leave(players: { Player }, gate: number, block: string?, party: { Types.TravelMember }?, crew: Crew?)
	if not block or not Travel.Maps[block] then
		return
	end
	show(players, { kind = "Leave", gate = gate, block = block, party = party }, Travel.seconds(block, "Leave"), crew)
end

-- Over the loaded block, before the players are deployed into it. Without a character nothing streams, so the block
-- is streamed around the first view for as long as the camera looks at it.
function CutsceneService.map(players: { Player }, block: string?, crew: Crew?)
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
		end
	end
	show(players, { kind = "Map", block = block :: string }, Cutscenes.seconds(scene), crew)
	for _, player in players do
		if player.Parent == Players then
			player.ReplicationFocus = nil :: any
		end
	end
	focus:Destroy()
end

return CutsceneService
