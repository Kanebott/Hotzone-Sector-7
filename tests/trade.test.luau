-- Trading at the booths: the real server, two players, and everything that must stop a trade.
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3 = roblox.Vector3
World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local Shared = World.game:GetService("ReplicatedStorage").Shared
local DataService = run(server.Services.DataService)
local Config = run(Shared.Config.Trade)
World.advance(1)

local request = World.request
local function join()
	local player = World.join()
	World.enter(player)
	World.advance(1.5)
	request(player, "ClientReady")
	return player
end
local booths = World.workspace.Lobby
local function spot(booth, side)
	return booths[`TradeBooth{booth}`][if side == 1 then "SpotA" else "SpotB"]
end
local function walk(player, booth, side)
	player.Character:PivotTo(spot(booth, side).CFrame)
end
local function sit(player, booth, side)
	walk(player, booth, side)
	spot(booth, side).OpenTrade.Triggered.fire(player)
	World.advance(0.3)
end
local function view(player)
	return player.received.TradeSync
end
-- Fills a stash with exactly these, returns their uids.
local function give(player, list)
	local data = DataService.get(player)
	local stacks, uids = {}, {}
	for index, entry in list do
		local uid = data.nextUid
		data.nextUid += 1
		stacks[index] = { uid = uid, id = entry[1], n = entry[2] or 1, dur = entry.dur, mods = entry.mods }
		uids[index] = uid
	end
	data.loadout = {}
	DataService.setStash(data, stacks)
	DataService.sync(player)
	return uids
end
local function count(player, id)
	local total = 0
	for _, stack in DataService.stash(DataService.get(player)) do
		total += if stack.id == id then stack.n else 0
	end
	return total
end
local function offer(player, uid, on)
	return request(player, "TradeOffer", uid, on ~= false)
end
local function accept(player)
	return request(player, "TradeAccept", true, view(player).version)
end
local function settle()
	World.advance(Config.Settle + 0.5)
end

local a, b, c = join(), join(), join()

-- Sitting down --------------------------------------------------------------------------------------------
local mine = give(a, { { "AssaultRifle", dur = 60, mods = { Sight = "RedDot" } }, { "Medkit", 2 }, { "Bandage", 3 } })
local theirs = give(b, { { "GoldIcon" }, { "Bandage", 4 } })
sit(a, 1, 1)
Check.equal(view(a).partner, nil, "one trader alone only waits")
Check.equal(select(2, offer(a, mine[1])), "NotTrading", "and cannot offer anything yet")
sit(c, 1, 1)
Check.equal(view(c), nil, "a taken spot is taken")
c.Character:PivotTo(spot(1, 1).CFrame + V3.new(30, 0, 0))
spot(1, 2).OpenTrade.Triggered.fire(c)
World.advance(0.3)
Check.equal(view(c), nil, "nobody sits down from across the hall")
sit(b, 1, 2)
Check.equal(view(a).partner, b.DisplayName, "both sides taken: the trade opens")
Check.equal(view(b).partner, a.DisplayName, "for both")

-- Offers and accepting ------------------------------------------------------------------------------------
Check.that(offer(a, mine[1]), "a offers the rifle")
Check.equal(view(b).theirs[1].id, "AssaultRifle", "b sees it")
Check.equal(select(2, offer(a, 999999)), "NotOwned", "nobody offers what is not theirs")
settle()
Check.that(accept(a), "a accepts")
Check.that(view(b).partnerAccepted, "b sees that a accepted")
local seen = view(b).version
Check.that(offer(b, theirs[1]), "b adds the icon")
Check.that(not view(a).accepted, "a change takes the acceptance back")
Check.equal(select(2, request(b, "TradeAccept", true, seen)), "TradeChanged", "old offers cannot be accepted")
Check.equal(select(2, accept(b)), "TradeLocked", "nor new ones at once")
settle()
Check.that(accept(a) and accept(b), "both accept")
Check.that(view(a).dealAt, "the countdown runs")
World.advance(2)
Check.that(request(b, "TradeAccept", false, view(b).version), "b takes it back")
World.advance(Config.Countdown)
Check.equal(count(a, "GoldIcon"), 0, "so nothing moved")
Check.that(accept(b), "b accepts again")
World.advance(Config.Countdown + 0.5)
Check.equal(view(a).closed, "TradeDone", "the trade goes through")
Check.equal(count(a, "GoldIcon"), 1, "a has the icon")
Check.equal(count(b, "GoldIcon"), 0, "and b does not")
Check.equal(count(b, "AssaultRifle"), 1, "b has the rifle")
Check.equal(count(a, "AssaultRifle"), 0, "and a does not")
for _, stack in DataService.stash(DataService.get(b)) do
	if stack.id == "AssaultRifle" then
		Check.equal(stack.dur, 60, "as worn as before")
		Check.equal(stack.mods.Sight, "RedDot", "with its sight")
		Check.that(not table.find(DataService.get(b).loadout, stack.uid), "in the stash, not the backpack")
	end
end
Check.equal(count(a, "Bandage"), 3, "what was not offered stays")

-- Stopping a trade ----------------------------------------------------------------------------------------
mine = give(a, { { "Medkit", 2 } })
theirs = give(b, { { "SilverWatch" } })
local function open()
	sit(a, 2, 1)
	sit(b, 2, 2)
	offer(a, mine[1])
	offer(b, theirs[1])
	settle()
	accept(a)
	accept(b)
end
local function untouched(label)
	World.advance(Config.Countdown + 1)
	Check.equal(count(a, "Medkit"), 2, label)
	Check.equal(count(b, "SilverWatch"), 1, label)
end
open()
b.Character:PivotTo(spot(2, 2).CFrame + V3.new(20, 0, 0))
untouched("walking away stops it")
Check.equal(view(a).closed, "TradeLeft", "and the other is told")

open()
request(a, "TradeLeave")
untouched("cancel stops it")

open()
DataService.setTravelling(b, true)
untouched("leaving for a run stops it")
DataService.setTravelling(b, false)
request(a, "TradeLeave")

open()
Check.that(request(a, "DiscardStash", mine[1]), "a throws the offered medkits away")
World.advance(Config.Countdown + 1)
Check.equal(count(b, "SilverWatch"), 1, "what is gone cannot be traded")
Check.equal(#view(b).theirs, 0, "and leaves the table")
Check.that(not view(b).accepted, "acceptances are off")
request(a, "TradeLeave")

mine = give(a, { { "Medkit", 2 } })
open()
game = World.game
World.leave(b)
World.advance(Config.Countdown + 1)
Check.equal(count(a, "Medkit"), 2, "a player who leaves the game takes nothing along")
Check.equal(view(a).closed, "TradeLeft", "and the trade closes")

-- A full stash --------------------------------------------------------------------------------------------
local many = {}
for index = 1, DataService.stashSlots(DataService.get(a)) do
	many[index] = { "SilverWatch", 3 }
end
give(a, many)
theirs = give(c, { { "GoldIcon" }, { "SealedDossier" } })
sit(a, 1, 1)
sit(c, 1, 2)
offer(c, theirs[1])
offer(c, theirs[2])
settle()
accept(a)
accept(c)
World.advance(Config.Countdown + 0.5)
Check.equal(count(c, "GoldIcon"), 1, "nothing moves into a full stash")
Check.equal(a.received.Notice, "TradeFull", "and both are told why")
Check.that(not view(a).accepted, "the table stays, unaccepted")

Check.finish("trade")
