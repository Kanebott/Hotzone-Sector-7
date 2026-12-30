--!strict
-- Quest progress. It changes the saved table it is given; the clock is passed in.
local Config = require("../Config/Quests")
local Mutants = require("../Config/Mutants")
local Items = require("../Config/Items")
local Types = require("../Types")

type Quest = Config.Quest
type State = Types.QuestState

local DAY = 24 * 60 * 60

local Quests = {}

local contracts: { [string]: Quest } = {}
for _, quest in Config.Contracts do
	contracts[quest.id] = quest
end

-- The daily quests of the day that `now` lies in: easy, medium, hard.
function Quests.daily(now: number): { Quest }
	local day = now // DAY
	local list = {}
	for tier, pool in Config.Daily do
		table.insert(list, pool[(day + tier) % #pool + 1])
	end
	return list
end

function Quests.resetsAt(now: number): number
	return (now // DAY + 1) * DAY
end

-- Empties the daily progress once a new day has begun.
local function roll(state: State, now: number)
	local day = now // DAY
	if state.day ~= day then
		state.day = day
		state.daily = {}
		state.dailyClaimed = {}
	end
end

-- `mutant` is the kind that was killed, for goal "kill".
function Quests.record(state: State, now: number, goal: string, amount: number, mutant: string?)
	roll(state, now)
	if amount <= 0 then
		return
	end
	local function add(progress: { [string]: number }, quest: Quest)
		if quest.goal == goal and (not quest.mutant or quest.mutant == mutant) then
			progress[quest.id] = math.min(quest.target, (progress[quest.id] or 0) + amount)
		end
	end
	for _, quest in Quests.daily(now) do
		add(state.daily, quest)
	end
	for _, quest in Config.Contracts do
		add(state.progress, quest)
	end
end

-- Marks a finished quest as paid and returns it, or nil and why not.
function Quests.claim(state: State, now: number, id: string): (Quest?, string?)
	roll(state, now)
	local quest, progress, claimed = contracts[id], state.progress, state.claimed
	if not quest then
		for _, daily in Quests.daily(now) do
			if daily.id == id then
				quest, progress, claimed = daily, state.daily, state.dailyClaimed
			end
		end
	end
	if not quest then
		return nil, "QuestGone"
	elseif claimed[id] then
		return nil, "QuestClaimed"
	elseif (progress[id] or 0) < quest.target then
		return nil, "QuestOpen"
	end
	claimed[id] = true
	return quest, nil
end

-- What the client draws.
function Quests.view(state: State, now: number): Types.QuestView
	roll(state, now)
	local function entry(quest: Quest, progress: { [string]: number }, claimed: { [string]: boolean }): Types.QuestEntry
		return { id = quest.id, progress = progress[quest.id] or 0, claimed = claimed[quest.id] == true }
	end
	local daily, list = {}, {}
	for _, quest in Quests.daily(now) do
		table.insert(daily, entry(quest, state.daily, state.dailyClaimed))
	end
	for _, quest in Config.Contracts do
		table.insert(list, entry(quest, state.progress, state.claimed))
	end
	return { daily = daily, contracts = list, resetsAt = Quests.resetsAt(now) }
end

function Quests.find(id: string): Quest?
	if contracts[id] then
		return contracts[id]
	end
	for _, pool in Config.Daily do
		for _, quest in pool do
			if quest.id == id then
				return quest
			end
		end
	end
	return nil
end

-- "Kill 20 Blind Ones"
function Quests.text(quest: Quest): string
	local n = quest.target
	if quest.goal == "search" then
		return `Search {n} containers`
	elseif quest.goal == "kill" then
		local name = if quest.mutant then Mutants.Types[quest.mutant].name else "mutant"
		return `Kill {n} {name}{if n > 1 then "s" else ""}`
	elseif quest.goal == "extract" then
		return if n > 1 then `Extract {n} times` else "Extract from the Sector"
	end
	return `Carry out {n} ₽ of found loot`
end

-- What the reward is worth if it is sold.
function Quests.worth(quest: Quest): number
	local total = quest.rubles or 0
	for _, item in (quest.items or {}) :: { { id: string, n: number } } do
		total += Items[item.id].value * item.n
	end
	return total
end

return Quests
