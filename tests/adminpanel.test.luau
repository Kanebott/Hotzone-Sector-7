-- The developer panel on the real client scripts: only a developer gets it, and every page draws. With PREVIEW_DIR
-- set, it also writes the pages as HTML (see render.luau).
local fs = require("@lune/fs")
local process = require("@lune/process")
local Check = require("./check")
local World = require("./world")
local render = require("./render")

World.mount(process.args[1])
World.flat = true
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
run(server.Systems.MutantService).step = function() end
World.advance(1)

local player = World.join(1288026033)
World.localPlayer = player
World.game:GetService("Players").LocalPlayer = player
local client = World.side(false)
local scripts = World.game:GetService("StarterPlayer").StarterPlayerScripts.Client
client(scripts.Main)
World.enter(player)
World.advance(1)
local friend = World.join(12214796014)
World.enter(friend)

local gui = player.PlayerGui
local function wait(seconds)
	for _ = 1, math.ceil(seconds / 0.1) do
		World.advance(0.1)
		World.frame()
	end
end
wait(1)

local screen = gui:FindFirstChild("HotzoneAdmin")
Check.that(screen ~= nil, "the developer has the panel")
local function press(text)
	for _, object in screen:GetDescendants() do
		if object:IsA("TextLabel") and object.Text == text then
			object.Parent.Activated.fire()
			wait(0.3)
			return true
		end
	end
	return false
end
Check.that(press("DEV [F4]"), "it opens")
for _, page in { "Me", "Players", "Teleport", "Items", "Enemies", "World" } do
	Check.that(press(page), `page {page}`)
	if process.env.PREVIEW_DIR then
		fs.writeFile(`{process.env.PREVIEW_DIR}/{page}.html`, render(gui, World.viewport, {}))
	end
end
Check.that(press("Me") and press("God mode: off"), "a switch reaches the server")
Check.equal(player:GetAttribute("AdminGod"), true, "and comes back")
Check.that(press("God mode: ON"), "the button shows it")
Check.finish("adminpanel")
