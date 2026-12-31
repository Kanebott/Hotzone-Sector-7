--!strict
-- The reward machine of the event. It opens the claim screen; only this decides what somebody gets.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config.Event)
local Event = require(Shared.Logic.Event)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local DataService = require(script.Parent.Parent.Services.DataService)
local EconomyService = require(script.Parent.Parent.Services.EconomyService)
local NetService = require(script.Parent.Parent.Services.NetService)
local LobbyService = require(script.Parent.LobbyService)

local REFUSED = { Soon = "EventSoon", Waiting = "EventTaken", Done = "EventDone", Over = "EventOver" }

local EventService = {}

function EventService.claim(player: Player): (boolean, string?)
	local data = DataService.get(player)
	if not data or not LobbyService.isHere(player) or DataService.isTravelling(player) then
		return false, "NotReady"
	end
	local now = os.time()
	local status = Event.status(data.event.claimed, data.event.lastDay, now)
	if status ~= "Ready" then
		return false, REFUSED[status]
	end
	local number = data.event.claimed + 1
	local reward = Config.Rewards[number]
	if reward.items then
		local stash = Inventory.copy(DataService.stash(data))
		for _, item in reward.items do
			Inventory.add(stash, DataService.uids(data), item.id, item.n)
		end
		if DataService.stored(data, stash) > DataService.stashSlots(data) then
			return false, "StashFull"
		end
		DataService.setStash(data, stash)
	end
	if reward.rubles then
		EconomyService.change(player, reward.rubles, "TimedReward", `{Config.Id}_{number}`)
	end
	data.event.claimed = number
	data.event.lastDay = Event.day(now) :: number
	DataService.sync(player)
	DataService.saveNow(player)
	Analytics.custom(player, "event_claim", number, { Config.Id })
	NetService.sendAll("EventClaimed", {
		userId = player.UserId,
		name = player.DisplayName,
		number = number,
		items = reward.items or {},
		rubles = reward.rubles or 0,
	} :: Types.EventClaim)
	return true, nil
end

function EventService.start()
	NetService.on("ClaimEvent", EventService.claim)
end

return EventService
