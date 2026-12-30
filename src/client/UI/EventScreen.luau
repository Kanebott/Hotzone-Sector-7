--!strict
-- The claim screen of the event, in the look of the inventory: the 26 rewards, the chosen one in detail, one button.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Event)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Event = require(ReplicatedStorage.Shared.Logic.Event)
local State = require("../Controllers/State")
local Components = require("./Components")
local Theme = require("./TacticalTheme")
local Kit = require("./Menu/Kit")

local COLUMNS = 5 -- the last reward stands on its own beside the others
local TILE_W, TILE_H, GAP = 150, 146, 8
local BIG_X = 12 + COLUMNS * (TILE_W + GAP) + 6

local EventScreen = {}

local canvas: Frame
local gui: ScreenGui
local changed: () -> ()
local chosen = 1
local claiming = false
local drawn = "" -- the state the screen shows, so a new day redraws it
local ticking: () -> () = function() end

function EventScreen.isOpen(): boolean
	return if gui then gui.Enabled else false
end

function EventScreen.close()
	if gui and gui.Enabled then
		gui.Enabled = false
		Components.unfocus(canvas)
		changed()
	end
end

local function money(amount: number): string
	return `{Kit.money(amount)} ₽`
end

-- "claimed", "ready" or "locked"
local function stateOf(number: number): string
	local progress = (State.profile :: any).event
	if number <= progress.claimed then
		return "claimed"
	end
	local ready = number == progress.claimed + 1 and Event.status(progress.claimed, progress.lastDay, State.time()) == "Ready"
	return if ready then "ready" else "locked"
end

local function key(): string
	local progress = (State.profile :: any).event
	return `{progress.claimed}:{Event.status(progress.claimed, progress.lastDay, State.time())}:{Event.day(State.time())}`
end

local draw: () -> ()

local function claim()
	if claiming then
		return
	end
	claiming = true
	local number = (State.profile :: any).event.claimed + 1
	if Components.request("ClaimEvent") then
		local reward = Config.Rewards[number]
		local where = if reward.items then "is in your stash" else `paid {money(reward.rubles or 0)}`
		Components.toast(`Dead Signal: reward {number} {where}`, Theme.Green)
	end
	claiming = false
	if gui.Enabled then
		draw()
	end
end

-- One line in a box of its own width, so no text box reaches past its tile or panel. `x` is the point `align` names.
local function line(
	parent: Instance,
	x: number,
	y: number,
	w: number,
	text: string,
	size: number,
	color: Color3?,
	align: ("Left" | "Center" | "Right")?
): TextLabel
	local label = Kit.text(parent, x, y, text, size, color, align, w)
	label.Size = UDim2.fromOffset(w, math.ceil(size * 1.3))
	label.TextWrapped = false
	label.TextTruncate = Enum.TextTruncate.AtEnd
	return label
end

-- The pictures of a reward side by side, or its rubles in large figures.
local function contents(parent: Instance, reward: Config.Reward, x: number, y: number, w: number, h: number)
	local list = reward.items
	if not list then
		line(parent, x + w / 2, y + h / 2 - 20, w, money(reward.rubles or 0), 34, Theme.Orange, "Center")
		return
	end
	local each = w // #list
	for index, item in list do
		local left = x + (index - 1) * each
		Kit.picture(parent, left, y, each, h - 24, item.id, Items[item.id].name)
		if item.n > 1 then
			line(parent, left + each / 2, y + h - 26, each, `x{item.n}`, 20, Theme.Text, "Center")
		end
	end
end

local function tile(panel: Instance, number: number, x: number, y: number, w: number, h: number)
	local state = stateOf(number)
	local grand = number == Config.Days
	local face = Kit.button(panel, `Reward{number}`, x, y, w, h, "", "plain", function()
		chosen = number
		draw()
	end).face
	face.BackgroundColor3 = if state == "claimed" then Theme.GreenBg else Theme.Slot
	local edge = face:FindFirstChildOfClass("UIStroke") :: UIStroke
	edge.Color = if state == "claimed" then Theme.Green elseif state == "ready" then Theme.Orange elseif grand then Theme.Hazard else Theme.Line
	edge.Thickness = if state == "ready" or grand then 3 else 1.5
	if number == chosen then
		Kit.rect(face, 4, 4, w - 8, h - 8, nil, Theme.Text)
	end
	line(face, 10, 6, 50, tostring(number), if grand then 40 else 26, if state == "locked" then Theme.Muted else Theme.Text)
	local mark = if state == "claimed" then "✔" elseif state == "ready" then "READY" else "LOCKED"
	local color = if state == "claimed" then Theme.Green elseif state == "ready" then Theme.Orange else Theme.Bright
	line(face, w - 10, 8, 80, mark, if state == "claimed" then 24 else 17, color, "Right")
	if grand then
		line(face, w / 2, 70, w, "GRAND PRIZE", 46, Theme.Hazard, "Center")
		local list = Config.Rewards[number].items or {}
		for index, item in list do
			local top = 140 + (index - 1) * 270
			Kit.picture(face, 20, top, w - 40, 230, item.id, Items[item.id].name)
			local name = `{Items[item.id].name}{if item.n > 1 then ` x{item.n}` else ""}`
			line(face, w / 2, top + 234, w, string.upper(name), 26, Theme.Text, "Center")
		end
	else
		contents(face, Config.Rewards[number], 8, 36, w - 16, h - 42)
	end
end

