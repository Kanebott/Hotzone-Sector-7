-- The real client scripts at a trading booth: the screen opens, its buttons work and it closes.
-- With PREVIEW_DIR set, it also writes the screen as HTML.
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


local Config = run(World.game:GetService("ReplicatedStorage").Shared.Config.Trade)
local function give(who, list)
	local data = DataService.get(who)
	data.loadout = {}
	DataService.setStash(data, {})
	DataService.store(data, list)
	DataService.sync(who)
end
local other = World.join()
World.enter(other)
World.advance(1.5)
World.request(other, "ClientReady")
give(player, {
	{ uid = 0, id = "AssaultRifle", n = 1, dur = 90 },
	{ uid = 0, id = "Medkit", n = 2 },
	{ uid = 0, id = "SilverWatch", n = 1 },
	{ uid = 0, id = "VestHeavy", n = 1, dur = 100 },
	{ uid = 0, id = "AmmoServicePistol", n = 48 },
})
give(other, { { uid = 0, id = "GoldIcon", n = 1 }, { uid = 0, id = "MaskT2", n = 1, dur = 1200 } })
wait(0.5)
local booth = World.workspace.Lobby.TradeBooth1
local function sit(who, spot)
	who.Character:PivotTo(booth[spot].CFrame)
	booth[spot].OpenTrade.Triggered.fire(who)
	wait(0.5)
end
sit(player, "SpotA")
Check.that(not find("Accept"), "one trader alone sees no screen")
sit(other, "SpotB")
Check.that(find("Accept") and find("Cancel"), "both sides taken: the screen opens")
local function uid(who, id)
	for _, stack in DataService.stash(DataService.get(who)) do
		if stack.id == id then
			return stack.uid
		end
	end
	return nil
end
for _, id in { "AssaultRifle", "Medkit", "SilverWatch" } do
	press(`Item{uid(player, id)}`)
end
World.request(other, "TradeOffer", uid(other, "GoldIcon"), true)
World.request(other, "TradeOffer", uid(other, "MaskT2"), true)
wait(Config.Settle + 0.5)
World.request(other, "TradeAccept", true, other.received.TradeSync.version)
wait(0.5)
Check.that(text("✔ ACCEPTED"), "the other one's acceptance shows")
Check.that(text("^YOU GAIN$"), "and what the trade is worth")
preview("trade")
press("Accept")
Check.that(text("TRADING IN"), "both accepted: the countdown shows")
preview("trade-countdown")
press("Cancel")
Check.that(not find("Accept"), "cancel closes the screen")
sit(player, "SpotA")
sit(other, "SpotB")
press("CloseTrade")
Check.that(not find("Accept"), "so does the X")
Check.finish("tradescreen")
