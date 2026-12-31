-- Quest rules, tracking on the server and claiming rewards.
local process = require("@lune/process")
local Check = require("./check")
local World = require("./world")

World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local shared = World.game:GetService("ReplicatedStorage").Shared
local Rules = run(shared.Logic.Quests)
local Config = run(shared.Config.Quests)
local Items = run(shared.Config.Items)
local DataService = run(server.Services.DataService)

local DAY = 24 * 60 * 60
local function fresh()
	return { day = 0, daily = {}, dailyClaimed = {}, progress = {}, claimed = {} }
end

-- Every quest is sound.
local seen = {}
local function sound(quest)
	Check.that(not seen[quest.id], `{quest.id} is used once`)
	seen[quest.id] = true
	Check.that(quest.target > 0, `{quest.id} has a target`)
	Check.that((quest.rubles ~= nil) ~= (quest.items ~= nil), `{quest.id} pays rubles or items`)
	for _, item in quest.items or {} do
		Check.that(Items[item.id], `{quest.id}: {item.id} exists`)
		Check.that(item.n <= Items[item.id].stack or item.id:match("^Ammo") ~= nil, `{quest.id}: {item.id} fits a stack`)
	end
	Check.that(Rules.text(quest) ~= "", `{quest.id} has a text`)
end
for _, pool in Config.Daily do
	for _, quest in pool do
		sound(quest)
	end
end
for _, quest in Config.Contracts do
	sound(quest)
end

-- Progress, days and claims
local state = fresh()
local now = 100 * DAY + 5
local daily = Rules.daily(now)
Check.equal(#daily, 3, "three daily quests")
Check.that(Rules.daily(now + DAY)[1].id ~= daily[1].id, "they change with the day")
Rules.record(state, now, "kill", 4, "BlindOne")
Check.equal(state.progress.c_kill, 4, "any mutant counts for a plain kill quest")
Check.equal(state.progress.c_blind, 4, "and for its own kind")
Check.equal(state.progress.c_ripper, nil, "but not for another")
Rules.record(state, now, "kill", 100, "BlindOne")
Check.equal(state.progress.c_kill, 10, "progress stops at the target")
local _, why = Rules.claim(state, now, "c_ripper")
Check.equal(why, "QuestOpen", "an open quest does not pay")
Check.that(Rules.claim(state, now, "c_kill"), "a finished one does")
_, why = Rules.claim(state, now, "c_kill")
Check.equal(why, "QuestClaimed", "once")
_, why = Rules.claim(state, now, "nothing")
Check.equal(why, "QuestGone", "unknown ids are refused")
local today = Rules.daily(now)[1]
Rules.record(state, now, today.goal, today.target, today.mutant)
Check.that(Rules.claim(state, now, today.id), "today's quest pays")
Rules.view(state, now + DAY)
Check.equal(next(state.daily), nil, "a new day starts the daily quests over")
Check.equal(next(state.dailyClaimed), nil, "and their claims")
Check.equal(state.progress.c_kill, 10, "contracts stay")

-- Claiming through the server
local player = World.join()
World.enter(player)
World.advance(1)
local data = DataService.get(player)
local function owned(id)
	local n = 0
	for _, stack in DataService.stash(data) do
		n += if stack.id == id then stack.n else 0
	end
	return n
end
Check.equal(World.request(player, "ClaimQuest", "c_first"), false, "nothing to claim yet")
data.quests.progress.c_first = 1
data.quests.progress.c_kill = 10
World.advance(2)
local money = data.currencies.rubles
Check.that(World.request(player, "ClaimQuest", "c_first"), "rubles are claimed")
Check.equal(data.currencies.rubles, money + 200, "and paid")
Check.equal(World.request(player, "ClaimQuest", "c_first"), false, "not twice")
World.advance(2)
local tabs = data.progression.stashTabs
data.progression.stashTabs = -10
local ok, code = World.request(player, "ClaimQuest", "c_kill")
Check.equal(code, "StashFull", "a full stash keeps the reward waiting")
Check.that(not data.quests.claimed.c_kill and owned("ServicePistol") == 0, "with nothing lost")
data.progression.stashTabs = tabs
World.advance(2)
Check.that(World.request(player, "ClaimQuest", "c_kill"), "with room it is claimed")
Check.that(owned("ServicePistol") == 1 and owned("AmmoServicePistol") == 24, "gun and ammunition are in the stash")

-- A played run: searching, taking loot out of the block, a kill and the way out
local roblox = require("@lune/roblox")
local V3, CF = roblox.Vector3, roblox.CFrame
local MatchService = run(server.Systems.MatchService)
local Runs = run(server.Systems.Runs)
local RunEnd = run(server.Systems.RunEnd)
local MutantService = run(server.Systems.MutantService)
MutantService.step = function() end
data.quests = fresh()
Check.that(World.deploy(player, { rookie = true, items = {} }), "a run starts")
World.advance(2)
local current = Runs.get(player)
local function walk(goal)
	local steps = 0
	while (current.root.Position - goal).Magnitude > 0.1 and steps < 800 do
		steps += 1
		local offset = goal - current.root.Position
		current.root.CFrame = CF.new(current.root.Position + offset.Unit * math.min(offset.Magnitude, 5))
		World.advance(0.25)
		current.rad = 0
		current.humanoid.Health = 100
	end
end
local searched = 0
for _, crate in World.workspace.Placeholder.Markers.Containers:GetChildren() do
	local part = if crate:IsA("Model") then crate.PrimaryPart else crate
	local prompt = part:FindFirstChildOfClass("ProximityPrompt")
	if searched >= 8 then
		break
	end
	walk(part.Position + V3.new(0, 1, 5))
	current.viewing = nil
	prompt.Triggered.fire(player)
	World.advance(9)
	current.rad = 0
	current.humanoid.Health = 100
	if current.viewing then
		searched += 1
		World.request(player, "TakeLoot", player.received.ContainerSync.id, 0)
		-- Looking into it again counts nothing.
		current.viewing = nil
		prompt.Triggered.fire(player)
		World.advance(9)
	end
end
Check.that(searched >= 3, `containers were searched ({searched})`)
Check.equal(data.quests.progress.c_search, searched, "each counts once")
local mutant = MutantService.spawn("BlindOne", current.root.Position + V3.new(30, 0, 0), 1)[1]
MutantService.hurt(mutant.id, 1000, current)
Check.equal(data.quests.progress.c_kill, 1, "a kill counts")
Check.equal(data.quests.progress.c_blind, 1, "for its kind too")
local found = 0
for id, n in current.found do
	found += Items[id].value * n
end
Check.that(found > 0, "something was found")
RunEnd.finish(current, "Extracted")
Check.equal(data.quests.progress.c_first, 1, "the extraction counts")
Check.equal(data.quests.progress.c_haul, math.min(found, 5000), "and what was carried out")

Check.finish("quests")