local function detail(panel: Instance)
	local reward = Config.Rewards[chosen]
	local progress = (State.profile :: any).event
	local state = stateOf(chosen)
	line(panel, 18, 56, 336, `REWARD {chosen} OF {Config.Days}`, 30)
	local reachable = Event.reachable(progress.claimed, progress.lastDay, State.time())
	local said, color = "LOCKED", Theme.Muted
	if state == "claimed" then
		said, color = "CLAIMED", Theme.Green
	elseif state == "ready" then
		said, color = "READY NOW", Theme.Orange
	elseif chosen > reachable then
		said, color = "OUT OF REACH: DAYS WERE MISSED", Theme.Red
	end
	line(panel, 18, 98, 336, said, 21, color)

	local y = 140
	for _, item in reward.items or {} do
		local config = Items[item.id]
		local row = Kit.rect(panel, 18, y, 336, 92, Theme.Slot, Theme.Line)
		Kit.picture(row, 6, 6, 92, 80, item.id, config.name)
		line(row, 108, 12, 220, `{config.name}{if item.n > 1 then ` x{item.n}` else ""}`, 22)
		line(row, 108, 50, 220, money(config.value * item.n), 22, Theme.Orange)
		y += 100
	end
	if reward.rubles then
		local row = Kit.rect(panel, 18, y, 336, 92, Theme.Slot, Theme.Line)
		line(row, 168, 20, 320, money(reward.rubles), 40, Theme.Orange, "Center")
		y += 100
	end
	line(panel, 18, y + 12, 100, "VALUE", 23, Theme.Muted)
	line(panel, 354, y + 6, 220, money(Event.value(reward)), 34, Theme.Orange, "Right").Name = "Value"
end

function draw()
	local profile = State.profile
	ticking = function() end
	if not profile then
		return
	end
	drawn = key()
	local progress = profile.event
	Components.rebuild(canvas, function()
		local bar = Kit.rect(canvas, 38, 14, 1600, 50, Theme.Panel, Theme.Line)
		local tab = Kit.rect(bar, 0, 0, 300, 50, Theme.TabActive, Theme.Bright)
		line(tab, 150, 9, 290, Config.Name, 28, Color3.new(1, 1, 1), "Center")
		local today = Event.day(State.time())
		local where = if today
			then `DAY {today} OF {Config.Days}`
			elseif State.time() < Config.Starts then "NOT STARTED YET"
			else "OVER"
		line(bar, 324, 11, 900, `{where}  ·  ONE REWARD A DAY, IN ORDER`, 24, Theme.Muted)
		line(bar, 1520, 11, 280, `{progress.claimed} / {Config.Days} CLAIMED`, 24, Theme.Text, "Right")
		local close = Kit.button(bar, "CloseEvent", 1544, 4, 50, 42, "X", "red", EventScreen.close)
		close.face.Modal = true -- frees the mouse in first person

		local grid = Kit.panel(canvas, 35, 91, 1219, 824, "REWARDS")
		for number = 1, Config.Days - 1 do
			local column, row = (number - 1) % COLUMNS, (number - 1) // COLUMNS
			tile(grid, number, 12 + column * (TILE_W + GAP), 52 + row * (TILE_H + GAP), TILE_W, TILE_H)
		end
		tile(grid, Config.Days, BIG_X, 52, 1219 - BIG_X - 12, 5 * (TILE_H + GAP) - GAP)

		local side = Kit.panel(canvas, 1266, 91, 372, 824)
		Kit.rect(side, 0, 0, 372, 42, Theme.Head, Theme.Line)
		line(side, 18, 4, 336, "DETAILS", 27)
		detail(side)
		local countdown = line(side, 186, 668, 340, "", 23, Theme.Muted, "Center")
		countdown.Name = "Countdown"
		local button = Kit.button(side, "Claim", 18, 714, 336, 92, "", "green", claim)
		button.face.TextSize = 34

		ticking = function()
			local now = State.time()
			local status = Event.status(progress.claimed, progress.lastDay, now)
			local at = Event.nextAt(progress.claimed, progress.lastDay, now)
			if status == "Ready" then
				countdown.Text = `Ends in {Event.duration(Event.ends() - now)}`
			elseif status == "Soon" then
				countdown.Text = `Starts in {Event.duration(Config.Starts - now)}`
			elseif status == "Waiting" and at then
				countdown.Text = `Next claim in {Event.duration(at - now)}`
			else
				countdown.Text = ""
			end
			button.setText(
				if status == "Ready"
					then `CLAIM REWARD {progress.claimed + 1}`
					elseif status == "Soon" then "STARTS SOON"
					elseif status == "Done" then "ALL CLAIMED"
					elseif status == "Over" or not at then "EVENT OVER"
					else "COME BACK TOMORROW"
			)
			button.setEnabled(status == "Ready" and not claiming)
		end
		ticking()
	end)
end

-- The next reward to claim is the one shown first.
function EventScreen.open()
	local profile = State.profile
	if not profile or gui.Enabled then
		return
	end
	chosen = math.min(profile.event.claimed + 1, Config.Days)
	gui.Enabled = true
	draw()
	local first = canvas:FindFirstChild("Claim", true)
	if first then
		Components.focus(first :: GuiObject)
	end
	changed()
end

-- `changedOpen` follows opening and closing.
function EventScreen.start(changedOpen: () -> ())
	changed = changedOpen
	canvas, gui = Kit.screen("HotzoneEvent", 8)
	gui.Enabled = false
	State.changed("profile", function()
		if gui.Enabled then
			draw()
		end
	end)
	State.changed("place", EventScreen.close)
	State.changed("travel", function(travel)
		if travel then
			EventScreen.close()
		end
	end)
end

function EventScreen.update()
	if gui.Enabled then
		if State.profile and key() ~= drawn then
			draw()
		else
			ticking()
		end
	end
end

return EventScreen
