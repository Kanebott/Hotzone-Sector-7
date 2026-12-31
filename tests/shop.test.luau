--!strict
-- The shop: purchases, crates, looks, insurance, the season.
local process = require("@lune/process")
local Enum = require("@lune/roblox").Enum
local Check = require("./check")
local World = require("./world")

World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local shared = World.game:GetService("ReplicatedStorage").Shared
local Shop = run(shared.Config.Shop)
local Season = run(shared.Config.Season)
local Logic = run(shared.Logic.Shop)
local SeasonLogic = run(shared.Logic.Season)
local DataService = run(server.Services.DataService)
local Runs = run(server.Systems.Runs)
local RunEnd = run(server.Systems.RunEnd)
local market = World.game:GetService("MarketplaceService")
local Players = World.game:GetService("Players")

-- Ids as Kane would fill them in. The config is frozen, its tables are not.
local next = 1000
for _, list in { Shop.Passes, Shop.Products } do
	for _, sale in list do
		next += 1
		sale.id = next
	end
end

local player = World.join()
World.enter(player)
World.advance(2)
local data = DataService.get(player)
local function request(name: string, ...: any)
	World.advance(2)
	return World.request(player, name, ...)
end
local function buy(key: string, receipt: string)
	local result
	World.spawn(function()
		result = market.ProcessReceipt({ PlayerId = player.UserId, ProductId = Shop.Products[key].id, PurchaseId = receipt })
	end)
	World.advance(3)
	return result
end

-- Odds are complete and true -------------------------------------------------------------------------------
for _, key in Shop.CrateOrder do
	local total = 0
	for _, outcome in Logic.odds(key) do
		total += outcome.percent
		Check.that(not Shop.Cosmetics[outcome.key].only, `{key}: nothing exclusive falls out`)
	end
	Check.that(math.abs(total - 100) < 1e-6, `{key}: the chances add up to 100`)
	Check.equal(Logic.roll(key, 0), Logic.odds(key)[1].key, "the first roll")
	Check.that(Shop.Cosmetics[Logic.roll(key, 0.999999)].rarity == "Legendary", "the last roll")
end

-- Receipts ------------------------------------------------------------------------------------------------
local rubles = data.currencies.rubles
Check.equal(buy("Rubles1", "a"), Enum.ProductPurchaseDecision.PurchaseGranted, "a pouch of rubles")
Check.equal(data.currencies.rubles, rubles + 1000, "the rubles arrive")
Check.equal(buy("Rubles1", "a"), Enum.ProductPurchaseDecision.PurchaseGranted, "asked again")
Check.equal(data.currencies.rubles, rubles + 1000, "but paid out once")
Check.that(World.saves[tostring(player.UserId)]:find('"a"'), "the receipt is saved")

buy("Starter", "b")
Check.that(data.shop.starter and data.shop.owned.CharmFirstOut, "starter pack")
Check.equal(select(2, request("ShopBuy", "Starter")), "Owned", "only once")

local owned = 0
for index = 1, 60 do
	local before = data.currencies.rubles
	buy("CrateBlackSite", `crate{index}`)
	local found = player.received.CrateResult
	if found.rubles > 0 then
		Check.equal(data.currencies.rubles, before + found.rubles, "a duplicate pays rubles")
	else
		owned += 1
		Check.that(data.shop.owned[found.key], "a new look is kept")
	end
end
Check.that(owned > 5, "crates give looks")

