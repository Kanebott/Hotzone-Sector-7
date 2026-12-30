--!strict
-- Rules of the shop without any engine calls: crate rolls and insurance.
local Shop = require("../Config/Shop")

export type State = {
	owned: { [string]: boolean },
	charms: { [string]: string }, -- by weapon id
	skins: { [string]: string }, -- by weapon id
	outfit: string,
	effect: string,
	passes: { [string]: boolean },
	policies: number, -- gear insurance
	armed: boolean, -- insure the next run
	insuredDay: number,
	insuredToday: number,
	starter: boolean,
}

local Logic = {}

function Logic.day(now: number): number
	return now // 86400
end

-- What a crate can hold of one rarity, in a fixed order.
function Logic.pool(rarity: string): { string }
	local list = {}
	for key, thing in Shop.Cosmetics do
		if not thing.only and thing.rarity == rarity then
			table.insert(list, key)
		end
	end
	table.sort(list)
	return list
end

-- Every possible outcome of a crate with its chance in percent. This is what the shop shows.
function Logic.odds(crate: string): { { key: string, percent: number } }
	local list = {}
	for _, rarity in Shop.Rarities do
		local pool = Logic.pool(rarity)
		for _, key in pool do
			table.insert(list, { key = key, percent = Shop.Crates[crate].odds[rarity] / #pool })
		end
	end
	return list
end

-- `roll` is uniform in [0, 1).
function Logic.roll(crate: string, roll: number): string
	local outcomes = Logic.odds(crate)
	local left = roll * 100
	for _, outcome in outcomes do
		left -= outcome.percent
		if left < 0 then
			return outcome.key
		end
	end
	return outcomes[#outcomes].key
end

-- Puts what came out of a crate into the collection. Returns the rubles paid for a duplicate, else 0.
function Logic.receive(state: State, key: string): number
	if state.owned[key] then
		return Shop.DuplicateRubles[Shop.Cosmetics[key].rarity]
	end
	state.owned[key] = true
	return 0
end

function Logic.insuredLeft(state: State, now: number): number
	return Shop.InsurancePerDay - (if state.insuredDay == Logic.day(now) then state.insuredToday else 0)
end

-- Uses up one policy for a run that is about to start. False: nothing was used.
function Logic.insure(state: State, now: number): boolean
	if not state.armed or state.policies < 1 or Logic.insuredLeft(state, now) < 1 then
		return false
	end
	if state.insuredDay ~= Logic.day(now) then
		state.insuredDay, state.insuredToday = Logic.day(now), 0
	end
	state.insuredToday += 1
	state.policies -= 1
	state.armed = false
	return true
end

-- The run never happened.
function Logic.refundInsurance(state: State)
	state.policies += 1
	state.insuredToday = math.max(0, state.insuredToday - 1)
end

return Logic
