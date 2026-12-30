-- The event "Dead Signal" against the real server scripts: days, claims, rewards and the guards.
local process = require("@lune/process")
local serde = require("@lune/serde")
local Check = require("./check")
local World = require("./world")

World.mount(process.args[1])
World.flat = true
World.addLobbyMarkers({ Event = { "Signal" }, Invite = { "Invite" } })
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local Shared = World.game:GetService("ReplicatedStorage").Shared
local DataService = run(server.Services.DataService)
local EventService = run(server.Systems.EventService)
local Runs = run(server.Systems.Runs)
local RunEnd = run(server.Systems.RunEnd)
run(server.Systems.MutantService).step = function() end
local Config = run(Shared.Config.Event)
local Items = run(Shared.Config.Items)
local Event = run(Shared.Logic.Event)
World.advance(1)

local DAY, NOON = 86400, 43200
local request = World.request
local function at(day, seconds)
	World.setUnix(Config.Starts + (day - 1) * DAY + (seconds or NOON))
end

-- The config ----------------------------------------------------------------------------------------------
Check.equal(os.date("!%Y-%m-%d %H:%M:%S", Config.Starts), "2027-01-02 00:00:00", "it starts on 2 January 2027, UTC")
Check.equal(Config.Days, 26, "26 days")
Check.equal(#Config.Rewards, 26, "one reward per day")
local function describe(reward)
	local list = {}
	for _, item in reward.items or {} do
		table.insert(list, `{item.id} {item.n}`)
	end
	if reward.rubles then
		table.insert(list, `rubles {reward.rubles}`)
	end
	return table.concat(list, " + ")
end
local wanted = {
	"Bandage 3 + RadAway 2", "AmmoServicePistol 60", "rubles 150", "Medkit 1 + Filter 2", "ServicePistol 1 + AmmoServicePistol 30", "RadAway 4",
	"RedDot 1", "rubles 200", "Medkit 2", "BackpackT1 1 + AmmoServicePistol 60", "OldBanknotes 5", "VestLight 1", "RepairKit 1",
	"Suppressor 1", "SilverWatch 2", "rubles 300", "MaskT2 1", "AmmoAssaultRifle 60 + Medkit 1", "LongMagazine 1 + Flashlight 1",
	"MachinePistol 1", "DoctorsKit 1", "SealedDossier 1", "rubles 400", "VestHeavy 1", "BackpackT2 1",
	"LightMachineGun 1 + AmmoLightMachineGun 60",
}
for number, reward in Config.Rewards do
	Check.equal(describe(reward), wanted[number], `reward {number}`)
	for _, item in reward.items or {} do
		Check.that(Items[item.id], `{item.id} exists`)
	end
end
Check.equal(Event.value(Config.Rewards[1]), 3 * Items.Bandage.value + 2 * Items.RadAway.value, "a reward's value")
Check.equal(Event.value(Config.Rewards[3]), 150, "rubles are worth themselves")

-- Days ----------------------------------------------------------------------------------------------------
local start = Config.Starts
Check.equal(Event.day(start - 1), nil, "no day before")
Check.equal(Event.day(start), 1, "day 1")
Check.equal(Event.day(start + DAY - 1), 1, "until midnight")
Check.equal(Event.day(start + DAY), 2, "then day 2")
Check.equal(Event.day(start + 26 * DAY - 1), 26, "day 26")
Check.equal(Event.day(start + 26 * DAY), nil, "no day after")
Check.equal(Event.ends(), start + 26 * DAY, "the end")
Check.equal(Event.status(0, 0, start - 1), "Soon", "soon")
Check.equal(Event.nextAt(0, 0, start - 100), start, "first claim at the start")
Check.equal(Event.status(0, 0, start), "Ready", "ready")
Check.equal(Event.status(1, 1, start + NOON), "Waiting", "claimed today")
Check.equal(Event.nextAt(1, 1, start + NOON), start + DAY, "the next at midnight")
Check.equal(Event.nextAt(26, 26, start + 25 * DAY), nil, "nothing after the last reward")
Check.equal(Event.nextAt(3, 26, start + 25 * DAY + NOON), nil, "nothing after the last day")
Check.equal(Event.status(26, 26, start + 25 * DAY), "Done", "all claimed")
Check.equal(Event.status(3, 3, start + 26 * DAY), "Over", "over")
Check.equal(Event.reachable(0, 0, start), 26, "everything can be had from day 1")
Check.equal(Event.reachable(1, 1, start + NOON), 26, "also after today's claim")
Check.equal(Event.reachable(0, 0, start + 2 * DAY), 24, "two missed days cost the last two")
Check.equal(Event.duration(2 * DAY + 5 * 3600 + 7), "2d 5h", "long countdown")
Check.equal(Event.duration(5 * 3600 + 12 * 60), "5h 12m", "hours")
Check.equal(Event.duration(75), "1m 15s", "minutes")

-- Old saves -----------------------------------------------------------------------------------------------
World.saves["7"] = serde.encode("json", {
	version = 1, currencies = { rubles = 100, artifactDust = 0 },
	inventory = { weapons = {}, armor = {}, consumables = {}, artifacts = {}, misc = {} }, nextUid = 1,
	progression = { level = 1, xp = 0, blueprints = {}, securePouchSlots = 0, stashTabs = 2, hideoutLevel = 1 },
	loadout = {}, crafting = {}, radSickness = false, daily = { lastClaimAt = 0, streak = 0 },
	quests = { active = {}, completed = {} }, receipts = {}, settings = {},
	stats = { firstJoin = 1, sessions = 1, extractions = 0, deaths = 0 }, cooldowns = { lastDailyClaim = 0, lastContractRefresh = 0 },
})
local other = serde.decode("json", World.saves["7"])
other.event = { id = "LastYear", claimed = 20, lastDay = 20 }
World.saves["8"] = serde.encode("json", other)

at(-2)
local function join(id)
	local player = World.join(id)
	World.enter(player)
	World.advance(1.5)
	request(player, "ClientReady")
	return player
end
local old, reused = join(7), join(8)
for name, player in { old = old, reused = reused } do
	local event = DataService.get(player).event
	Check.that(event.id == "DeadSignal" and event.claimed == 0 and event.lastDay == 0, `{name} save starts at nothing`)
end

local a, b = join(1), join(2)
local data = DataService.get(a)
local function count(id)
	local total = 0
	for _, stack in DataService.stash(data) do
		total += if stack.id == id then stack.n else 0
	end
	return total
end
local function claim(player)
	World.advance(1.1) -- past the rate limit
	return request(player, "ClaimEvent")
end
local function refused(code, message)
	local claimed, rubles, stash = data.event.claimed, data.currencies.rubles, #DataService.stash(data)
	local ok, said = claim(a)
	Check.that(not ok, message)
	Check.equal(said, code, `{message}: says why`)
	Check.that(data.event.claimed == claimed and data.currencies.rubles == rubles and #DataService.stash(data) == stash, `{message}: nothing changes`)
end

-- Prompts -------------------------------------------------------------------------------------------------
local markers = World.workspace.Lobby.Markers
local board = markers.Invite.Invite.OpenInvite
Check.that(board.ActionText == "Invite friends" and board.ObjectText == "Squad Board", "the invite board has its prompt")
Check.equal(board.KeyboardKeyCode.Name, "E", "on E")
local machine = markers.Event.Signal.OpenEvent
Check.that(machine.ActionText == "Open" and machine.ObjectText == "Dead Signal", "and so does the machine")

-- Before the start ----------------------------------------------------------------------------------------
Check.equal(a.received.ProfileSync.event.claimed, 0, "the profile says how far the player is")
refused("EventSoon", "before the start")

-- Claims --------------------------------------------------------------------------------------------------
at(1)
World.saves["1"] = nil
Check.that(claim(a), "first claim")
Check.equal(count("Bandage"), 3, "three bandages")
Check.equal(count("RadAway"), 2, "two Rad-Away")
Check.equal(data.event.claimed, 1, "marked as claimed")
Check.equal(a.received.ProfileSync.event.claimed, 1, "the client is told")
Check.that(World.saves["1"] and serde.decode("json", World.saves["1"]).event.claimed == 1, "saved at once")
Check.equal(b.received.EventClaimed.userId, a.UserId, "everybody sees the machine react")
Check.equal(b.received.EventClaimed.number, 1, "and which reward it was")
local logged = false
for _, entry in World.analytics do
	logged = logged or entry[1] == "LogCustomEvent" and entry[2] == "event_claim"
end
Check.that(logged, "analytics")
refused("EventTaken", "second claim on the same day")
at(2, 1)
Check.that(claim(a), "the next day")
Check.equal(count("AmmoServicePistol"), 60, "60 rounds")
at(3)
local before = data.currencies.rubles
Check.that(claim(a), "day 3")
Check.equal(data.currencies.rubles, before + 150, "150 rubles")

-- A missed day costs the last reward, not the next one
at(6)
Check.that(claim(a), "after two missed days")
Check.equal(data.event.claimed, 4, "comes the fourth reward")
Check.equal(count("Filter"), 2, "with its filters")

-- A full stash
at(7)
local spare = DataService.stash(data)
while #DataService.stash(data) < DataService.stashSlots(data) do
	DataService.store(data, { { uid = 0, id = "Knife", n = 1 } })
end
refused("StashFull", "a full stash")
data.event.claimed = 7 -- reward 8 is rubles only, which needs no room
before = data.currencies.rubles
Check.that(claim(a), "rubles do not need room in the stash")
Check.equal(data.currencies.rubles, before + 200, "200 rubles")
DataService.setStash(data, spare)

-- Only in the lobby
at(8)
World.advance(2)
Check.that(request(a, "JoinGate", 1, { rookie = true, items = {} }), "a leaves for the block")
World.advance(20)
Check.that(Runs.get(a), "a is in a run")
refused("NotReady", "claim during a run")
RunEnd.finish(Runs.get(a), "Extracted")
World.advance(5)
DataService.setTravelling(a, true)
refused("NotReady", "claim while travelling")
DataService.setTravelling(a, false)
Check.equal(select(2, EventService.claim(World.join(50))), "NotReady", "no claim without a save")

-- Too many requests
World.advance(3)
claim(a)
request(a, "ClaimEvent")
Check.equal(select(2, request(a, "ClaimEvent")), "Busy", "rate limited")

-- The grand prize
data.event.claimed, data.event.lastDay = 25, 25
DataService.setStash(data, {})
at(26)
Check.that(claim(a), "day 26")
Check.equal(count("LightMachineGun"), 1, "the light machine gun")
Check.equal(count("AmmoLightMachineGun"), 60, "and 60 rounds")
Check.equal(data.event.claimed, 26, "all claimed")
refused("EventDone", "nothing more after the last reward")

at(27, 0)
data.event.claimed = 10
refused("EventOver", "after the end")

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("event")
