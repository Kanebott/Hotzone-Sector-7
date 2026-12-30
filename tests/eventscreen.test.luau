-- The real client scripts at the event's machine and the invite board: the claim screen, the lamps, the signs, the
-- friends' bonus on screen. With PREVIEW_DIR set, it also writes the screen as HTML.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")
local render = require("./render")

World.mount(process.args[1])
World.flat = true
local doors = {}
for day = 1, 26 do
	doors[day] = tostring(day)
end
World.addLobbyMarkers({
	Invite = { "Invite" },
	InviteSign = { "Board" },
	Event = { "Signal" },
	EventSign = { "Sign" },
	EventDoors = doors,
	EventCore = { "Core" },
})
local run = World.startServer()
local server = World.game:GetService("ServerScriptService").Server
local DataService = run(server.Services.DataService)
local Shared = World.game:GetService("ReplicatedStorage").Shared
local Config = run(Shared.Config.Event)
run(server.Systems.MutantService).step = function() end
World.advance(1)

local DAY, NOON = 86400, 43200
World.setUnix(Config.Starts - 2 * DAY)

local player = World.join()
World.localPlayer = player
World.game:GetService("Players").LocalPlayer = player
local client = World.side(false)
local scripts = World.game:GetService("StarterPlayer").StarterPlayerScripts.Client
client(scripts.Main)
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
		if (object.ClassName == "TextLabel" or object.ClassName == "TextButton") and object.Text:find(pattern) and shown(object) then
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
		wait(0.5)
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
-- Nothing of the screen may reach past its canvas.
local function fits(when)
	local screen = gui:FindFirstChild("HotzoneEvent")
	local outside = {}
	local function walk(object, x, y)
		for _, child in object:GetChildren() do
			if child:IsA("GuiObject") and child.Visible then
				local left, top = x + child.Position.X.Offset, y + child.Position.Y.Offset
				local right, bottom = left + child.Size.X.Offset, top + child.Size.Y.Offset
				if left < 0 or top < 0 or right > 1672 or bottom > 941 then
					table.insert(outside, `{child.Name} "{child.Text}" {left},{top} - {right},{bottom}`)
				end
				walk(child, left, top)
			end
		end
	end
	walk(screen.Canvas, 0, 0)
	Check.equal(table.concat(outside, "; "), "", `{when}: everything is on the canvas`)
end
local lobby = World.workspace.Lobby
local markers = lobby.Markers
local function lamp(day)
	return markers.EventDoors[tostring(day)]
end
local function green(part)
	return part.Color.G > part.Color.R and part.Color.G > 0.5
end
local prompts = World.game:GetService("ProximityPromptService")
local function trigger(part)
	prompts.PromptTriggered.fire(part:FindFirstChildOfClass("ProximityPrompt"), player)
	wait(0.5)
end
wait(3)

-- The depot -----------------------------------------------------------------------------------------------
Check.that(text("PLAY WITH FRIENDS"), "the invite board has its sign")
Check.that(text("^1 friend: XP x1%.25$") and text("^4 or more friends: XP x2$"), "with the multipliers")
Check.that(text("YOUR BONUS NOW: NONE"), "and the player's own bonus")
Check.that(text("^STARTS IN 2d 0h$") or text("^STARTS IN 1d 23h$"), "the event's sign counts down to the start")
Check.equal(lamp(1).Material.Name, "Neon", "the lamps are lit per player")
Check.equal(lamp(1).Transparency, 0, "and visible")
Check.that(not green(lamp(1)), "nothing claimed yet")
Check.that(markers.EventCore.Core:FindFirstChildOfClass("PointLight"), "the tube has a light")

-- A friend comes
World.friends["1:2"] = true
local other = World.join(2)
World.enter(other)
wait(1.5) -- the toast is gone after 2.5 s
Check.that(text("YOUR BONUS NOW: XP x1%.25"), "the board shows the bonus")
Check.that(text("XP x1%.25"), "so does the purse line")
Check.that(text("^Friends here: XP x1%.25$"), "and a toast says so")
wait(3)
Check.that(not text("^Friends here"), "once")

