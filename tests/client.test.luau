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
World.flat = true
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
World.startClient(player)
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
Check.that(inLobby and player:GetAttribute("Place") == "Lobby", "the player walks through the depot")
Check.that(not find("StartRun"), "the menu is closed at first")
preview("0-lobby")
press("OpenDeploy")
preview("1-deploy")
press("Stash")
preview("2-stash")
press("Trader")
preview("3-trader")
press("Buy1")
Check.that(data.currencies.rubles < 1840, "the Buy button buys")
press("Squad")
preview("3-squad")
press("Deploy")
press("StartRun")
Check.that(not find("StartRun") and text("leaves in"), "the menu closes and the countdown shows")
preview("3-waiting")
press("LeaveGate")
Check.that(not text("leaves in"), "Cancel stops the countdown")
press("OpenDeploy")
press("StartRun")
wait(17)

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
World.game:GetService("ReplicatedStorage").Shared.Remotes.StealthSync:FireClient(player, { noise = 40, alert = 0.7, rush = true })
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

-- Model sheet: every kind in a few poses, as plain numbers for tools/models.js
if process.env.PREVIEW_DIR then
	local poses = run(World.game:GetService("StarterPlayer").StarterPlayerScripts.Client.Models.MutantPoses)
	local rigs = run(World.game:GetService("StarterPlayer").StarterPlayerScripts.Client.Models.MutantRigs)
	local sheet = {}
	local shots = {
		{ "BlindOne", "Idle", 1, 0, 0 }, { "BlindOne", "Run", 1, 1, 1.2 }, { "BlindOne", "Attack", 0.38, 0, 0 },
		{ "Burrower", "Emerge", 1.2, 0, 0 }, { "Burrower", "Attack", 0.17, 0, 0 }, { "Burrower", "Idle", 1, 0, 0 },
		{ "PackHunter", "Howl", 1, 0, 0 }, { "PackHunter", "Run", 1, 1, 1 }, { "PackHunter", "Attack", 0.4, 0, 0 },
	}
	for index, shot in shots do
		local rig = rigs[shot[1]]
		local pose, body = poses[shot[1]]({ state = shot[2], time = shot[3], speed = shot[4], phase = shot[5], clock = 1 })
		local bones = {}
		local root = CF.new(0, body.Y, 0) * CF.Angles(math.rad(body.X), 0, math.rad(body.Z))
		for _, entry in rig.bones do
			local turn = pose[entry.name] or V3.zero
			bones[entry.name] = (if entry.bone.parent then bones[entry.bone.parent] else root)
				* CF.new(entry.bone.at)
				* CF.Angles(math.rad(turn.X), math.rad(turn.Y), math.rad(turn.Z))
		end
		local pieces = {}
		for _, piece in rig.pieces do
			local turn = piece.turn or V3.zero
			local frame = bones[piece.bone]
				* CF.new(piece.at)
				* CF.Angles(math.rad(turn.X), math.rad(turn.Y), math.rad(turn.Z))
			local size = if piece.shape == "Spike" then piece.size * V3.new(0.8, 1.25, 0.8) else piece.size
			table.insert(pieces, {
				frame = { frame:GetComponents() },
				size = { size.X, size.Y, size.Z },
				color = { piece.color.R, piece.color.G, piece.color.B },
				glow = piece.glow or false,
			})
		end
		sheet[index] = { title = `{shot[1]}: {shot[2]}`, pieces = pieces }
	end
	fs.writeFile(`{process.env.PREVIEW_DIR}/models.json`, require("@lune/serde").encode("json", sheet))
end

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
Check.that(find("OpenDeploy"), "back in the depot")
Check.that(player:GetAttribute("Place") == "Lobby" and player.Character ~= inLobby, "with a new character")
wait(7)
Check.that(not find("StartRun"), "arriving on a gate does not open the menu")
press("OpenDeploy")
press("StartRun")
wait(17)
Check.that(Runs.get(player), "the next run starts from the same button")

-- Noise meter --------------------------------------------------------------------------------------------
Check.equal(text("QUIET"), "QUIET", "a new run starts quiet")
World.game:GetService("ReplicatedStorage").Shared.Remotes.StealthSync:FireClient(player, { noise = 40, alert = 0.7, rush = true })
Check.that(text("LOUD"), "the meter shows a loud noise")
Check.that(text("They heard you!"), "and warns of the rush")

-- The camera stops at walls -------------------------------------------------------------------------------
local camera = World.workspace.CurrentCamera
local head = Runs.get(player).root.Position + V3.new(0, 1.5, 0)
local wallAt = 6
World.raycast = function(from, reach)
	-- A wall behind the player.
	local t = (head.Z + wallAt - from.Z) / reach.Z
	return if reach.Z > 0 and t >= 0 and t <= 1 then { Position = from + reach * t } else nil
end
local function look()
	camera.Focus = CF.new(head)
	camera.CFrame = CF.new(head + V3.new(0, 0, 12))
	World.frame()
	return camera.CFrame.Position.Z - head.Z
end
Check.near(look(), 5.4, 0.01, "the camera stays on this side of the wall")
Check.equal(player.Character.RightHand.LocalTransparencyModifier, nil, "the character is visible")
wallAt = 1.5
Check.near(look(), 0.9, 0.01, "close to a wall")
Check.equal(player.Character.RightHand.LocalTransparencyModifier, 1, "then the character does not block the view")
World.raycast = nil
Check.near(look(), 12, 0.01, "without a wall it goes back")
Check.equal(player.Character.RightHand.LocalTransparencyModifier, 0, "and the character is back")

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("client")
