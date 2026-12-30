--!strict
-- When the event runs and what may be claimed. All times are Unix time; a day of the event is a UTC day.
-- `claimed` is how many rewards a player has, `lastDay` the day of the event of the last claim.
local Config = require("../Config/Event")
local Items = require("../Config/Items")

local DAY = 24 * 60 * 60

export type Status = "Soon" | "Ready" | "Waiting" | "Done" | "Over" -- Waiting: claimed today; Done: claimed all

local Event = {}

function Event.ends(): number
	return Config.Starts + Config.Days * DAY
end

-- 1 to Days; nil before and after.
function Event.day(now: number): number?
	if now < Config.Starts or now >= Event.ends() then
		return nil
	end
	return (now - Config.Starts) // DAY + 1
end

function Event.status(claimed: number, lastDay: number, now: number): Status
	if now < Config.Starts then
		return "Soon"
	elseif claimed >= Config.Days then
		return "Done"
	elseif now >= Event.ends() then
		return "Over"
	end
	-- `>=`: a clock that runs behind gives nothing twice.
	return if lastDay >= (Event.day(now) :: number) then "Waiting" else "Ready"
end

-- When the next claim is possible: `now` if it is, nil if there is none any more.
function Event.nextAt(claimed: number, lastDay: number, now: number): number?
	local status = Event.status(claimed, lastDay, now)
	if status == "Soon" then
		return Config.Starts
	elseif status == "Ready" then
		return now
	elseif status == "Waiting" then
		local at = Config.Starts + lastDay * DAY
		return if at < Event.ends() then at else nil
	end
	return nil
end

-- The last reward this player can still get by claiming every day from now on.
function Event.reachable(claimed: number, lastDay: number, now: number): number
	local day = Event.day(now)
	if now < Config.Starts then
		return Config.Days
	elseif not day then
		return claimed
	end
	local days = Config.Days - day + (if lastDay >= day then 0 else 1)
	return math.min(Config.Days, claimed + days)
end

-- What a reward is worth in rubles.
function Event.value(reward: Config.Reward): number
	local total = reward.rubles or 0
	for _, item in reward.items or {} do
		total += Items[item.id].value * item.n
	end
	return total
end

-- "2d 5h", "5h 12m", "12m 30s"
function Event.duration(seconds: number): string
	local left = math.max(0, math.ceil(seconds))
	if left >= DAY then
		return `{left // DAY}d {left % DAY // 3600}h`
	elseif left >= 3600 then
		return `{left // 3600}h {left % 3600 // 60}m`
	end
	return `{left // 60}m {left % 60}s`
end

return Event
