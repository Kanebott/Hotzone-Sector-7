-- Runs the real client scripts together with the server and plays one run by pressing the real buttons.
-- With PREVIEW_DIR set, it also writes each screen as HTML (see render.luau); PREVIEW_SIZE=1672x941 changes the screen.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")
local render = require("./render")

local V3, CF = roblox.Vector3, roblox.CFrame
World.mount(process.args[1])
World.flat = true
if process.env.PREVIEW_SIZE then
	local wide, high = process.env.PREVIEW_SIZE:match("(%d+)x(%d+)")
	World.viewport = roblox.Vector2.new(tonumber(wide), tonumber(high))
end
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local Runs = run(server.Systems.Runs)
local DataService = run(server.Services.DataService)
local Inventory = run(World.game:GetService("ReplicatedStorage").Shared.Logic.Inventory)
local MutantService = run(server.Systems.MutantService)
local thinkForReal = MutantService.step
MutantService.step = function() end
World.advance(1)

local player = World.join()
World.localPlayer = player
World.game:GetService("Players").LocalPlayer = player
local client = World.side(false)
local scripts = World.game:GetService("StarterPlayer").StarterPlayerScripts.Client
client(scripts.Main)
local clientState = client(scripts.Controllers.State)
World.enter(player)
World.advance(1)

local gui = player.PlayerGui
local inLobby = player.Character
local function wait(seconds)
	for _ = 1, math.ceil(seconds / 0.1) do
		World.advance(0.1)
		World.frame()
	end
end
local function shown(object)
	while object and object ~= gui do
		if object.Visible == false or object.Enabled == false then
			return false
		end
		object = object.Parent
	end
	return true
end
local function find(name)
	for _, object in gui:GetDescendants() do
		if object.Name == name and shown(object) then
			return object
		end
	end
	return nil
end
local function text(pattern)
	for _, object in gui:GetDescendants() do
		if object.ClassName == "TextLabel" and object.Text:find(pattern) and shown(object) then
			return object.Text
		end
	end
	return nil
end
local function press(name)
	local button = find(name)
	Check.that(button, `button {name} is visible`)
	if button then
		local face = button:FindFirstChild("Face") or button
		face.Activated.fire()
		wait(0.3)
	end
end
local pictures = {}
for number, file in fs.readFile("src/shared/Config/Icons.luau"):gmatch("= (%d+), %-%- (HZ_Menu_%w+%.png)") do
	pictures[`rbxassetid://{number}`] = `file://{process.cwd}/UPLOAD TO ROBLOX/Menu pictures/{file}`
end
local function preview(name)
	if process.env.PREVIEW_DIR then
		fs.writeFile(`{process.env.PREVIEW_DIR}/{name}.html`, render(gui, World.viewport, pictures))
	end
end

-- Hideout
local data = DataService.get(player)
data.currencies.rubles = 1840
data.progression.level = 6
data.radSickness = true
DataService.store(data, {
	{ uid = 0, id = "ServicePistol", n = 1, dur = 74 },
	{ uid = 0, id = "MaskT2", n = 1, dur = 1130 },
	{ uid = 0, id = "BackpackT1", n = 1 },
	{ uid = 0, id = "RadAway", n = 4 },
	{ uid = 0, id = "Medkit", n = 2 },
	{ uid = 0, id = "AmmoLight", n = 48 },
	{ uid = 0, id = "SilverWatch", n = 2 },
	{ uid = 0, id = "ShadowStone", n = 1 },
})
DataService.sync(player)
wait(0.5)
Check.that(inLobby and player:GetAttribute("Place") == "Lobby", "the player walks through the depot")
Check.that(not find("StartRun"), "the menu is closed at first")
preview("0-lobby")
press("OpenDeploy")
preview("1-deploy")
Check.that(text("^DEPLOY$"), "the menu starts on the open gate")
-- The stash is a place: walking there is part of using it.
local function toStash()
	local marker = World.workspace.Lobby.Markers.Lockers:GetChildren()[1]
	player.Character:PivotTo(marker.CFrame + roblox.Vector3.new(-6, 0, 0))
	wait(0.3)
end
Check.that(not find("OpenStash"), "there is no stash button")
-- Somebody else waits at gate 1, so the map is taken.
run(server.Systems.MatchService).want(1)
wait(1)
press("Gate3")
preview("1-closed")
Check.that(text("one map at a time"), "a closed gate says why")
press("StartRun")
Check.that(text("^DEPLOY$") and not text("one map at a time"), "and its button leads to the open one")
run(server.Systems.MatchService).want(nil)
wait(1)
press("PackBackpack")
Check.that(not find("OpenStash"), "the stash cannot be opened from across the hall")
press("CloseMenu")
toStash()
press("OpenDeploy")
press("PackBackpack")
preview("2-backpack")
Check.that(not find("StartRun") and find("TabINVENTORY"), "the backpack opens over the depot menu")
press("OpenStash")
preview("2-stash")
local pistol = data.inventory.weapons[1].uid
press(`Item{pistol}`)
press("Pack")
Check.that(table.find(data.loadout, pistol), "the stash packs into the backpack")
press(`Item{pistol}`)
preview("2-stash-packed")
press("Pack")
Check.that(not table.find(data.loadout, pistol), "and takes it out again")
for _, stack in { data.inventory.weapons[1], data.inventory.armor[1], data.inventory.armor[2] } do
	press(`Item{stack.uid}`)
	press("Pack")
end
press("OpenBackpack")
Check.that(text("^VALUE [%d,]+ ₽$"), "the backpack shows what it is worth")
-- Shift+click moves things across without selecting them.
World.keys.LeftShift = true
press(`Item{pistol}`)
Check.that(not table.find(data.loadout, pistol), "shift+click puts it back into the stash")
press("TabINVENTORY")
press("OpenStash")
press(`Item{pistol}`)
Check.that(table.find(data.loadout, pistol), "and from the stash into the backpack")
press(`Item{pistol}`)
Check.that(not table.find(data.loadout, pistol), "and back again")
press(`Item{pistol}`)
World.keys.LeftShift = nil
press("OpenBackpack")
press(`Item{pistol}`)
preview("2-backpack-packed")
Check.that(find("PutBack"), "what is packed can be put back")
press("TabQUESTS")
Check.that(find("Countdown") and text("^%d%d:%d%d:%d%d$"), "the point quests count down to their reset")
preview("2-quests")
press("TabSETTINGS")
preview("2-settings")
press("autoSort")
press("AUDIO")
press("volumeLess")
preview("2-settings-audio")
press("Reset")
press("CloseMenu")
Check.that(not find("TabSETTINGS"), "the menu closes")
press("OpenDeploy")
preview("1-deploy-packed")
Check.that(not find("Trader") and not find("OpenTrader"), "there is no trader in the menu, only in the depot")
press("Squad")
preview("3-squad")
-- The trading post: Magpie buys only what is carried, Anvil sells equipment
local prompts = World.game:GetService("ProximityPromptService")
local function useMarker(kind)
	local marker = World.workspace.Lobby.Markers[kind]:GetChildren()[1]
	prompts.PromptTriggered.fire(marker:FindFirstChildOfClass("ProximityPrompt"), player)
	wait(0.3)
