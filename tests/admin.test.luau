-- Developer tools: only the listed accounts, and a raid with them counts like any other.
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

local V3 = roblox.Vector3
World.mount(process.args[1])
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local DataService = run(server.Services.DataService)
local Runs = run(server.Systems.Runs)
local RunEnd = run(server.Systems.RunEnd)
local MutantService = run(server.Systems.MutantService)
local Inventory = run(World.game:GetService("ReplicatedStorage").Shared.Logic.Inventory)
MutantService.step = function() end
World.advance(1)

local request = World.request
local ROOKIE = { rookie = true, items = {} }
local JOSEPH, KANEBOTT = 1288026033, 12214796014

local function join(id)
	local player = World.join(id)
	World.enter(player)
	World.advance(1)
	return player
end
local function admin(player, action, target, value, count, point)
	World.advance(0.2)
	return request(player, "Admin", action, target or 0, value or "", point or V3.one, count or 0)
end
local function count(stacks, id, bound)
	local n = 0
	for _, stack in stacks do
		if stack.id == id and (stack.bound == true) == bound then
			n += stack.n
		end
	end
	return n
end

local joe, kane, other = join(JOSEPH), join(KANEBOTT), join(777)
Check.equal(joe:GetAttribute("Admin"), true, "Joseph gets the panel")
Check.equal(kane:GetAttribute("Admin"), true, "Kanebott gets the panel")
Check.equal(other:GetAttribute("Admin"), nil, "nobody else does")

Check.that(request(other, "RequestDeploy", ROOKIE), "deploy")
Check.equal(select(2, admin(other, "god")), "NotAllowed", "a stranger is refused")
Check.equal(select(2, admin(other, "give", 0, "ScrapMetal", 5)), "NotAllowed", "and cannot spawn items")

-- A piece of own gear goes in with Joseph.
local data = DataService.get(joe)
data.currencies.rubles = 1000
Check.that(request(joe, "BuyItems", { { id = "MaskT1", n = 1 } }), "buy a mask")
local mask = joe.received.ProfileSync.stash[1]
Check.that(request(joe, "RequestDeploy", { rookie = false, items = { { uid = mask.uid, n = 1 } } }), "deploy with it")
local mine = Runs.get(joe)
Inventory.add(mine.items, mine.nextUid, "ScrapMetal", 3) -- found before any tool was used
mine.found.ScrapMetal = 3
local xp = data.progression.xp

Check.that(admin(joe, "give", 0, "ScrapMetal", 5), "spawn items")
Check.equal(count(mine.items, "ScrapMetal", false), 8, "spawned and found are both real")
Check.equal(count(mine.items, "MaskT1", false), 1, "own gear stays real")

Check.that(admin(joe, "god"), "god mode")
Runs.damage(mine, 500, "Fall")
Check.equal(mine.humanoid.Health, mine.humanoid.MaxHealth, "god takes no damage")
Check.that(admin(joe, "fly"), "fly")
mine.root.CFrame = mine.root.CFrame + V3.new(300, 0, 0)
local at = mine.root.Position
World.advance(0.5)
Check.near((mine.root.Position - at).Magnitude, 0, 0.1, "the movement guard lets a flyer be")

-- Kick and kill never hit a developer.
Check.equal(select(2, admin(joe, "kick", KANEBOTT)), "NotAllowed", "no kicking developers")

RunEnd.finish(mine, "Extracted")
World.advance(1)
local stash = DataService.stash(data)
Check.equal(count(stash, "ScrapMetal", false), 8, "spawned and found items reach the stash")
Check.equal(count(stash, "MaskT1", false), 1, "the mask came home")
local debrief = joe.received.RunEnded
Check.equal(count(debrief.items, "ScrapMetal", false), 8, "the result screen shows them")
Check.equal(debrief.lootValue, Inventory.value(debrief.items), "with their value")
Check.that(debrief.lootValue > 0, "which is not nothing")
Check.that(data.progression.xp ~= xp, "XP counts")
Check.equal(data.stats.extractions, 1, "statistics count")

-- What is given to another player is theirs for real.
Check.that(admin(joe, "fly"), "fly off")
Check.that(admin(joe, "god"), "god off")
Check.that(admin(joe, "give", 777, "ScrapMetal", 2), "give to a player")
Check.equal(count(Runs.get(other).items, "ScrapMetal", false), 2, "and the item is real")

Check.finish("admin")
