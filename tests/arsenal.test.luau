-- The weapon workbench against the real server scripts: packing, fitting, buying, crafting, and taking the gun into a run.
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local Shared = World.game:GetService("ReplicatedStorage").Shared
local DataService = run(server.Services.DataService)
local Runs = run(server.Systems.Runs)
local RunEnd = run(server.Systems.RunEnd)
local LootService = run(server.Systems.LootService)
run(server.Systems.MutantService).step = function() end
local Attachments = run(Shared.Logic.Attachments)
World.advance(1)

local request = World.request
local player = World.join()
World.enter(player)
World.advance(1.5)
request(player, "ClientReady")
local data = DataService.get(player)
data.progression.level = 6
data.currencies.rubles = 1000
DataService.store(data, {
	{ uid = 0, id = "AssaultRifle", n = 1, dur = 90 },
	{ uid = 0, id = "ServicePistol", n = 1, dur = 90 },
	{ uid = 0, id = "Knife", n = 1, dur = 90 },
	{ uid = 0, id = "AmmoAssaultRifle", n = 60 },
	{ uid = 0, id = "ScrapMetal", n = 10 },
	{ uid = 0, id = "Toolset", n = 1 },
})
local function stack(id)
	for _, found in DataService.stash(data) do
		if found.id == id then
			return found
		end
	end
	return nil
end
local function ask(...)
	World.advance(1)
	return request(player, ...)
end
local function refused(code, text, ...)
	local ok, got = ask(...)
	Check.that(not ok and got == code, `{text}: expected {code}, got {ok} {got}`)
end
local rifle = stack("AssaultRifle").uid