end
local function holdToSell(seconds)
	find("HoldToSell").MouseButton1Down.fire()
	for _ = 1, seconds * 60 do
		World.frame()
	end
	local button = find("HoldToSell")
	if button then
		button.MouseButton1Up.fire()
	end
	wait(0.3)
end
local function owned(id)
	for _, stack in DataService.stash(data) do
		if stack.id == id then
			return stack
		end
	end
	return nil
end
press("CloseMenu")
local packedForRun = data.loadout
data.loadout = {}
DataService.sync(player)
useMarker("Sell")
Check.that(text("YOUR BACKPACK IS EMPTY"), "with an empty backpack Magpie sends the player to the lockers")
Check.that(not find("HoldToSell") and not find(`Tile{owned("SilverWatch").uid}`), "and nothing from the stash can be sold")
preview("post-0-empty")
press("ClosePost")
data.loadout = { owned("SilverWatch").uid, owned("RadAway").uid, owned("ShadowStone").uid }
DataService.sync(player)
local before, watch, radaway = data.currencies.rubles, owned("SilverWatch").uid, owned("RadAway").uid
useMarker("Sell")
Check.that(not find(`Tile{owned("Medkit").uid}`), "only the backpack shows")
press(`Tile{watch}`)
press(`Tile{radaway}`)
press(`Tile{owned("ShadowStone").uid}`)
press(`Less{radaway}`)
Check.that(text("1 rare item is on the tray"), "rare things get a warning")
Check.equal(text("^%+ "), "+ 1,635 ₽", "the tray adds up")
Check.that(client(scripts.UI.Post.Post).camera(), "the camera looks over the counter")
preview("post-1-sell")
press(`Remove{owned("ShadowStone").uid}`)
holdToSell(0.4)
Check.equal(data.currencies.rubles, before, "a short press sells nothing")
holdToSell(1.2)
Check.equal(data.currencies.rubles, before + 335, "holding the button sells the tray")
Check.that(not owned("SilverWatch") and owned("ShadowStone"), "and only the tray")
Check.equal(owned("RadAway").n, 1, "what was taken back stays")
press("ClosePost")
useMarker("Buy")
Check.that(find("TileBoltRifle") and not find("TileSuppressor"), "Anvil sells equipment, but no weapon parts")
press("TabMEDS")
Check.that(not find("TileBoltRifle") and find("TileMedkit"), "the tabs sort the goods")
press("TabALL")
press("TileAmmoLight")
press("TileAmmoLight")
press("TileBandage")
Check.equal(text("^%- "), "- 210 ₽", "the order adds up")
preview("post-2-buy")
before = data.currencies.rubles
press("BuyOrder")
Check.equal(data.currencies.rubles, before - 210, "the order is paid at once")
Check.that(owned("Bandage") and table.find(data.loadout, owned("Bandage").uid), "and lies in the backpack")
press("TileDoctorsKit")
press("TileDoctorsKit")
press("TileDoctorsKit")
Check.that(text("NOT ENOUGH MONEY"), "too much is refused before it is sent")
press("Clear")
press("ClosePost")
Check.that(find("OpenDeploy") and not find("OpenTrader"), "back in the hub, where no other trader button exists")
data.loadout = packedForRun
DataService.sync(player)
press("OpenDeploy")
-- The weapon workbench: pack a gun, walk up, buy a part, fit it, craft another
DataService.store(data, { { uid = 0, id = "AssaultRifle", n = 1, dur = 90 }, { uid = 0, id = "ScrapMetal", n = 6 }, { uid = 0, id = "Toolset", n = 1 } })
data.currencies.rubles = 2000
local packedBefore = data.loadout
data.loadout = {}
DataService.sync(player)
local function useBench()
	useMarker("Arsenal")
end
press("CloseMenu")
useBench()
Check.that(text("NO GUNS IN YOUR BACKPACK"), "without a gun in the backpack the bench says what to do")
preview("bench-0-empty")
press("CloseWorkbench")
toStash()
local stashPrompt = World.workspace.Lobby.Markers.Lockers:GetChildren()[1]:FindFirstChildOfClass("ProximityPrompt")
World.game:GetService("ProximityPromptService").PromptTriggered.fire(stashPrompt, player)
wait(0.3)
Check.that(find("OpenBackpack") and not text("WEAPON WORKBENCH"), "the lockers open the stash")
local ownRifle
for _, stack in DataService.stash(data) do
	if stack.id == "AssaultRifle" then
		ownRifle = stack.uid
	end
end
press(`Item{ownRifle}`)
press("Pack")
press("CloseMenu")
useBench()
Check.that(text("1 GUN IN YOUR BACKPACK"), "the packed gun shows")
Check.that(World.workspace:FindFirstChild("HotzoneBenchGun"), "and lies in the stand")
preview("bench-1-gun")
press("SlotMUZZLE")
Check.that(text("MUZZLE PARTS THAT FIT"), "a slot lists what fits")
press("TileSuppressor")
Check.that(text("80 M  >  16 M"), "with what it changes")
preview("bench-2-buy")
press("MainAction")
Check.equal(data.currencies.rubles, 1620, "the part is bought")
preview("bench-2-owned")
press("MainAction")
local function mods()
	for _, stack in DataService.stash(data) do
		if stack.uid == ownRifle then
			return stack.mods or {}
		end
	end
	return {}
