--!strict
-- The summary after a run.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Friends = require(ReplicatedStorage.Shared.Logic.Friends)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Components = require("./Components")
local Theme = require("./Theme")

local DEATH_DELAY = 2.5
local CAUSES: { [string]: string } = {
	Radiation = "Radiation poisoning",
	Anomaly = "Killed by an anomaly",
	Fall = "Fatal fall",
	TimeUp = "Time ran out",
	Left = "You left the sector",
	Stalker = "Killed by another stalker",
	BlindOne = "Mauled by a Blind One",
	Burrower = "Ambushed by a Burrower",
	PackHunter = "Hunted down by a pack",
	StillOne = "You looked away from a Still One",
	Moth = "Swarmed by Moths",
	Snatcher = "Robbed to death by a Snatcher",
	Brute = "Crushed by a Brute",
}

local Debrief = {}

local backdrop: ScreenGui
local dim: Frame
local content: ScreenGui
local title: TextLabel
local subtitle: TextLabel
local summary: TextLabel
local grid: ScrollingFrame
local proceed: Components.Button
local pending: thread?

function Debrief.isOpen(): boolean
	return content.Enabled
end

-- Also true while the screen still fades to black, before there is anything to click.
function Debrief.busy(): boolean
	return content.Enabled or backdrop.Enabled
end

local function hide()
	if pending then
		task.cancel(pending)
		pending = nil
	end
	backdrop.Enabled = false
	content.Enabled = false
	Components.unfocus(content)
end

local function fill(result: Types.Debrief)
	local died = result.outcome == "Died"
	title.Text = if died then "YOU DIED" else "EXTRACTED"
	title.TextColor3 = if died then Theme.Red else Theme.Green
	local cause = result.cause and (CAUSES[result.cause] or result.cause)
	subtitle.Text = `{if cause then `{cause} · ` else ""}{Components.clock(result.seconds)} in the sector · ☢ {math.floor(result.rad)}%`

	local count = result.friends or 0
	local bonus = if count > 0
		then ` ({count} {if count == 1 then "friend" else "friends"}: {Friends.text(Friends.multiplier(count))})`
		else ""
	local lines = {
		`Items saved: {#result.items} · Loot value: {result.lootValue} ₽`,
		`+{result.xp} XP{bonus}{if result.levelUps > 0 then ` · LEVEL UP x{result.levelUps}!` else ""}{if result.kills > 0
			then ` · Mutants killed: {result.kills}`
			else ""}`,
	}
	if result.lostValue > 0 then
		table.insert(lines, `Lost: {result.lostValue} ₽`)
	end
	if result.insured then
		table.insert(lines, `Insurance returned your {Items[result.insured].name}`)
	end
	if result.sickness then
		table.insert(lines, "☣ You have radiation sickness")
	end
	summary.Text = table.concat(lines, "\n")

	Components.rebuild(grid, function()
		for index, stack in result.items do
			local card = Components.card(grid, stack, Components.condition(stack) or "Saved")
			card.LayoutOrder = index
		end
	end)
end

local function show(result: Types.Debrief)
	hide()
	fill(result)
	local died = result.outcome == "Died"
	backdrop.Enabled = true
	dim.BackgroundTransparency = if died then 1 else 0
	local function open()
		pending = nil
		content.Enabled = true
		Components.focus(proceed.face)
	end
	if died then
		-- Fade to black first, so the death is seen and the hideout does not flash in.
		TweenService:Create(dim, TweenInfo.new(DEATH_DELAY), { BackgroundTransparency = 0 }):Play()
		pending = task.delay(DEATH_DELAY, open)
	else
		open()
	end
end

function Debrief.start(closed: () -> ())
	local backRoot, back = Components.screen("HotzoneDebriefBack", 10, Enum.ScreenInsets.None)
	backdrop = back
	dim = Components.frame(backRoot, UDim2.fromScale(1, 1))
	dim.BackgroundColor3 = Theme.Ink
	dim.Active = true

	local root, gui = Components.screen("HotzoneDebrief", 11)
	content = gui
	local body = Components.panel(root, UDim2.fromOffset(500, 300), UDim2.fromScale(0.5, 0.5), Vector2.new(0.5, 0.5))
	title = Components.label(body, "", UDim2.new(1, 0, 0, 36), UDim2.fromOffset(0, 6), 30)
	title.Font = Theme.Title
	subtitle = Components.label(body, "", UDim2.new(1, -16, 0, 16), UDim2.fromOffset(8, 42), 13)
	subtitle.TextColor3 = Theme.Muted
	summary = Components.label(body, "", UDim2.new(1, -16, 0, 68), UDim2.fromOffset(8, 60), 14)
	grid = Components.grid(body, UDim2.new(1, -16, 1, -188), UDim2.fromOffset(8, 130), Vector2.new(92, 92))
	proceed = Components.button(body, {
		text = "Continue",
		color = "green",
		size = UDim2.new(1, -16, 0, 48),
		position = UDim2.new(0, 8, 1, -54),
		onClick = function()
			hide()
			closed()
		end,
	})
	hide()

	State.changed("debrief", show)
	State.changed("run", function(run)
		if run then
			hide()
		end
	end)
end

return Debrief