-- Passes and buying -----------------------------------------------------------------------------------------
local slots = DataService.stashSlots(data)
Check.equal(slots, 65, "the stash holds 65 slots")
market.PromptGamePassPurchaseFinished.fire(player, Shop.Passes.Stash.id, true)
Check.equal(DataService.stashSlots(data), slots + 40, "stash pass")
Check.equal(select(2, request("ShopBuy", "pass:Stash")), "Owned", "a pass is bought once")
Check.that(request("ShopBuy", "Rubles2"), "opens Roblox's window")
Check.equal(World.prompts[#World.prompts].id, Shop.Products.Rubles2.id, "for that product")

-- Looks -------------------------------------------------------------------------------------------------------
data.shop.owned = {}
data.currencies.rubles = 100000
Check.that(request("BuyCosmetic", "CharmBolt"), "buy a charm")
Check.equal(data.currencies.rubles, 99200, "for rubles")
Check.equal(select(2, request("BuyCosmetic", "CharmIce")), "NotAllowed", "season looks are not sold")
Check.that(request("EquipCosmetic", "charm:BoltRifle", "CharmBolt"), "on a gun")
Check.equal(data.shop.charms.BoltRifle, "CharmBolt", "kept by gun")
Check.equal(select(2, request("EquipCosmetic", "outfit", "CharmBolt")), "NotAllowed", "a charm is no outfit")
Check.equal(select(2, request("EquipCosmetic", "outfit", "OutfitMedic")), "NotOwned", "not without owning it")
Check.equal(select(2, request("PlayEmote", "EmoteWave")), "NotOwned", "nor an emote")
request("BuyCosmetic", "OutfitMedic")
Check.that(request("EquipCosmetic", "outfit", "OutfitMedic"), "wear it")

-- Insurance ----------------------------------------------------------------------------------------------------
Check.equal(select(2, request("ArmInsurance", true)), "NotOwned", "needs a policy")
buy("Insurance5", "ins")
for index = 1, 4 do
	Check.equal(request("ArmInsurance", true), index <= 3, `insured run {index}`)
	local uid = data.nextUid
	data.nextUid += 1
	table.insert(data.inventory.weapons, { uid = uid, id = "ServicePistol", n = 1, dur = 100 })
	local ok = World.deploy(player, { rookie = false, items = { { uid = uid, n = 1 } } })
	Check.that(ok, "deploy")
	World.advance(1)
	RunEnd.finish(Runs.get(player), "Died", "Radiation")
	World.advance(6)
	local back = player.received.RunEnded.insured
	Check.equal(back, if index <= 3 then "ServicePistol" else nil, `the gun comes back in run {index}`)
end
Check.equal(data.shop.policies, 2, "three used, the daily limit")

-- Season ------------------------------------------------------------------------------------------------------
local state = data.season
local half = Season.ResetHours * 3600
Check.equal(SeasonLogic.resetsAt(Season.Starts + 100), Season.Starts + half, "the quests start over after 12 hours")
do
	local early = { id = "", points = 0, premium = false, claimed = {}, day = -1, week = -1, progress = {} }
	local all = { runs = 9, extractions = 9, kills = 99, containers = 99, loot = 99999, hotExtracts = 9 }
	SeasonLogic.record(early, Season.Starts + 100, all)
	local paid = early.points
	SeasonLogic.record(early, Season.Starts + half - 1, all)
	Check.equal(early.points, paid, "once in 12 hours")
	SeasonLogic.record(early, Season.Starts + half, all)
	Check.equal(early.points, 2 * paid, "and again after it")
end
state.id = ""
SeasonLogic.roll(state, Season.Starts + 100)
for _ = 1, 3 do
	SeasonLogic.record(state, Season.Starts + 100, { runs = 9, extractions = 9, kills = 99, containers = 99, loot = 99999, hotExtracts = 9 })
end
Check.equal(state.points, 3 * Season.DailyPoints + 2 * Season.WeeklyPoints, "every quest pays once")
state.points = 2 * Season.PointsPerTier
Check.equal(select(2, SeasonLogic.claim(state, 1, true)), "Locked", "premium needs the pass")
Check.that(SeasonLogic.claim(state, 2, false), "free reward")
Check.equal(select(2, SeasonLogic.claim(state, 2, false)), "NotNeeded", "once")
Check.equal(select(2, SeasonLogic.claim(state, 5, false)), "Locked", "not reached")

-- Where Roblox restricts paid random items ----------------------------------------------------------------
World.policy = { ArePaidRandomItemsRestricted = true }
local other = World.join()
World.enter(other)
World.advance(2)
Check.equal(select(2, World.request(other, "ShopBuy", "CrateSupply")), "Restricted", "no crates there")
Check.that(not other.received.ProfileSync.crates, "and the client is told")
Check.equal(#World.errors, 0, `no script errors: {World.errors[1]}`)
Check.finish("shop")
