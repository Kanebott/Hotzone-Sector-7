--!strict
-- Rolls container contents: rarity from the radiation zone and the danger of the map, category from the container type.
local Items = require("../Config/Items")
local Zones = require("../Config/Zones")
local Containers = require("../Config/Containers")
local Danger = require("../Config/Danger")

export type Roll = { id: string, n: number }
type Random01 = () -> number

local RARITIES = { "Common", "Uncommon", "Rare", "Legendary" }

local Loot = {}

-- Stable order, so the same random numbers always give the same loot.
local byRarity: { [string]: { string } } = {}
for _, rarity in RARITIES do
	byRarity[rarity] = {}
end
for id, item in Items do
	if not item.noLoot then
		table.insert(byRarity[item.rarity], id)
	end
end
for _, ids in byRarity do
	table.sort(ids)
end

-- The odds of each rarity in percent. `more`: the luck of a special crate.
function Loot.odds(level: string, danger: number, more: number?): { [string]: number }
	local base = (Zones.Levels :: any)[level].loot
	local luck = Danger.Levels[danger].luck * (more or 1)
	local odds: { [string]: number } = {}
	local total = 0
	for step, rarity in RARITIES do
		odds[rarity] = base[rarity] * luck ^ (step - 1)
		total += odds[rarity]
	end
	for rarity, chance in odds do
		odds[rarity] = chance / total * 100
	end
	return odds
end

function Loot.rarity(level: string, danger: number, random: Random01, more: number?): string
	local odds = Loot.odds(level, danger, more)
	local roll = random() * 100
	for _, rarity in RARITIES do
		roll -= odds[rarity]
		if roll < 0 then
			return rarity
		end
	end
	return "Common"
end

-- What an item is drawn as: itself if the container names it, otherwise its category.
local function group(id: string, weights: { [string]: number }): string
	return if weights[id] then id else Items[id].category
end

local function pick(rarity: string, weights: { [string]: number }, bias: number, random: Random01): string?
	local perGroup: { [string]: number } = {}
	for _, id in byRarity[rarity] do
		local key = group(id, weights)
		perGroup[key] = (perGroup[key] or 0) + Items[id].value ^ bias
	end
	local total = 0
	for key in perGroup do
		total += weights[key] or 0
	end
	if total == 0 then
		return nil
	end
	local roll = random() * total
	local last: string?
	for _, id in byRarity[rarity] do
		local key = group(id, weights)
		local weight = (weights[key] or 0) * Items[id].value ^ bias / perGroup[key]
		if weight > 0 then
			last = id
			roll -= weight
			if roll < 0 then
				break
			end
		end
	end
	return last
end

-- The weights that leave only what the container always holds.
local function only(container: Containers.Container, sure: string): { [string]: number }
	local weights = { [sure] = 1 }
	for key, weight in container.weights do
		if weight == 0 then
			weights[key] = 0
		end
	end
	return weights
end

function Loot.container(containerType: string, level: string, danger: number, random: Random01): { Roll }
	local container = Containers.Types[containerType]
	local rolls = {}
	local count = container.rolls.min + math.floor(random() * (container.rolls.max - container.rolls.min + 1))
	local config = Danger.Levels[danger]
	-- Furniture holds the everyday finds of a green zone wherever it stands. A harder map still makes them better and more.
	level = if container.furniture then "Green" else level
	if random() < config.extraItem * (if container.furniture then Containers.FurnitureExtra else 1) then
		count += 1
	end
	for number = 1, count do
		local rolled = table.find(RARITIES, Loot.rarity(level, danger, random, container.luck)) :: number
		local sure = if number == 1 then container.sure else nil
		local weights = if sure then only(container, sure) else container.weights
		-- A container without items of the rolled rarity falls back to the next lower one, and then to the higher ones.
		local id: string?
		for step = rolled, 1, -1 do
			id = id or pick(RARITIES[step], weights, config.valueBias, random)
		end
		for step = rolled + 1, #RARITIES do
			id = id or pick(RARITIES[step], weights, config.valueBias, random)
		end
		if id then
			local item = Items[id]
			local amounts = container.amounts or {}
			local n = 1
			if item.category == "ammo" then
				-- Dearer rounds come in smaller piles, so a find is worth about the same whatever gun it is for.
				n = math.ceil((10 + math.floor(random() * 21)) * (amounts.ammo or 1) / item.value)
			elseif amounts[id] then
				n = math.min(item.stack, 1 + math.floor(random() * amounts[id]))
			end
			table.insert(rolls, { id = id, n = n })
		end
	end
	return rolls
end

function Loot.artifact(random: Random01): string
	local ids = {}
	for _, id in byRarity.Legendary do
		if Items[id].category == "artifact" then
			table.insert(ids, id)
		end
	end
	return ids[1 + math.floor(random() * #ids)]
end

return Loot