-- Inviting ------------------------------------------------------------------------------------------------
trigger(markers.Invite.Invite)
Check.equal(World.invited, 1, "the board opens the invite window")
World.invitesAllowed = false
trigger(markers.Invite.Invite)
Check.equal(World.invited, 1, "not where Roblox does not allow it")
Check.that(text("Inviting is not possible"), "which is said")
World.invitesAllowed = true
press("OpenSquad")
press("InviteFriends")
Check.equal(World.invited, 2, "the Squad tab has the button too")

-- The claim screen ----------------------------------------------------------------------------------------
World.game:GetService("UserInputService").GetLastInputType = nil
local input = World.game:GetService("UserInputService")
rawset(input, "GetLastInputType", function()
	return roblox.Enum.UserInputType.Gamepad1
end)
trigger(markers.Event.Signal)
Check.that(find("Claim"), "the machine opens the screen")
Check.that(not find("InviteFriends"), "and closes the other window")
Check.equal(World.game:GetService("GuiService").SelectedObject, find("Claim"), "the gamepad starts on the big button")
for day = 1, 26 do
	Check.that(find(`Reward{day}`), `tile {day}`)
end
Check.that(find("Reward26").Size.X.Offset > 2 * find("Reward1").Size.X.Offset, "the grand prize is larger")
Check.that(text("^STARTS SOON$"), "before the start there is nothing to claim")
Check.that(text("^Starts in "), "with a countdown")
press("Claim")
Check.equal(player.received.ProfileSync.event.claimed, 0, "the button does nothing")
fits("before the start")
preview("event-soon")

World.setUnix(Config.Starts + NOON + 30) -- not on the full hour: the countdown stays 11h 59m
wait(0.5)
Check.that(text("^CLAIM REWARD 1$"), "the screen follows the day by itself")
Check.that(text("DAY 1 OF 26"), "and says which day it is")
Check.that(text("^READY NOW$"), "the first reward is ready")
fits("ready")
preview("event-ready")
press("Claim")
wait(1)
Check.equal(player.received.ProfileSync.event.claimed, 1, "claimed")
Check.that(text("^COME BACK TOMORROW$"), "until tomorrow")
Check.that(text("^Next claim in 11h 5%dm$"), "with a countdown")
Check.that(text("reward 1 is in your stash"), "a toast says where it is")
press("Reward1")
Check.that(text("^CLAIMED$"), "the tile is claimed")
press("Reward26")
Check.that(text("Light Machine Gun") and find("Value"), "the grand prize in detail")
Check.equal(find("Value").Text, "1,420 ₽", "with its value")
fits("claimed, looking at the grand prize")
preview("event-claimed")
for day = 1, 26 do
	press(`Reward{day}`)
	fits(`reward {day} chosen`)
end
press("CloseEvent")
Check.that(not find("Claim"), "the X closes it")
Check.that(find("OpenSquad"), "and the depot's buttons are back")
Check.that(green(lamp(1)) and not green(lamp(2)), "the first lamp is green")
Check.that(text("^DAY 1 OF 26$") and text("^NEXT CLAIM IN "), "the sign tells when to come back")

-- The next day
World.setUnix(Config.Starts + DAY + NOON)
wait(1)
local seen = {}
for _ = 1, 10 do
	wait(0.1)
	seen[lamp(2).Color.R] = true
end
local shades = 0
for _ in seen do
	shades += 1
end
Check.that(shades > 3 and not green(lamp(2)), "the next lamp pulses amber")
Check.that(text("^YOUR REWARD IS READY$"), "the sign says so")

-- One window at a time
trigger(markers.Event.Signal)
Check.that(find("Claim"), "open again")
press("CloseEvent")
trigger(markers.Event.Signal)
World.request(player, "JoinGate", 1, { rookie = true, items = {} })
wait(20)
Check.that(not find("Claim"), "leaving the depot closes it")

-- The result screen ---------------------------------------------------------------------------------------
local Net = World.game:GetService("ReplicatedStorage").Shared.Remotes
Net.RunEnded:FireClient(player, {
	outcome = "Extracted", items = {}, lostValue = 0, lootValue = 0, xp = 250, friends = 2, levelUps = 0, rad = 0, kills = 0,
	seconds = 60, sickness = false,
})
wait(0.5)
Check.that(text("%+250 XP %(2 friends: x1%.5%)"), "the result screen shows the friends' bonus")

for _, err in World.errors do
	Check.that(false, err)
end
Check.finish("eventscreen")
