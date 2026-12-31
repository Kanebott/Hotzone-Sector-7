--!strict
-- Quest progress and rewards of the season. No engine calls.
local Season = require("../Config/Season")

export type State = {
	id: string,
	points: number,
	premium: boolean,
	claimed: { [string]: boolean }, -- "f5" or "p5"
	day: number,
	week: number,
	progress: { [string]: number }, -- by quest key
}

local Logic = {}

function Logic.running(now: number): boolean
	return now >= Season.Starts and now < Season.Starts + Season.Weeks * 7 * 86400
end

function Logic.secondsLeft(now: number): number
	return math.max(0, Season.Starts + Season.Weeks * 7 * 86400 - now)
end

local function pick(list: { Season.Quest }, count: number, turn: number): { Season.Quest }
	local picked = {}
	for index = 0, count - 1 do
		table.insert(picked, list[(turn * count + index) % #list + 1])
	end
	return picked
end

-- The quests that give points change every Season.ResetHours, counted from the start of the season.
local PERIOD = Season.ResetHours * 3600

local function period(now: number): number
	return (now - Season.Starts) // PERIOD
end

function Logic.resetsAt(now: number): number
	return Season.Starts + (period(now) + 1) * PERIOD
end

function Logic.daily(now: number): { Season.Quest }
	return pick(Season.Daily, Season.DailyCount, period(now))
end

function Logic.weekly(now: number): { Season.Quest }
	return pick(Season.Weekly, Season.WeeklyCount, period(now))
end

-- Starts a new season, or a new set of quests, where one has begun. `day` and `week` hold the number of the period.
function Logic.roll(state: State, now: number)
	if state.id ~= Season.Id then
		state.id, state.points, state.premium, state.claimed = Season.Id, 0, false, {}
		state.day, state.week, state.progress = -1, -1, {}
	end
	local current = period(now)
	if state.day ~= current or state.week ~= current then
		state.day, state.week = current, current
		state.progress = {}
	end
end

-- What one run added. Points are given the moment a quest is full.
function Logic.record(state: State, now: number, stats: { [string]: number })
	if not Logic.running(now) then
		return
	end
	Logic.roll(state, now)
	for index, quests in { Logic.daily(now), Logic.weekly(now) } do
		for _, quest in quests do
			local before = state.progress[quest.key] or 0
			local after = math.min(quest.goal, before + (stats[quest.stat] or 0))
			if after > before then
				state.progress[quest.key] = after
				if after >= quest.goal then
					state.points += if index == 1 then Season.DailyPoints else Season.WeeklyPoints
				end
			end
		end
	end
end

function Logic.tier(state: State): number
	return math.min(Season.Tiers, state.points // Season.PointsPerTier)
end

-- The reward, or nil and why not. Marks it claimed.
function Logic.claim(state: State, tier: number, premium: boolean): (Season.Reward?, string?)
	local reward = (if premium then Season.Premium else Season.Free)[tier]
	local mark = (if premium then "p" else "f") .. tier
	if not reward then
		return nil, "NotAllowed"
	elseif premium and not state.premium then
		return nil, "Locked"
	elseif Logic.tier(state) < tier then
		return nil, "Locked"
	elseif state.claimed[mark] then
		return nil, "NotNeeded"
	end
	state.claimed[mark] = true
	return reward, nil
end

return Logic
