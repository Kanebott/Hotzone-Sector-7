-- The game rules, checked against the numbers in the design document.
local process = require("@lune/process")
local Check = require("./check")
local Blocks = require("../src/shared/Config/Blocks")
local Danger = require("../src/shared/Config/Danger")
local Items = require("../src/shared/Config/Items")
local MapIntel = require("../src/shared/Logic/MapIntel")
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
				local weights = Containers.Types[type].weights
				local allowed = weights[roll.id] or weights[Items[roll.id].category]
				if not allowed or allowed == 0 then
					Check.that(false, `{type} gave {roll.id}`)
				end
			end
		end
	end
end
-- loot fits the name: every weight means something, and the first thing in a crate is what it is named for
local categories = {}
for _, item in Items do
	categories[item.category] = true
end
for type, container in Containers.Types do
	for key in container.weights do
		Check.that(categories[key] or Items[key], `{type}: {key} is a category or an item`)
	end
	for key in container.amounts or {} do
		Check.that(key == "ammo" or Items[key] and Items[key].stack > 1, `{type}: there can be several {key}`)
	end
	local sure = container.sure
	if sure then
		for try = 1, 300 do
			local first = Loot.container(type, "Green", try % #Danger.Levels + 1, math.random)[1]
			if first.id ~= sure and Items[first.id].category ~= sure then
				Check.that(false, `{type} started with {first.id}, not {sure}`)
			end
		end
	end
end
for _, type in { "WeaponCase", "GunSafe", "AirDrop", "SmugglerTrunk", "ArmyTruck" } do
	for _ = 1, 500 do
		for _, roll in Loot.container(type, "Yellow", 2, math.random) do
			if roll.id == "Knife" or roll.id == "Crowbar" or roll.id == "Axe" then
				Check.that(false, `{type} holds guns, not a {roll.id}`)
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
local heavy = { { uid = stash[2].uid, n = 10 }, { uid = stash[3].uid, n = 10 } } -- 40 kg
Check.equal(problem(heavy), nil, "gear taken in weighs half, so 40 kg fit 30")
Check.equal(select(3, loadout(stash, { rookie = false, items = heavy }, 19, nextUid)), "TooHeavy", "over the limit")

-- weight: what came in weighs half, what is picked up weighs in full
local taken = loadout(stash, { rookie = false, items = heavy }, 30, nextUid)
Check.near(Inventory.weight(taken), 20, 1e-6, "the loadout at half")
Inventory.add(taken, nextUid, "RadAway", 1)
Inventory.add(taken, nextUid, "ScrapMetal", 1)
Check.near(Inventory.weight(taken), 20 + Items.RadAway.weight + Items.ScrapMetal.weight, 1e-6, "pickups in full")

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
Check.equal(weapons, 20, "twenty weapons")
for id, item in Items do
	Check.that(item.category ~= "weapon" or Weapons.Types[id], `{id} can fight`)
end

-- attachments
local Parts = require("../src/shared/Config/Attachments")
local Attachments = require("../src/shared/Logic/Attachments")
Check.equal(#Parts.Order, 22, "twenty-two attachments")
for id, part in Parts.Types do
	local item = Items[id]
	Check.that(item and item.category == "attachment" and item.price, `{id} is an item that can be bought`)
	Check.that(table.find(Parts.Slots, part.slot) and table.find(Parts.Order, id), `{id} has a slot and a place in the list`)
	local material = 0
	for _, need in part.needs do
		material += if need.kept then 0 else Items[need.id].value * need.n
	end
	Check.that(material > item.value, `{id} cannot be crafted and sold for profit`)
	local learned = false
	for _, other in Items do
		learned = learned or other.unlocks == id
	end
	Check.equal(learned, part.blueprint == true, `{id}: blueprint`)
	local used = false
	for gun in Parts.Guns do
		used = used or Attachments.fits(gun, id)
	end
	Check.that(used, `{id} fits something`)
end
for gun, list in Parts.Guns do
	Check.that(Items[gun].category == "weapon", `{gun} is a weapon`)
	for _, id in list do
		local weapon = Attachments.compute(gun, { [Parts.Types[id].slot] = id })
		Check.that(weapon.damage > 0 and weapon.noise > 0 and weapon.magazine % 1 == 0, `{gun} works with {id}`)
	end
end
local quiet = Attachments.compute("AssaultRifle", { Muzzle = "Suppressor", Magazine = "LongMagazine" })
Check.equal(quiet.noise, 16, "a suppressed rifle is heard from 16 m")
Check.equal(quiet.magazine, 45, "45 rounds in the long magazine")
local rack: { any } = {}
Inventory.add(rack, nextUid, "AssaultRifle", 1, 80)
Inventory.add(rack, nextUid, "Suppressor", 1)
Inventory.add(rack, nextUid, "OilCan", 2)
Inventory.add(rack, nextUid, "ScrapMetal", 4)
local rifle, clean = rack[1], Inventory.copy({ rack[1] })
Check.that(Attachments.fit(rack, rifle.uid, rack[3].uid, nextUid) and rifle.mods.Muzzle == "OilCan", "a part goes on")
Check.near(Inventory.weight({ rifle }), 4.8, 1e-6, "and weighs something")
Check.equal(clean[1].mods, nil, "copies made before stay as they were")
Check.that(Attachments.fit(rack, rifle.uid, rack[2].uid, nextUid) and rifle.mods.Muzzle == "Suppressor", "another takes its place")
Check.equal(Attachments.owned(rack, "OilCan"), 2, "and the old one comes back")
Check.equal(select(2, Attachments.fit(rack, rifle.uid, rack[3].uid, nextUid)), "DoesNotFit", "scrap is not a part")
local moved = {}
local out = Inventory.take(rack, rifle.uid, 1)
Inventory.add(moved, nextUid, out.id, out.n, out.dur, out.bound, out.mods)
Check.equal(moved[1].mods.Muzzle, "Suppressor", "parts travel with the gun")
Check.that(Attachments.remove(moved, moved[1].uid, nil, nextUid) and moved[1].mods == nil and #moved == 2, "everything comes off again")
Check.equal(Attachments.clean("DoubleBarrel", { Muzzle = "Suppressor", Stock = "StockPad", Optic = "Gone" }).Muzzle, nil, "old saves are cleaned")
Check.that(not Attachments.pay(rack, "OilCan"), "no crafting without the tools")
Inventory.add(rack, nextUid, "Toolset", 1)
Check.that(Attachments.pay(rack, "OilCan"), "crafting with everything there")
Check.that(Attachments.owned(rack, "ScrapMetal") == 1 and Attachments.owned(rack, "Toolset") == 1, "uses the scrap and keeps the tools")
Check.that(not Guard.args({ "int", "slot" }, 1, "Nose") and Guard.args({ "int", "slot" }, 1, "All"), "slots are checked")

-- Furniture: found everywhere, so it is worth less than a real container and more on harder maps.
do
	local function worth(furniture: boolean, danger: number): number
		local sum, kinds = 0, 0
		for type, config in Containers.Types do
			if (config.furniture == true) == furniture then
				kinds += 1
				for _ = 1, 3000 do
					for _, roll in Loot.container(type, "Yellow", danger, math.random) do
						sum += Items[roll.id].value * roll.n
					end
				end
			end
		end
		return sum / kinds / 3000
	end
	Check.that(worth(true, 1) < worth(false, 1) / 2, "furniture is worth less than half a container")
	Check.that(worth(true, 4) > worth(true, 1) * 1.3, "furniture pays more on the hardest maps")
end

-- Signs for exits under the street lead to a door until the player is on the same level.
do
	local V3 = require("@lune/roblox").Vector3
	local exits = { { id = 1, kind = "Metro", position = V3.new(0, -12, 0), size = V3.one }, { id = 2, kind = "Truck", position = V3.new(90, 7, 0), size = V3.one } }
	local doors = { V3.new(300, 3, 0), V3.new(40, 3, 0) }
	local street = MapIntel.guide(exits :: any, doors, V3.new(60, 3, 0))
	Check.equal(street[1].position, doors[2], "from the street the sign points at the nearest stairs")
	Check.that(street[1].rise < 0, "and says that it is below")
	Check.equal(street[2].position, exits[2].position, "an exit on the street is shown where it is")
	local tunnel = MapIntel.guide(exits :: any, doors, V3.new(60, -16, 0))
	Check.equal(tunnel[1].position, exits[1].position, "down there it points at the exit")
	Check.equal(tunnel[2].position, doors[2], "and the way to the street goes up the stairs")
	Check.equal(MapIntel.guide(exits :: any, nil, V3.new(60, 3, 0))[1].position, exits[1].position, "a block without doors still works")
end

-- Splitting a stack, and ammunition from before every gun had its own -------------------------------------------
do
	local AmmoConvert = require("../src/shared/Logic/AmmoConvert")
	local Weapons = require("../src/shared/Config/Weapons")
	for id, weapon in Weapons.Types do
		Check.that((weapon.magazine ~= nil) == (weapon.ammo ~= nil), `{id}: a gun with a magazine has its ammunition`)
		if weapon.ammo then
			Check.that(table.find({ "AmmoLight", "AmmoMedium", "AmmoHeavy" }, weapon.ammo), `{id} fires light, medium or heavy`)
			Check.equal(Items[weapon.ammo].category, "ammo", `{id}'s ammunition is an item`)
		end
	end

	local stacks = {}
	Inventory.add(stacks, nextUid, "AmmoMedium", 40)
	local first = stacks[1].uid
	Check.that(not Inventory.split(stacks, nextUid, first, 0) and not Inventory.split(stacks, nextUid, first, 40), "a part, not nothing and not all")
	local part = Inventory.split(stacks, nextUid, first, 15)
	Check.that(part and part.n == 15 and stacks[1].n == 25 and #stacks == 2, "15 of 40 are a stack of their own")

	local function old(list: { any }): number
		local total = 0
		for _, stack in list do
			total += Items[stack.id].value * stack.n
		end
		return total
	end
	-- No gun: one for one.
	local none = { { uid = 1, id = "Ammo", n = 47 } }
	Check.equal(AmmoConvert.apply(none, {}), 0, "no rubles left over")
	Check.that(none[1].id == "AmmoLight" and none[1].n == 47, "who has no gun gets light rounds")
	-- A bolt rifle: worth the same, the rest in rubles, and no stack more.
	local bolt = { { uid = 1, id = "BoltRifle", n = 1 }, { uid = 2, id = "Ammo", n = 50 }, { uid = 3, id = "Ammo", n = 2 } }
	local rubles = AmmoConvert.apply(bolt, {})
	Check.that(bolt[2].id == "AmmoMedium" and bolt[2].n == 25 and bolt[3].n == 1, "medium rounds for the bolt rifle")
	Check.equal(old({ bolt[2], bolt[3] }) + rubles, 52, "nothing gained, nothing lost")
	-- The packed gun comes first for packed rounds; the others share what is left in the stash.
	local mixed = {
		{ uid = 1, id = "AssaultRifle", n = 1 },
		{ uid = 2, id = "ServicePistol", n = 1 },
		{ uid = 3, id = "Ammo", n = 60 },
		{ uid = 4, id = "Ammo", n = 60 },
		{ uid = 5, id = "Ammo", n = 60 },
	}
	AmmoConvert.apply(mixed, { 2, 3 })
	Check.equal(mixed[3].id, "AmmoLight", "packed rounds fit the packed gun")
	Check.that(mixed[4].id == "AmmoLight" and mixed[5].id == "AmmoMedium", "stored rounds go round the guns, the packed one first")
end

-- A kind for every gun becomes light, medium or heavy, worth the same.
do
	local AmmoConvert = require("../src/shared/Logic/AmmoConvert")
	local stacks = { { uid = 1, id = "AmmoShotgun", n = 7 }, { uid = 2, id = "AmmoRevolver", n = 9 }, { uid = 3, id = "AmmoDoubleBarrel", n = 1 } }
	Check.equal(AmmoConvert.merge(stacks), 4, "what makes no whole round is paid")
	Check.that(#stacks == 2 and stacks[1].id == "AmmoHeavy" and stacks[1].n == 3, "7 shells of 2 are 3 heavy rounds of 4")
	Check.that(stacks[2].id == "AmmoLight" and stacks[2].n == 18, "revolver rounds are light")
end

Check.finish("logic")
