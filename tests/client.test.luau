-- Runs the real client scripts together with the server and plays one run by pressing the real buttons.
-- With PREVIEW_DIR set, it also writes each screen as HTML (see render.luau).
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")
local render = require("./render")

local V3, CF = roblox.Vector3, roblox.CFrame
World.mount(process.args[1])
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local Runs = run(server.Systems.Runs)
local DataService = run(server.Services.DataService)
local Inventory = run(World.game:GetService("ReplicatedStorage").Shared.Logic.Inventory)
World.advance(1)

local player = World.join()
World.startClient(player)
World.enter(player)
World.advance(1)

local gui = player.PlayerGui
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
local function preview(name)
	if process.env.PREVIEW_DIR then
		fs.writeFile(`{process.env.PREVIEW_DIR}/{name}.html`, render(gui, World.viewport))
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
	{ uid = 0, id = "Ammo", n = 48 },
	{ uid = 0, id = "SilverWatch", n = 2 },
	{ uid = 0, id = "ShadowStone", n = 1 },
})
DataService.sync(player)
wait(0.5)
preview("1-deploy")
press("Stash")
preview("2-stash")
press("Trader")
preview("3-trader")
press("Buy1")
Check.that(data.currencies.rubles < 1840, "the Buy button buys")
press("Deploy")
press("StartRun")
wait(1.5)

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
press("📡\nPing")
wait(0.5)
preview("4-hud")
crate.PrimaryPart.ProximityPrompt.Triggered.fire(player)
wait(1)
preview("5-opening")
wait(5)
Check.that(text("Take all"), "the loot window opens")
preview("6-loot")
local before = #current.items
press("Take all")
Check.that(#current.items ~= before or current.viewing, "Take all takes loot")
press("🎒\nBag")
Check.that(text("Drop"), "the bag opens")
preview("7-bag")
press("🎒\nBag")

run(server.Systems.RunEnd).finish(current, "Extracted")
wait(1)
Check.that(text("EXTRACTED"), "the result screen shows")
preview("8-result")
press("Continue")
Check.that(find("StartRun"), "back in the hideout")
wait(7)
press("StartRun")
wait(1.5)
Check.that(Runs.get(player), "the next run starts from the same button")

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("client")