-- Packing
refused("NotOwned", "only own things can be packed", "SetLoadout", 9999, true)
Check.that(ask("SetLoadout", rifle, true), "the rifle goes into the backpack")
Check.that(ask("SetLoadout", stack("ServicePistol").uid, true), "the pistol too")
refused("TooMany", "but no third weapon", "SetLoadout", stack("Knife").uid, true)
Check.equal(#player.received.ProfileSync.loadout, 2, "the client hears about it")

-- Buying and fitting
Check.that(ask("BuyItems", { { id = "Suppressor", n = 1 } }), "a suppressor is bought")
Check.equal(data.currencies.rubles, 620, "for 380 rubles")
Check.that(ask("BuyItems", { { id = "OilCan", n = 1 } }), "and an oil can")
Check.that(ask("SetLoadout", rifle, false), "back into the stash")
refused("NotPacked", "the bench only takes packed guns", "FitPart", rifle, stack("OilCan").uid)
ask("SetLoadout", rifle, true)
Check.that(ask("FitPart", rifle, stack("OilCan").uid), "the oil can goes on")
Check.that(not stack("OilCan"), "and is not in the stash any more")
Check.that(ask("FitPart", rifle, stack("Suppressor").uid), "the suppressor takes its place")
Check.that(stack("OilCan") and not stack("Suppressor"), "nothing is lost or doubled")
refused("DoesNotFit", "scrap is no part", "FitPart", rifle, stack("ScrapMetal").uid)
refused("NotNeeded", "nothing to remove from the stock", "RemovePart", rifle, "Stock")

-- Anvil's list: all or nothing
local rubles = data.currencies.rubles
refused("NoMoney", "an order nobody can pay", "BuyItems", { { id = "Bandage", n = 1 }, { id = "DoctorsKit", n = 1 } })
refused("NotAllowed", "nor one with something that is not for sale", "BuyItems", { { id = "Bandage", n = 1 }, { id = "MaskT3", n = 1 } })
Check.that(not stack("Bandage") and data.currencies.rubles == rubles, "leaves everything as it was")
Check.that(ask("BuyItems", { { id = "Bandage", n = 2 }, { id = "Filter", n = 1 } }), "a list is bought at once")
Check.equal(data.currencies.rubles, rubles - 135, "for the whole price")
Check.that(table.find(data.loadout, stack("Bandage").uid) and table.find(data.loadout, stack("Filter").uid), "what Anvil sells goes into the backpack")
Check.that(not table.find(data.loadout, stack("Suppressor") and stack("Suppressor").uid or -1), "a weapon part does not")
ask("SetLoadout", stack("Bandage").uid, false)
ask("SetLoadout", stack("Filter").uid, false)

-- A backpack that cannot take it: the stash does, and nothing is lost or paid twice
local saved, loadoutBefore, money = DataService.stash(data), table.clone(data.loadout), data.currencies.rubles
local function restore()
	DataService.setStash(data, saved)
	data.loadout = table.clone(loadoutBefore)
	data.currencies.rubles = money
end
local function count(id, packedOnly)
	local n = 0
	for _, found in DataService.stash(data) do
		if found.id == id and (not packedOnly or table.find(data.loadout, found.uid)) then
			n += found.n
		end
	end
	return n
end
data.currencies.rubles = 100000
local ok, code = ask("BuyItems", { { id = "MaskT1", n = 2 } })
Check.that(ok and code == "PartStash", `a second mask goes into the stash: {ok} {code}`)
Check.equal(count("MaskT1", true), 1, "one mask is packed")
Check.equal(count("MaskT1"), 2, "both are owned")
ok, code = ask("BuyItems", { { id = "MaskT1", n = 1 } })
Check.that(ok and code == "AllStash", `and a third one wholly: {ok} {code}`)
restore()
data.currencies.rubles = 100000
local ammo = count("AmmoAssaultRifle")
for _ = 1, 40 do
	local bought, where = ask("BuyItems", { { id = "AmmoAssaultRifle", n = 60 } })
	Check.that(bought, `rounds are always delivered: {where}`)
	if where then
		break
	end
end
local Inventory = run(Shared.Logic.Inventory)
local Levels = run(Shared.Logic.Levels)
local bag = {}
for _, found in DataService.stash(data) do
	if table.find(data.loadout, found.uid) then
		table.insert(bag, found)
	end
end
Check.that(Inventory.weight(bag) <= Inventory.capacity(bag, Levels.carryKg(data.progression.level)), "the backpack is never filled past what a run allows")
Check.equal((count("AmmoAssaultRifle") - ammo) % 60, 0, "every round paid for is owned")
Check.equal(data.currencies.rubles, 100000 - (count("AmmoAssaultRifle") - ammo) * run(Shared.Config.Items).AmmoAssaultRifle.price, "and paid once")
restore()
local tabsBefore = data.progression.stashTabs
data.progression.stashTabs = -10
refused("NoRoom", "a part has nowhere to go with a full stash", "BuyItems", { { id = "Suppressor", n = 1 } })
Check.that(data.currencies.rubles == money, "and nothing is paid")
Check.that(ask("BuyItems", { { id = "Bandage", n = 1 } }), "a full stash does not stop what goes into the backpack")
Check.equal(count("Bandage"), 3, "and it arrives")
restore()
data.progression.stashTabs = tabsBefore

-- Magpie's tray: only what is carried, all or nothing
local bandage, scrap = stack("Bandage").uid, stack("ScrapMetal").uid
rubles = data.currencies.rubles
refused("NotPacked", "nothing is sold out of the stash", "SellItems", { { uid = bandage, n = 1 } })
ask("SetLoadout", bandage, true)
refused("NotPacked", "not even next to something that is carried", "SellItems", { { uid = bandage, n = 1 }, { uid = scrap, n = 1 } })
refused("NotOwned", "the same thing is not sold twice", "SellItems", { { uid = bandage, n = 2 }, { uid = bandage, n = 1 } })
refused("NotAllowed", "an empty tray is no deal", "SellItems", {})
Check.that(stack("Bandage").n == 2 and data.currencies.rubles == rubles, "a refused tray changes nothing")
Check.that(ask("SellItems", { { uid = bandage, n = 1 } }) and table.find(data.loadout, bandage), "one of two is sold, the other stays packed")
Check.that(ask("SellItems", { { uid = bandage, n = 1 } }), "and then the last one")
Check.equal(data.currencies.rubles, rubles + 24, "for what they are worth")
Check.that(not stack("Bandage") and not table.find(data.loadout, bandage), "and the backpack is lighter")

-- A full stash never swallows a part
local tabs = data.progression.stashTabs
data.progression.stashTabs = -10
refused("StashFull", "no room for the part", "RemovePart", rifle, "All")
data.progression.stashTabs = tabs
Check.equal(stack("AssaultRifle").mods.Muzzle, "Suppressor", "so it stays on the gun")

-- A repair kit in the depot
do
	local kept, loadout = DataService.stash(data), table.clone(data.loadout)
	DataService.setStash(data, {})
	DataService.store(data, { { uid = 0, id = "RepairKit", n = 2 }, { uid = 0, id = "Shotgun", n = 1, dur = 30 }, { uid = 0, id = "Bandage", n = 1 } })
	local kit, gun = stack("RepairKit"), stack("Shotgun")
	refused("NotOwned", "a bandage repairs nothing", "RepairGun", stack("Bandage").uid, gun.uid)
	Check.that(ask("RepairGun", kit.uid, gun.uid), "a kit repairs a worn gun")
	Check.equal(stack("Shotgun").dur, 80, "by half")
	Check.equal(stack("RepairKit").n, 1, "and one kit is used up")
	Check.that(ask("RepairGun", kit.uid, 0), "or the most worn one, unpicked")
	Check.equal(stack("Shotgun").dur, 100, "never past whole")
	Check.that(not stack("RepairKit"), "the last kit is gone")
	DataService.store(data, { { uid = 0, id = "RepairKit", n = 1 } })
	refused("NotNeeded", "nothing to repair", "RepairGun", stack("RepairKit").uid, 0)
	DataService.setStash(data, kept)
	data.loadout = loadout
end

-- Crafting
refused("NoBlueprint", "a scope needs its blueprint", "CraftPart", "Scope")
Check.that(ask("CraftPart", "OilCan") and ask("CraftPart", "Wrap"), "two parts go into the queue")
Check.equal(stack("ScrapMetal").n, 5, "the scrap is used")
Check.that(stack("Toolset"), "the tools are not")
Check.that(data.crafting[2].doneAt - data.crafting[1].doneAt == 90, "one after the other")
refused("NotReady", "not finished yet", "ClaimParts")
data.crafting[1].doneAt = 0
local cans = stack("OilCan").n
Check.that(ask("ClaimParts"), "the finished one can be taken")
Check.equal(stack("OilCan").n, cans + 1, "and is in the stash")
Check.equal(#data.crafting, 1, "the other one goes on")
ask("CraftPart", "OilCan")
ask("CraftPart", "StockPad")
refused("NoMaterials", "no scrap left", "CraftPart", "OilCan")

-- The gun in a run
Check.that(ask("JoinGate", 1, { rookie = true, items = { { uid = rifle, n = 1 }, { uid = stack("AmmoAssaultRifle").uid, n = 60 } } }), "waiting at the gate")
World.advance(28)
local current = Runs.get(player)
Check.that(current, "the run starts")
Check.equal(#data.loadout, 1, "what was taken along is not packed any more")
local held = Runs.held(current)
Check.that(held and held.id == "AssaultRifle" and held.mods.Muzzle == "Suppressor", "the gun has its suppressor")
Check.equal(Attachments.weapon(held).noise, 16, "and is quiet")
refused("InRun", "no workbench in the block", "FitPart", held.uid, 1)
ask("Attack", current.root.Position + roblox.Vector3.new(0, 0, -50))
World.advance(0.1)
Check.equal(player.received.ShotFx.noise, 16, "everybody hears a quiet shot")
LootService.spawn("Bag", current.root.Position, { held })
RunEnd.finish(current, "Extracted")
World.advance(1)
Check.equal(stack("AssaultRifle").mods.Muzzle, "Suppressor", "it comes home with the gun")
Check.equal(select(2, ask("InviteSquad", 1)) ~= nil, true, "the server still answers")

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("arsenal")
