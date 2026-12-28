--!strict
-- Rolls container contents: rarity from the radiation zone, category from the container type.
local Items = require("../Config/Items")
local Zones = require("../Config/Zones")
local Containers = require("../Config/Containers")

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

function Loot.rarity(level: string, random: Random01): string
	local table = (Zones.Levels :: any)[level].loot
	local roll = random() * 100
	for _, rarity in RARITIES do
		roll -= table[rarity]
		if roll < 0 then
			return rarity
		end
	end
	return "Common"
end

local function pick(rarity: string, weights: { [string]: number }, random: Random01): string?
	local perCategory: { [string]: number } = {}
	for _, id in byRarity[rarity] do
		local category = Items[id].category
		perCategory[category] = (perCategory[category] or 0) + 1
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
		local weight = (weights[category] or 0) / perCategory[category]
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

function Loot.container(containerType: string, level: string, random: Random01): { Roll }
	local container = Containers.Types[containerType]
	local rolls = {}
	local count = container.rolls.min + math.floor(random() * (container.rolls.max - container.rolls.min + 1))
	for _ = 1, count do
		-- A container without items of the rolled rarity falls back to the next lower one.
		local rarity = table.find(RARITIES, Loot.rarity(level, random)) :: number
		local id: string?
		while rarity >= 1 and not id do
			id = pick(RARITIES[rarity], container.weights, random)
			rarity -= 1
		end
		if id then
			local item = Items[id]
			local n = if item.category == "ammo" then 10 + math.floor(random() * 21) else 1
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