end
Check.equal(mods().Muzzle, "Suppressor", "and fitted")
preview("bench-3-fitted")
press("MainAction")
Check.equal(mods().Muzzle, nil, "and taken off again")
press("MainAction")
press("SlotOPTIC")
press("RemoveAll")
Check.equal(mods().Muzzle, nil, "or everything at once")
press("TabCraft")
Check.that(text("NEEDS BLUEPRINT"), "locked parts say why")
press("TileOilCan")
press("MainAction")
Check.equal(#data.crafting, 1, "crafting starts")
preview("bench-4-craft")
data.crafting[1].doneAt = 0
DataService.sync(player)
wait(1)
press("ClaimAll")
Check.equal(#data.crafting, 0, "and the finished part is claimed")
press("CloseWorkbench")
Check.that(not World.workspace:FindFirstChild("HotzoneBenchGun") and find("OpenDeploy"), "back in the hub")
data.loadout = packedBefore
DataService.sync(player)
press("OpenDeploy")

press("Deploy")
press("StartRun")
Check.that(not find("StartRun") and text("leaves in"), "the menu closes and the countdown shows")
preview("3-waiting")
press("LeaveGate")
Check.that(not text("leaves in"), "Cancel stops the countdown")

-- Walking up to the gate a squad mate waits at joins them, with no DEPLOY to press
local mate = World.join()
World.enter(mate)
wait(1.5)
World.request(mate, "ClientReady")
World.request(player, "InviteSquad", mate.UserId)
World.request(mate, "AnswerSquad", true)
local markers = World.workspace.Lobby.Markers
local pad = markers.Gates["1"]
local function walk(to)
	player.Character:PivotTo(CF.new(to))
	wait(2)
end
walk(markers.Spawns.Spawn.Position + V3.new(0, 3, 0))
Check.that(World.request(mate, "JoinGate", 1, { rookie = true, items = {} }), "the mate waits at gate 1")
walk(pad.Position + V3.new(0, 3, 0))
Check.that(text("leaves in") and not find("StartRun"), "walking up is enough")
press("LeaveGate")
wait(1)
Check.that(not text("leaves in"), "Cancel is not overruled while standing there")
World.request(mate, "LeaveGate")
World.request(mate, "LeaveSquad")
World.leave(mate)
if mate.Character then
	mate.Character:Destroy() -- the engine does this by itself
end
walk(markers.Spawns.Spawn.Position + V3.new(0, 3, 0))
press("OpenDeploy")
press("StartRun")
wait(27)

-- In the run
local current = Runs.get(player)
Check.that(current ~= nil, "the Deploy button starts a run")
Check.that(not text("DEPLOY"), "the hideout is hidden during a run")
Check.that(text("GREEN ZONE") or text("YELLOW ZONE") or text("RED ZONE"), "the HUD shows the zone")
current.rad = 57
local items = current.items
Inventory.add(items, current.nextUid, "MaskT2", 1, 1130)
Inventory.add(items, current.nextUid, "Medkit", 1)
Inventory.add(items, current.nextUid, "GoldIcon", 1)
Inventory.add(items, current.nextUid, "SealedDossier", 1)
Runs.sync(current)
local crate = World.workspace.Placeholder.Markers.Containers:GetChildren()[17]
local steps = 0
local goal = crate.PrimaryPart.Position + V3.new(0, 1, 5)
while (current.root.Position - goal).Magnitude > 0.1 and steps < 400 do
	steps += 1
	local offset = goal - current.root.Position
	current.root.CFrame = CF.new(current.root.Position + offset.Unit * math.min(offset.Magnitude, 5))
	World.advance(0.25)
	World.frame()
	current.rad = 57
	current.humanoid.Health = 82
end
press("Ping")
wait(0.5)
preview("4-hud")
-- The minimap and the full map
Check.that(find("Minimap"), "the minimap is on the HUD")
press(if find("OpenMapButton") then "OpenMapButton" else "OpenMap") -- on a phone the map itself is the button
Check.that(find("MapView") and text("LOOT AREA") and text("EXTRACT"), "the button opens the full map")
preview("4-map")
local intel = clientState.match.intel
Check.that(intel and #intel.loot > 0, "the server says where the loot is")
local first = intel.loot[1]
Check.near(first.odds[1] + first.odds[2] + first.odds[3] + first.odds[4], 100, 0.01, "with the chances of each rarity")
Check.that(find("LootArea") and find("Odds"), "highlighted on the maps")
-- A loot point can be the very crate the player stands at, and a marker that is reached goes away at once.
-- So walk off first, in steps the server accepts, and back again afterwards.
local stood = current.root.CFrame
local function walk(offset)
	for _ = 1, 8 do
		current.root.CFrame = CF.new(current.root.Position + offset)
		World.advance(0.25)
		World.frame()
		current.rad = 57
		current.humanoid.Health = 82
	end
end
walk(V3.new(4, 0, 0))
press("Pickloot")
Check.that(text("Containers") and text("SET MARKER"), "a loot point shows what is there")
press("SetMarker")
Check.that(text("REMOVE MARKER") and find("Waypoint"), "a marker can be set")
press("Showloot")
Check.that(not find("Pickloot"), "the legend hides loot points")
press("Showloot")
-- Under the menu's tab bar, the bar's X closes the map.
press(if find("CloseMap") then "CloseMap" else "CloseMenu")
Check.that(not find("MapView"), "Close shuts the map")
wait(0.3)
Check.that(not World.workspace.Terrain:FindFirstChild("WaypointBeam"), "no line in the world leads to the marker")
Check.that(find("MarkerLine"), "the minimap draws the line to the marker")
walk(V3.new(-4, 0, 0))

-- Right click on an item: use or drop.
local function rightClick(stack)
	press("TabINVENTORY")
	local button = find(`Item{stack.uid}`)
	Check.that(button, `item {stack.id} is in the menu`)
	button.MouseButton2Click.fire()
	wait(0.3)
end
local function first(id)
	for _, stack in current.items do
		if stack.id == id then
			return stack
		end
	end
	return nil
end
local Menu = client(scripts.UI.Menu.Menu)
Menu.open("inventory")
wait(0.3)
Check.that(not find("Clock"), "no clock in the menu")
local gold = first("GoldIcon")
rightClick(gold)
Check.that(find("ContextDrop") and not find("ContextUse"), "something unusable can only be dropped")
press("ContextDrop")
Check.that(not first("GoldIcon"), "and dropping takes it out of the bag")
local medkit = first("Medkit")
current.humanoid.Health = 40
rightClick(medkit)
Check.that(find("ContextDrop") and find("ContextUse"), "a medkit can be used or dropped")
press("ContextUse")
Check.that(not Menu.isOpen(), "using it closes the bag")
wait(8)
Menu.open("inventory")
local gun = Inventory.find(current.items, current.weapon)
local Config = run(World.game:GetService("ReplicatedStorage").Shared.Config.Attachments)
local fitting = Config.Guns[gun.id][1]
Inventory.add(current.items, current.nextUid, fitting, 1)
Runs.sync(current)
wait(0.3)
local part = first(fitting)
rightClick(part)
Check.that(find("ContextUse"), "an attachment for the gun in hand can be used")
press("ContextUse")
Check.that(gun.mods ~= nil and not first(part.id), "and goes onto the gun")
Menu.close()
local lid = crate:FindFirstChild("Lid") or World.new("Model", { Name = "Lid", Parent = crate })
local plate = World.new("Part", { Name = "Plate", CFrame = crate.PrimaryPart.CFrame * CF.new(0, 1.2, 0), Parent = lid })
local shut = plate.CFrame
crate.PrimaryPart.ProximityPrompt.Triggered.fire(player)
wait(1)
Check.that(plate.CFrame == shut, "the crate stays shut while it is searched")
World.game:GetService("ReplicatedStorage").Shared.Remotes.StealthSync:FireClient(player, { noise = 40, alert = 0.7, rush = true })
preview("5-opening")
wait(5)
Check.that(find("TakeAll"), "the loot window opens")
do
	local swung = shut:ToObjectSpace(plate.CFrame)
	Check.that(swung.Position.Y > 0.5 and swung.Position.Z < -0.5, `the lid swings up and back ({swung.Position})`)
end
Check.that(text("^BACKPACK$") and text("^VALUE [%d,]+ ₽$"), "laid out like the inventory, with values")
preview("6-loot")
local LootService = run(server.Systems.LootService)
local UserInput = World.game:GetService("UserInputService")
-- A bag with enough things in it for every way of taking one.
local bagged = {}
for index, id in { "Bandage", "Medkit", "SilverWatch", "OldBanknotes" } do
	table.insert(bagged, { uid = index, id = id, n = 1 })
end
local dropped = LootService.spawn("Bag", current.root.Position, bagged)
dropped.prompt.Triggered.fire(player)
wait(3)
local shownLoot = player.received.ContainerSync
Check.equal(shownLoot.id, dropped.id, "the bag is open")
local first = shownLoot.items[1]
local function inCrate(uid)
	return Inventory.find(player.received.ContainerSync.items, uid) ~= nil
end
press(`Loot{first.uid}`)
Check.that(find("Take") and text("^WORTH "), "a click shows the item")
Check.that(inCrate(first.uid), "without taking it")
preview("6-loot-picked")
World.keys.LeftShift = true
local count = #player.received.ContainerSync.items
press(`Loot{first.uid}`)
World.keys.LeftShift = nil
Check.equal(#player.received.ContainerSync.items, count - 1, "shift+click takes it")
-- Dragging: onto the backpack takes it, anywhere else does not.
local function drag(uid, to)
	local slot = find(`Loot{uid}`)
	local mouse = { UserInputType = roblox.Enum.UserInputType.MouseButton1, Position = V3.new(100, 100, 0) }
	slot.InputBegan.fire(mouse)
	UserInput.InputChanged.fire({ UserInputType = roblox.Enum.UserInputType.MouseMovement, Position = to })
	Check.that(find("Dragged"), "the item follows the mouse")
	UserInput.InputEnded.fire({ UserInputType = roblox.Enum.UserInputType.MouseButton1, Position = to })
	wait(0.3)
	Check.that(not find("Dragged"), "and is let go")
end
local bag = find("BackpackPanel")
bag.AbsolutePosition, bag.AbsoluteSize = roblox.Vector2.new(300, 50), roblox.Vector2.new(200, 300)
find("Canvas").AbsolutePosition = roblox.Vector2.new(0, 0)
local second = player.received.ContainerSync.items[1]
count = #player.received.ContainerSync.items
drag(second.uid, V3.new(120, 340, 0))
Check.equal(#player.received.ContainerSync.items, count, "dropped outside the backpack it stays")
bag = find("BackpackPanel")
bag.AbsolutePosition, bag.AbsoluteSize = roblox.Vector2.new(300, 50), roblox.Vector2.new(200, 300)
drag(second.uid, V3.new(400, 200, 0))
Check.equal(#player.received.ContainerSync.items, count - 1, "dropped on the backpack it is taken")
local before = #current.items
press("TakeAll")
Check.that(#current.items ~= before or current.viewing, "Loot all takes loot")
press("Bag")
Check.that(find("TabINVENTORY"), "the bag opens")
press(`Item{current.items[1].uid}`)
Check.that(find("Drop"), "and an item can be dropped")
preview("7-bag")
press("Bag")

-- A fight, with the real mutants
MutantService.step = function(dt)
	thinkForReal(dt, 0)
end
local here = current.root.Position - V3.new(0, 3, 0)
local camera = World.workspace.CurrentCamera
camera.CFrame = CF.lookAt(here + V3.new(0, 8, 14), here + V3.new(0, 2, -20))
MutantService.spawn("BlindOne", here + V3.new(0, 0, -30), 2)
MutantService.spawn("PackHunter", here + V3.new(12, 0, -34), 3)
wait(1)
local drawn = World.workspace.Mutants:GetChildren()
Check.that(#drawn >= 5, `5 mutants are drawn, got {#drawn}`)
-- Every state of every kind can be drawn, with its effects.
local kinds = run(World.game:GetService("ReplicatedStorage").Shared.Config.Mutants)
local poses = run(World.game:GetService("StarterPlayer").StarterPlayerScripts.Client.Models.MutantPoses)
local solve = run(World.game:GetService("StarterPlayer").StarterPlayerScripts.Client.Models.MutantBody).solve
for _, kind in kinds.Order do
	for _, state in kinds.States do
		for step = 0, 20 do
			local motion = { state = state, time = step * 0.15, speed = 1, phase = step * 0.6, clock = step }
			local turns, body, grounded = poses[kind](motion)
			for name, frame in solve(kind, turns, body, grounded, if state == "Dead" then 1 else 0, {}, {}) do
				local at = frame.Position
				Check.that(at.Magnitude < 14, `{kind} {state}: {name} is at {at}`)
			end
		end
	end
end
-- The imported skin has every bone of the skeleton, and each one goes where the pose wants it.
local models = client(scripts.Models.MutantModels)
local rigs = client(scripts.Models.MutantRigs)
for _, kind in kinds.Order do
	local figure = models.build(kind)
	if #figure.joints == 0 and not World.game:GetService("ReplicatedStorage").Mutants:FindFirstChild(kind) then
		-- Not uploaded yet (assets/source/mutants/ids.py): the game draws the rough body until then.
		print(`  waiting for the import of {kind}`)
		continue
	end
	Check.equal(#figure.joints, #rigs[kind].bones, `{kind}: bones of the import`)
	for _, state in kinds.States do
		local turns, body, grounded = poses[kind]({ state = state, time = 0.4, speed = 1, phase = 1.3, clock = 2 })
		solve(kind, turns, body, grounded, if state == "Dead" then 1 else 0, figure.frames, figure.turns)
		models.bend(figure)
		local worst, where = 0, nil
		local function walk(parent, frame)
			for _, child in parent:GetChildren() do
				if child.ClassName == "Bone" then
					local at = frame * child.CFrame * (child.Transform or CF.new())
					local goal = figure.frames[child.Name]
					local off = if goal then (at.Position - goal.Position).Magnitude else 0
					if off > worst then
						worst, where = off, child.Name
					end
					walk(child, at)
				end
			end
		end
		walk(figure.parts[1], figure.offsets[1])
		Check.that(worst < 0.05, `{kind} {state}: bone {where} is {worst} studs from its place`)
	end
end
-- Here they hold each state instead of thinking, so nobody gets hurt and nothing replaces the state.
local think = MutantService.step
MutantService.clear()
for index, kind in kinds.Order do
	MutantService.spawn(kind, here + V3.new(index * 12 - 30, 0, -30), 1)
end
local codec = run(World.game:GetService("ReplicatedStorage").Shared.Net.MutantCodec)
local net = run(server.Services.NetService)
local holding = ""
MutantService.step = function()
	local views = {}
	for _, mutant in MutantService.all() do
		table.insert(views, { id = mutant.id, type = mutant.type, state = holding, health = 1, position = mutant.position, yaw = 0 })
	end
	net.send(player, "MutantSync", codec.pack(views))
end
local entered = {}
clientState.changed("mutantState", function(change)
	entered[`{change.mutant.type} {change.mutant.state}`] = true
end)
for _, state in kinds.States do
	holding = state
	wait(1.5)
	for _, kind in kinds.Order do
		Check.that(entered[`{kind} {state}`] or false, `the client draws {kind} {state}`)
	end
end
MutantService.clear()
MutantService.step = think
MutantService.spawn("PackHunter", here + V3.new(12, 0, -34), 3)
wait(0.3)
local rounds = player.received.RunSync.magazine
find("Fire").InputBegan.fire({ UserInputType = roblox.Enum.UserInputType.Touch })
wait(0.3)
find("Fire").InputEnded.fire({ UserInputType = roblox.Enum.UserInputType.Touch })
Check.equal(player.received.MagazineSync and player.received.MagazineSync.magazine, rounds - 1, "the Fire button fires once")
current.humanoid.Health = 64
preview("8-fight")
MutantService.clear()
MutantService.step = function() end

run(server.Systems.RunEnd).finish(current, "Extracted")
wait(1)
Check.that(text("EXTRACTED"), "the result screen shows")
preview("9-result")
press("Continue")
wait(1)
Check.that(player:GetAttribute("Cutscene") == true, "the way home is a cutscene")
Check.that(not find("OpenDeploy"), "and the hub buttons wait for it")
wait(6)
Check.that(player:GetAttribute("Cutscene") == nil, "which ends by itself")
Check.that(find("OpenDeploy"), "back in the depot")
Check.that(player:GetAttribute("Place") == "Lobby" and player.Character ~= inLobby, "with a new character")
-- What was brought out slides in, and leaves once nobody has touched it for five seconds.
local function frames(seconds) -- the panel counts frame time
	for _ = 1, math.floor(seconds * 60) do
		World.frame()
	end
end
frames(1.5)
Check.that(find("HaulPanel") and text("^EXTRACTED$") and find("Haul1"), "the haul shows in the depot")
Check.that(data.haul == nil, "and only once")
preview("9-haul")
player:SetAttribute("Cutscene", true)
frames(8)
Check.that(not find("HaulPanel"), "it waits while a cutscene has the camera")
player:SetAttribute("Cutscene", nil)
frames(3)
find("HaulList").CanvasPosition = roblox.Vector2.new(0, 40)
frames(4)
Check.that(find("HaulPanel"), "scrolling keeps it for five more seconds")
frames(2)
Check.that(not find("HaulPanel"), "then it slides away")
World.game:GetService("UserInputService").InputBegan.fire({ KeyCode = roblox.Enum.KeyCode.I, UserInputType = roblox.Enum.UserInputType.Keyboard }, false)
wait(0.5)
preview("10-home-backpack")
Check.that(find("TabINVENTORY"), "the loot can be looked at in the backpack")
press("CloseMenu")
-- O opens the shop in the depot. Roblox's camera takes O to zoom out, so the key arrives as already used.
do
	local o = { KeyCode = roblox.Enum.KeyCode.O, UserInputType = roblox.Enum.UserInputType.Keyboard }
	Check.that(not find("TabSHOP"), "no shop before the key")
	World.game:GetService("UserInputService").InputBegan.fire(o, true)
	wait(0.5)
	Check.that(find("TabSHOP"), "O opens the shop")
	World.game:GetService("UserInputService").InputBegan.fire(o, true)
	wait(0.5)
	Check.that(not find("TabSHOP"), "and O closes it again")
end
-- The quests tab, back in the depot
local Menu = client(scripts.UI.Menu.Menu)
local questsBefore = data.currencies.rubles
Check.that((data.quests.progress.c_search or 0) >= 1, "searching in the run counted")
Check.equal(data.quests.progress.c_haul, nil, "loot out of a dropped bag is not a haul")
data.quests.progress.c_first = 1
data.quests.progress.c_search = 10
data.quests.progress.c_search2 = 41
data.quests.progress.c_kill = 6
data.quests.claimed = {}
DataService.sync(player)
Menu.open("quests")
wait(0.5)
press("ShowContracts")
Check.that(find("Daily3") and find("Contract12"), "the quests tab lists daily quests and contracts")
wait(3)
preview("2-quests")
local walletBefore = questsBefore
press("Claim_c_first")
Check.equal(data.currencies.rubles, walletBefore + 200, "a finished contract is claimed with its button")
Check.equal(find("Claim_c_first").Text, "CLAIMED", "and shows it")
wait(3)
preview("2-quests-claimed")
data.currencies.rubles = questsBefore
DataService.sync(player)
Menu.close()
wait(0.3)
wait(7)
Check.that(not find("StartRun"), "arriving on a gate does not open the menu")

-- Shift runs in the depot too, where no server sets the speed.
do
	local humanoid = player.Character:FindFirstChildOfClass("Humanoid")
	local walk = humanoid.WalkSpeed
	local shift = { KeyCode = roblox.Enum.KeyCode.LeftShift, UserInputType = roblox.Enum.UserInputType.Keyboard }
	World.game:GetService("UserInputService").InputBegan.fire(shift, false)
	wait(0.3)
	Check.equal(humanoid.WalkSpeed, 20, "shift runs in the depot")
	World.game:GetService("UserInputService").InputEnded.fire(shift, false)
	wait(0.3)
	Check.equal(humanoid.WalkSpeed, walk, "letting go walks again")
end
-- A blow from a mutant knocks the head about, whatever it was.
for _, move in { "BlindOne Attack", "PackHunter Pounce", "Ripper Sprint", "Burrower Wave" } do
	local kind, way = move:match("(%a+) (%a+)")
	World.game:GetService("ReplicatedStorage").Shared.Remotes.Struck:FireClient(player, { id = 1, type = kind, move = way })
	wait(0.3)
end
press("OpenDeploy")
-- The loot is still in the backpack: a second mask has to go into the stash before the next run.
press("StartRun")
wait(2)
Check.that(text("Too many of that kind"), "a spare mask stops the departure")
local worn = {}
for _, stack in DataService.stash(data) do
	local category = stack.id:match("^Mask") or stack.id:match("^Backpack")
	local at = table.find(data.loadout, stack.uid)
	if at and category then
		if worn[category] then
			table.remove(data.loadout, at)
		end
		worn[category] = true
	end
end
DataService.sync(player)
wait(1)
press("StartRun")
wait(27)
Check.that(Runs.get(player), "the next run starts from the same button")

-- Splitting a stack: the bar goes from nothing to the whole stack.
local rounds
for _, stack in Runs.get(player).items do
	if stack.id:match("^Ammo") and stack.n > 1 then
		rounds = stack
	end
end
local had = rounds.n
World.game:GetService("UserInputService").InputBegan.fire({ KeyCode = roblox.Enum.KeyCode.I, UserInputType = roblox.Enum.UserInputType.Keyboard }, false)
wait(0.5)
press(`Item{rounds.uid}`)
press("Split")
preview("4-split-empty")
Check.that(find("SplitBar") and find("SplitKeep").Text == "CHOOSE AN AMOUNT", "split opens at nothing")
press("SplitDrop")
Check.equal(rounds.n, had, "nothing chosen, nothing dropped")
for _ = 1, 3 do
	press("SplitMore")
end
press("SplitLess")
Check.that(find("SplitDrop").Text == "DROP 2", "the buttons step the choice")
local bar = find("SplitBar").Parent
bar.AbsolutePosition = roblox.Vector2.new(100, 100)
bar.AbsoluteSize = roblox.Vector2.new(200, 30)
local touch = { UserInputType = roblox.Enum.UserInputType.Touch, Position = V3.new(900, 110, 0) }
find("SplitBar").InputBegan.fire(touch)
Check.that(find("SplitDrop").Text == `DROP {had}`, "all the way right is the whole stack")
touch.Position = V3.new(200, 110, 0)
World.game:GetService("UserInputService").InputChanged.fire(touch)
local half = math.floor(had / 2 + 0.5)
Check.that(find("SplitDrop").Text == `DROP {half}`, "the middle is half")
World.game:GetService("UserInputService").InputEnded.fire(touch)
preview("4-split")
Check.that(find("SplitKeep").Text == `SPLIT OFF {half}`, "the same number can be split off")
press("SplitDrop")
Check.equal(rounds.n, had - half, "that many are dropped")
Check.that(not find("SplitBar"), "and the window closes")
-- Right click, and a typed number: two stacks of one.
local whole = rounds.n
rightClick(rounds)
press("ContextSplit")
find("SplitCount").Text = "3"
Check.that(find("SplitKeep").Text == "SPLIT OFF 3", "the number can be typed")
press("SplitKeep")
Check.equal(rounds.n, whole - 3, "the old stack keeps the rest")
local made
for _, stack in Runs.get(player).items do
	if stack.id == rounds.id and stack.uid ~= rounds.uid and stack.n == 3 then
		made = stack
	end
end
Check.that(made and not find("SplitBar"), "and the three are a stack of their own")
press("CloseMenu")

-- Loot behind a wall ------------------------------------------------------------------------------------
do
	local crate = World.workspace.Placeholder.Markers.Containers:GetChildren()[1].PrimaryPart
	local prompt = crate:FindFirstChildOfClass("ProximityPrompt")
	-- The crate comes to the player: the movement guard would not let the player jump to it.
	local was = crate.CFrame
	crate.CFrame = CF.new(Runs.get(player).root.Position + V3.new(0, -1, -5))
	wait(1)
	Check.that(prompt.Enabled, "a container in plain view has its prompt")
	World.raycast = function(from, reach)
		local at = from + reach * 0.5
		return { Position = at, Instance = { Position = at, Size = V3.new(20, 10, 1), CFrame = CF.new(at) } }
	end
	wait(1)
	Check.equal(prompt.Enabled, false, "behind a wall there is none")
	World.raycast = nil
	wait(1)
	Check.that(prompt.Enabled, "and it comes back")
	crate.CFrame = was
end

-- Noise meter --------------------------------------------------------------------------------------------
Check.equal(text("QUIET"), "QUIET", "a new run starts quiet")
World.game:GetService("ReplicatedStorage").Shared.Remotes.StealthSync:FireClient(player, { noise = 40, alert = 0.7, rush = true })
Check.that(text("LOUD"), "the meter shows a loud noise")
Check.that(text("They heard you!"), "and warns of the rush")

-- First person: sprinting, ducking, aiming ------------------------------------------------------------------
local State = clientState
camera = World.workspace.CurrentCamera
local ours = Runs.get(player)
local body, legs = ours.root, ours.humanoid
local head = body.Position + V3.new(0, 1.5, 0)
local function live(seconds)
	for _ = 1, math.ceil(seconds / 0.05) do
		camera.CFrame = camera.CFrame.Rotation + head -- the engine's camera script: keeps the look, resets the place
		World.advance(0.05)
		World.frame(0.05)
	end
end
camera.CFrame = CF.new(head)
Check.equal(player.CameraMode, roblox.Enum.CameraMode.LockFirstPerson, "the game is first person")
live(0.5)
Check.that(camera:FindFirstChild("HotzoneViewmodel"), "the weapon is in the player's own hands")
local steps, gait = 0, nil
State.changed("step", function(footfall)
	steps += 1
	gait = footfall.gait
end)
live(1)
Check.equal(steps, 0, "standing still makes no steps")
press("Run")
legs.MoveDirection, body.AssemblyLinearVelocity = V3.new(0, 0, -1), V3.new(0, 0, -20)
live(2)
Check.equal(ours.sprint, true, "the server hears about the sprint")
Check.equal(gait, "Sprint", "the steps are running steps")
Check.that(steps >= 4 and steps <= 7, `about 2.7 steps a second, got {steps} in 2 s`)
Check.that(State.stamina < 0.85 and State.stamina > 0.6, `sprinting costs breath, {State.stamina} left`)
Check.near(camera.CFrame.LookVector.Z, -1, 0.01, "head motion does not turn the player")
live(7)
Check.equal(ours.sprint, false, "out of breath: no more sprinting")
Check.that(text("OUT OF BREATH"), "and the bar says so")
press("Run")
legs.MoveDirection, body.AssemblyLinearVelocity = V3.zero, V3.zero
live(14)
Check.near(State.stamina, 1, 0.01, "standing still brings it back")
press("Duck")
live(1)
Check.equal(ours.crouch, true, "the Duck button ducks")
Check.near(legs.HipHeight, 0.8, 0.01, "the eyes are lower")
World.raycast = function(from, reach)
	return if reach.Y > 0 then { Position = from + reach * 0.5 } else nil
end
press("Duck")
live(1)
Check.equal(ours.crouch, true, "no standing up under a low ceiling")
World.raycast = nil
live(1)
Check.equal(ours.crouch, false, "but as soon as there is room")
Check.near(legs.HipHeight, 2, 0.01, "at full height")
press("Aim")
live(1)
Check.equal(ours.aim, true, "the Aim button aims")
Check.that(camera.FieldOfView < 60, "and zooms in")
Check.that(not find("Crosshair"), "the sights replace the crosshair")
press("Aim")
live(1)
Check.equal(ours.aim, false, "and stops")

-- Up to the eye with every gun and every optic it takes
local shared = World.game:GetService("ReplicatedStorage").Shared
local Aim, WeaponParts = client(shared.Logic.Aim), client(shared.Models.WeaponParts)
local GunList, WeaponList = client(shared.Config.Attachments).Guns, client(shared.Config.Weapons)
local input = World.game:GetService("UserInputService")
local before = table.clone(ours.items)
local heldBefore = ours.weapon
for id, weapon in WeaponList.Types do
	if weapon.class == "Melee" then
		continue
	end
	for _, optic in { "None", "RedDot", "Scope" } do
		if optic ~= "None" and not table.find(GunList[id] or {}, optic) then
			continue
		end
		local name = `{id} with {optic}`
		table.clear(ours.items)
		Inventory.add(ours.items, ours.nextUid, id, 1, 90, nil, if optic ~= "None" then { Optic = optic } else nil)
		ours.weapon = ours.items[1].uid
		Runs.sync(ours)
		live(0.8)
		local hip = camera.HotzoneViewmodel:GetChildren()[1]
		local size = hip.Size
		press("Aim")
		live(0.2)
		Check.that(camera.FieldOfView > 45 and not find("ScopeView"), `{name}: still on its way after 0.2 s`)
		live(0.4)
		if optic == "Scope" then
			Check.near(camera.FieldOfView, 18, 0.01, `{name}: four times closer`)
			Check.that(find("ScopeView") and hip.LocalTransparencyModifier == 1, `{name}: only the eyepiece is in view`)
			Check.that(input.MouseDeltaSensitivity < 0.3, `{name}: a calmer hand`)
		else
			Check.that(camera.FieldOfView < 60 and not find("ScopeView"), `{name}: a little closer`)
			Check.equal(find("RedDotView") ~= nil, optic == "RedDot", `{name}: the dot`)
			Check.near(hip.Size.X, size.X * Aim.Bigger, 1e-3, `{name}: clear of the near plane`)
			Check.equal(hip.LocalTransparencyModifier or 0, 0, `{name}: the gun stays in view`)
		end
		if id == "AssaultRifle" then
			preview(`8-aim-{optic}`)
		end
		if optic == "RedDot" then
			-- The open sight stands round the middle of the picture and far enough from the eye.
			local open, glass = camera.HotzoneViewmodel:FindFirstChild("RedDotOpen"), camera.HotzoneViewmodel:FindFirstChild("Glass")
			Check.that(open and glass, `{name}: an open sight with glass in it`)
			local at = camera.CFrame:PointToObjectSpace(glass.CFrame.Position)
			Check.near(at.X, 0, 0.02, `{name}: in the middle`)
			Check.near(at.Y, 0, 0.02, `{name}: at the height of the eye`)
			local near = -camera.CFrame:PointToObjectSpace(open.CFrame.Position).Z - open.Size.Z / 2
			Check.that(near > 0.4, `{name}: {near} studs from the eye`)
		end
		press("Aim")
		live(0.5)
		Check.near(hip.Size.X, size.X, 1e-6, `{name}: down again`)
		Check.that(not find("ScopeView") and not find("RedDotView"), `{name}: nothing is left on the screen`)
		Check.near(input.MouseDeltaSensitivity, 1, 1e-3, `{name}: the mouse is as fast as before`)
	end
end
table.clear(ours.items)
table.move(before, 1, #before, 1, ours.items)
ours.weapon = heldBefore
Runs.sync(ours)
live(0.8)

local keys = World.game:GetService("UserInputService").InputBegan
local function key(name)
	keys.fire({ KeyCode = roblox.Enum.KeyCode[name], UserInputType = roblox.Enum.UserInputType.Keyboard }, false)
	live(0.1)
end
Check.that(not find("FreeMouse"), "first person holds the mouse")
key("V")
Check.that(find("FreeMouse") and not find("Crosshair"), "V frees it for the buttons on the screen")
key("V")
Check.that(not find("FreeMouse") and find("Crosshair"), "and gives the look back")
State.set("rumble", 0.35)
live(0.1)
Check.that(State.shake > 0, "a hit shakes the view")
live(1)
Check.equal(State.shake, 0, "for a moment")

-- F switches the torch on the gun off and on, for this player and for those who see them.
do
	local kept, holding = table.clone(ours.items), ours.weapon
	Inventory.add(ours.items, ours.nextUid, "AssaultRifle", 1, 100, false, { Tactical = "Flashlight" })
	local rifle = ours.items[#ours.items]
	Runs.equip(ours, rifle.uid)
	Runs.sync(ours)
	live(0.8)
	local function torches()
		local lit = {}
		for _, object in { camera:FindFirstChild("HotzoneViewmodel"), ours.root.Parent:FindFirstChild("HeldWeapon") } do
			for _, child in object:GetDescendants() do
				if child.ClassName == "SpotLight" then
					table.insert(lit, child.Enabled ~= false)
				end
			end
		end
		return lit
	end
	local lit = torches()
	Check.that(#lit == 2 and lit[1] and lit[2], "the torch is on in the hands and on the body")
	key("F")
	lit = torches()
	Check.that(#lit == 2 and not lit[1] and not lit[2], "F switches both off")
	wait(1.2)
	key("F")
	lit = torches()
	Check.that(#lit == 2 and lit[1] and lit[2], "and on again")
	table.clear(ours.items)
	table.move(kept, 1, #kept, 1, ours.items)
	ours.weapon = holding
	Runs.sync(ours)
	live(0.3)
end

-- The ring of noise, on the minimap only.
State.set("stealth", { noise = 20, alert = 0, rush = false })
live(1)
local ring = find("NoiseRing")
Check.that(ring and ring.Size.X.Offset > 60, "a sprint draws a wide ring on the minimap")
preview("5-noise")
State.set("stealth", { noise = 0, alert = 0, rush = false })
live(1)
Check.that(not find("NoiseRing"), "silence takes it away")

-- A click anywhere on the full map sets the marker on that spot; no dashes run to it.
key("M")
local ground = find("MapGround")
Check.that(ground and not find("NoiseRing"), "the full map opens and draws no ring")
local mapView = find("MapView")
mapView.AbsoluteSize = roblox.Vector2.new(1264, 827)
mapView.AbsolutePosition = roblox.Vector2.new(0, 0)
ground.Activated.fire({ Position = V3.new(900, 500, 0) })
wait(0.3)
Check.that(find("Waypoint") and text("MARKER") and text("REMOVE MARKER"), "a free spot can be marked")
local spot = find("Waypoint").Position
Check.near(spot.X.Offset, 900, 1, "the diamond sits where the click was, across")
Check.near(spot.Y.Offset, 500, 1, "and down")
preview("6-map-marker")
press("SetMarker")
Check.that(not find("Waypoint"), "and removed again")
key("M")

-- The panel over things that can be used.
do
	local prompt = roblox.Instance.new("ProximityPrompt")
	local made = World.workspace.Placeholder.Markers.Containers:GetChildren()[1].PrimaryPart.ProximityPrompt
	Check.equal(made.Style, roblox.Enum.ProximityPromptStyle.Custom, "prompts are drawn by the game, not by Roblox")
	prompts.PromptShown.fire(made, roblox.Enum.ProximityPromptInputType.Keyboard)
	wait(0.2)
	Check.that(text("SEARCH") and text("^E$") and text(made.ObjectText:upper()), "the panel names the key, the action and the thing")
	preview("7-prompt")
	prompts.PromptHidden.fire(made)
	Check.that(not find("PromptFace"), "and leaves with the prompt")
end

for _, err in World.errors do
	Check.that(false, err)
end
-- the map: places on the full-map picture as Blender drew them, loot grouped by place, lairs only in radiation
local MapIntel = run(World.game:GetService("ReplicatedStorage").Shared.Logic.MapIntel)
local camera = {
	tilt = 34,
	distance = 2380,
	target = V3.new(0, 0, 60),
	focal = 58 / 36 * 1672,
	width = 1672,
	height = 941,
}
for _, mark in
	{
		{ V3.new(-230, 0, 330), 558, 741 },
		{ V3.new(524, 7, -172), 1399.7, 259.4 },
		{ V3.new(0, 18, -62), 836, 347.4 },
		{ V3.new(-372, 56, -260), 437.2, 152.5 },
		{ V3.new(400, 20, 330), 1323, 729.4 },
	}
do
	local u, v = MapIntel.project(camera, mark[1])
	Check.near(u, mark[2], 1, "map picture, across")
	Check.near(v, mark[3], 1, "map picture, down")
end
for _, height in { 3, 0 } do
	local u, v = MapIntel.project(camera, V3.new(212, height, -340))
	local back = MapIntel.unproject(camera, u, v, height)
	Check.near(back.X, 212, 0.01, "a click on the map picture, across")
	Check.near(back.Z, -340, 0.01, "a click on the map picture, down")
end
local ways = { V3.new(100, 0, 0), V3.new(-100, 0, 0) }
local street, tunnel = V3.new(80, 3, 0), V3.new(90, -18, 0)
Check.equal(MapIntel.way(ways, street, V3.new(0, 3, 50)), V3.new(0, 3, 50), "a marker on the own level leads straight there")
Check.equal(MapIntel.way(ways, street, tunnel), ways[1], "a marker in the tunnels leads to the nearest stairs first")
Check.equal(MapIntel.way(ways, V3.new(-90, -18, 0), V3.new(-80, 3, 0)), ways[2], "and out of the tunnels the same way")
Check.equal(MapIntel.title("House3North"), "House 3 North", "place names read well")
Check.equal(MapIntel.title("DepartmentStore"), "Department Store", "place names have spaces")
-- Proximity voice: the tag under the health says whether the others hear, T mutes, Q stays with the weapons.
Check.that(text("NO VOICE CHAT"), "without voice chat the tag says so")
local device = World.new("AudioDeviceInput")
device.Muted = false
device.Parent = player
wait(0.2)
Check.that(text("MIC ON"), "a microphone shows as live")
key("T")
Check.that(device.Muted == true and text("MUTED"), "T mutes")
key("Q")
Check.that(device.Muted == true, "Q does not touch the microphone")
key("T")
Check.that(device.Muted == false and text("MIC ON"), "T unmutes")
device.Muted = true -- the microphone button of Roblox itself
wait(0.2)
Check.that(text("MUTED"), "the tag follows it")
device:Destroy()
wait(0.2)
Check.that(text("NO VOICE CHAT"), "and notices when it is gone")
-- A cutscene on the way in: one key press is a vote, the server's "Skip" ends it.
local order = World.game:GetService("ReplicatedStorage").Shared.Remotes.Cutscene
order:FireClient(player, { kind = "Map", block = "Hospital" })
wait(1)
order:FireClient(player, { kind = "Votes", votes = 1, needed = 3 })
wait(0.2)
Check.that(text("vote to skip") and text("1/3"), "the screen says how many have voted")
World.game:GetService("UserInputService").InputBegan.fire({ KeyCode = roblox.Enum.KeyCode.Space, UserInputType = roblox.Enum.UserInputType.Keyboard }, false)
wait(0.2)
Check.that(player:GetAttribute("Cutscene") == true, "one vote does not end it here")
Check.that(text("Waiting for the others"), "and says what it waits for")
order:FireClient(player, { kind = "Skip" })
wait(0.2)
Check.that(player:GetAttribute("Cutscene") == nil, "the server's word does")
Check.finish("client")
