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

-- The odds of each rarity in percent.
function Loot.odds(level: string, danger: number): { [string]: number }
	local base = (Zones.Levels :: any)[level].loot
	local luck = Danger.Levels[danger].luck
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

function Loot.rarity(level: string, danger: number, random: Random01): string
	local odds = Loot.odds(level, danger)
	local roll = random() * 100
	for _, rarity in RARITIES do
		roll -= odds[rarity]
		if roll < 0 then
			return rarity
		end
	end
	return "Common"
end

local function pick(rarity: string, weights: { [string]: number }, bias: number, random: Random01): string?
	local perCategory: { [string]: number } = {}
	for _, id in byRarity[rarity] do
		local category = Items[id].category
		perCategory[category] = (perCategory[category] or 0) + Items[id].value ^ bias
	end
	local total = 0
	for category in perCategory do
		total += weights[category] or 0
	end
	if total == 0 then
		return nil
	end
	local roll = random() * total
	local last: string?
	for _, id in byRarity[rarity] do
		local category = Items[id].category
		local weight = (weights[category] or 0) * Items[id].value ^ bias / perCategory[category]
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
	for _ = 1, count do
		-- A container without items of the rolled rarity falls back to the next lower one.
		local rarity = table.find(RARITIES, Loot.rarity(level, danger, random)) :: number
		local id: string?
		while rarity >= 1 and not id do
			id = pick(RARITIES[rarity], container.weights, config.valueBias, random)
			rarity -= 1
		end
		if id then
			local item = Items[id]
			-- Dearer rounds come in smaller piles, so a find is worth about the same whatever gun it is for.
			local n = if item.category == "ammo" then math.ceil((10 + math.floor(random() * 21)) / item.value) else 1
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
