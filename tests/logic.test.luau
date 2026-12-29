-- The game rules, checked against the numbers in the design document.
local process = require("@lune/process")
local Check = require("./check")
local Blocks = require("../src/shared/Config/Blocks")
local Danger = require("../src/shared/Config/Danger")
local Items = require("../src/shared/Config/Items")
local Containers = require("../src/shared/Config/Containers")
local Zones = require("../src/shared/Config/Zones")
local Guard = require("../src/shared/Logic/Guard")
local Inventory = require("../src/shared/Logic/Inventory")
local Levels = require("../src/shared/Logic/Levels")
local Loot = require("../src/shared/Logic/Loot")
local Radiation = require("../src/shared/Logic/Radiation")
local loadout = require("../src/shared/Logic/Loadout")

local uid = 0
local function nextUid()
	uid += 1
	return uid
end

-- items
for id, item in Items do
	Check.that(item.weight > 0 and item.stack >= 1 and item.value >= 0, `{id} has valid numbers`)
	Check.that(not item.price or item.price > item.value, `{id} cannot be bought and sold for profit`)
end

-- loot: every container works in every zone, and rarities follow the table
for type in Containers.Types do
	for level in Zones.Levels do
		for try = 1, 200 do
			local rolls = Loot.container(type, level, try % #Danger.Levels + 1, math.random)
			Check.that(#rolls >= Containers.Types[type].rolls.min, `{type} in {level} is never empty`)
			for _, roll in rolls do
				local allowed = Containers.Types[type].weights[Items[roll.id].category]
				if not allowed then
					Check.that(false, `{type} gave {roll.id}`)
				end
			end
		end
	end
end
for level, zone in Zones.Levels do
	local counts, total = {}, 20000
	local sum = 0
	for _ = 1, total do
		local rarity = Loot.rarity(level, 1, math.random)
		counts[rarity] = (counts[rarity] or 0) + 1
	end
	for rarity, percent in zone.loot do
		Check.near((counts[rarity] or 0) / total * 100, percent, 1.5, `{level} {rarity}`)
		sum += percent
	end
	Check.equal(sum, 100, `{level} chances add up`)
end

-- loot gets rarer and worth more with every danger level, in every zone
for id, block in Blocks.Pool do
	Check.that(Danger.Levels[block.danger], `{id} has a danger level`)
end
local function averageValue(level, danger)
	local sum = 0
	for type in Containers.Types do
		for _ = 1, 6000 do
			for _, roll in Loot.container(type, level, danger, math.random) do
				sum += Items[roll.id].value * roll.n
			end
		end
	end
	return sum / 6000 / 7
end
for level, zone in Zones.Levels do
	local lastValue, last = 0, nil
	for danger in Danger.Levels do
		local odds = Loot.odds(level, danger)
		Check.near(odds.Common + odds.Uncommon + odds.Rare + odds.Legendary, 100, 1e-6, `{level} {danger} adds up`)
		if last then
			Check.that(odds.Common < last.Common and odds.Rare > last.Rare, `{level} {danger} is rarer than {danger - 1}`)
			Check.that(zone.loot.Legendary == 0 or odds.Legendary > last.Legendary, `{level} {danger} has more legendaries`)
		end
		local value = averageValue(level, danger)
		Check.that(value > lastValue * 1.05, `{level} {danger} is worth more: {value} after {lastValue}`)
		if process.env.SHOW_LOOT then
			print(string.format("%s %d: %.0f/%.0f/%.0f/%.1f %%, %.0f rubles a container", level, danger, odds.Common, odds.Uncommon, odds.Rare, odds.Legendary, value))
		end
		lastValue, last = value, odds
	end
end

-- radiation: 1.5 % per second in red, masks reduce it, empty filters do not
Check.near(Radiation.step(0, "Red", 0, 0, nil, 10), 15, 1e-6, "red zone for 10 s")
Check.near(Radiation.step(0, "Red", 0, 0.6, 100, 10), 6, 1e-6, "red zone with a gas mask")
Check.near(Radiation.step(0, "Red", 0, 0.6, 0, 10), 15, 1e-6, "red zone with an empty filter")
Check.near(select(2, Radiation.step(0, "Red", 0, 0.6, 100, 10)), 70, 1e-6, "filters drain faster in red")
Check.equal(Radiation.step(99, "Red", 5, 0, nil, 10), 100, "the meter stops at 100")
for _ = 1, 500 do
	local levels = Radiation.layout({ "Hot", false, false, "Cold", false }, math.random)
	Check.that(table.find(levels, "Red") and table.find(levels, "Yellow"), "every run has red and yellow")
	Check.that(levels[4] ~= "Red", "cold zones are never red")
end

-- inventory
local bag = {}
Inventory.add(bag, nextUid, "RadAway", 7)
Check.equal(#bag, 2, "7 Rad-Away make two stacks")
Inventory.add(bag, nextUid, "RadAway", 2, nil, true)
Check.equal(#bag, 3, "free gear never merges with owned gear")
Check.equal(Inventory.take(bag, bag[1].uid, 6), nil, "cannot take more than there is")
Check.equal(Inventory.take(bag, bag[1].uid, 5).n, 5, "take a whole stack")
Check.equal(Inventory.value(bag), 2 * Items.RadAway.value, "free gear has no value")

-- loadout
local stash = {}
Inventory.add(stash, nextUid, "BoltRifle", 1)
Inventory.add(stash, nextUid, "ScrapMetal", 10)
Inventory.add(stash, nextUid, "ScrapMetal", 10)
local gear, left = loadout(stash, { rookie = true, items = { { uid = stash[1].uid, n = 1 } } }, 30, nextUid)
Check.equal(#left, 2, "gear leaves the stash")
Check.equal(#stash, 3, "the original stash is untouched")
Check.that(gear[1].bound == nil and Inventory.ofCategory(gear, "backpack").bound, "the kit only fills gaps")
local function problem(items)
	return select(3, loadout(stash, { rookie = false, items = items }, 30, nextUid))
end
Check.equal(problem({ { uid = 9999, n = 1 } }), "NotOwned", "unknown uid")
Check.equal(problem({ { uid = stash[1].uid, n = 1 }, { uid = stash[1].uid, n = 1 } }), "NotOwned", "same item twice")
Check.equal(problem({ { uid = stash[2].uid, n = 10 }, { uid = stash[3].uid, n = 10 } }), "TooHeavy", "over the limit")

-- levels
Check.equal(Levels.add(1, 0, 99), 1, "99 xp is not enough")
local level, xp, gained = Levels.add(1, 0, 100 + 140 + 5)
Check.that(level == 3 and xp == 5 and gained == 2, "two level-ups at once")
Check.equal(Levels.add(50, 0, 1e6), 50, "level 50 is the end")

-- client input
local nan = 0 / 0
Check.that(not Guard.args({ "int" }, nan), "NaN")
Check.that(not Guard.args({ "int" }, -1), "negative")
Check.that(not Guard.args({ "int" }, 1.5), "fraction")
Check.that(not Guard.args({ "int" }, "1"), "text as number")
Check.that(not Guard.args({ "int" }), "missing argument")
Check.that(not Guard.args({ "int" }, 1, 2), "extra argument")
Check.that(not Guard.args({ "id" }, "Nope"), "unknown item")
Check.that(not Guard.args({ "loadout" }, { rookie = true }), "loadout without items")
Check.that(not Guard.args({ "loadout" }, { rookie = true, items = { a = 1 } }), "loadout as dictionary")
Check.that(not Guard.args({ "loadout" }, { rookie = true, items = { { uid = 1, n = 0 } } }), "zero items")
Check.that(Guard.args({ "loadout" }, { rookie = true, items = { { uid = 1, n = 1 } } }), "a valid loadout")
local allow = Guard.limiter(2, 1)
Check.that(allow(0) and allow(0) and not allow(0) and allow(0.6), "rate limit")

-- director
local Director = require("../src/shared/Logic/Director")
local Mutants = require("../src/shared/Config/Mutants")
Check.that(not table.find(Director.allowed("Red", 179, nil), "PackHunter"), "no Pack Hunters in the first 3 minutes")
Check.that(table.find(Director.allowed("Red", 180, nil), "PackHunter"), "Pack Hunters after that")
Check.that(not table.find(Director.allowed("Red", 60, "PackHunter"), "PackHunter"), "not even on their own markers")
Check.that(not table.find(Director.allowed("Red", 600, nil), "BlindOne"), "Blind Ones avoid red zones")
Check.that(Director.wanted(12, 900, 1, 1.5) <= Mutants.Director.cap, "the director has a limit")
Check.equal(Director.groupSize("PackHunter", 2, math.random), 0, "no pack without room for a whole one")
local Weapons = require("../src/shared/Config/Weapons")
local weapons = 0
for id in Weapons.Types do
	weapons += 1
	Check.that(Items[id] and Items[id].category == "weapon", `{id} is an item`)
end
Check.equal(weapons, 12, "twelve weapons")
for id, item in Items do
	Check.that(item.category ~= "weapon" or Weapons.Types[id], `{id} can fight`)
end

Check.finish("logic")
