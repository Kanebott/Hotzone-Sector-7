--!strict
-- The summary after a run.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Friends = require(ReplicatedStorage.Shared.Logic.Friends)
local Inventory = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Kit = require("./Menu/Kit")
local Tactical = require("./TacticalTheme")
local Theme = require("./Theme")

local DEATH_DELAY = 2.5
local WIDTH, HEIGHT = 520, 334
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
local panel: HudPanel.Panel
local code: TextLabel
local title: TextLabel
local subtitle: TextLabel
local summary: TextLabel
local notes: TextLabel
local stats: { [string]: { value: TextLabel, caption: TextLabel } } = {}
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

-- One item as a small cut-corner panel in the colour of its rarity, with the picture the menus use.
local function card(stack: Types.Stack, order: number)
	local item = Items[stack.id]
	local rarity = Theme.Rarity[item.rarity]
	local root = Components.frame(grid, UDim2.new())
	root.Name = `Item{stack.uid}`
	root.LayoutOrder = order
	HudPanel.new(root, 6, rarity)

	local art = Icons.get(stack.id)
	if art then
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Image = art.image
		image.ImageRectOffset = art.offset
		image.ImageRectSize = art.size
		-- Sized to the picture's own shape, inside 79 x 40.
		local scale = math.min(79 / art.size.X, 40 / art.size.Y)
		image.Size = UDim2.fromOffset(art.size.X * scale, art.size.Y * scale)
		image.AnchorPoint = Vector2.new(0.5, 0.5)
		image.Position = UDim2.new(0.5, 0, 0, 36)
		image.ZIndex = 4
		image.Parent = root
	else
		HudPanel.text(root, Theme.icon(stack.id, item.category), UDim2.new(1, 0, 0, 40), UDim2.fromOffset(0, 16), 26)
	end

	local worth = HudPanel.text(root, `{Kit.money(Inventory.value({ stack }))} ₽`, UDim2.new(1, -16, 0, 12), UDim2.fromOffset(8, 4), 11)
	worth.TextXAlignment = Enum.TextXAlignment.Right
	worth.TextColor3 = rarity:Lerp(Color3.new(1, 1, 1), 0.35)
	local name = HudPanel.text(root, item.name, UDim2.new(1, -8, 0, 13), UDim2.new(0, 4, 1, -29), 12)
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local amount = if stack.n > 1 then `x{stack.n}` else Components.condition(stack) or ""
	local detail = HudPanel.text(root, amount, UDim2.new(1, -8, 0, 12), UDim2.new(0, 4, 1, -16), 11)
	detail.TextColor3 = Theme.Muted
end

local function fill(result: Types.Debrief)
	local died = result.outcome == "Died"
	local accent = if died then Tactical.Red else Tactical.Green
	panel.paint(accent, 0.14)
	code.TextColor3 = accent
	title.Text = if died then "YOU DIED" else "EXTRACTED"
	title.TextColor3 = accent
	local cause = result.cause and (CAUSES[result.cause] or result.cause)
	subtitle.Text = cause or ""

	stats.time.value.Text = Components.clock(result.seconds)
	stats.rad.value.Text = `{math.floor(result.rad)}%`
	stats.worth.value.Text = `{Kit.money(result.lootValue)} ₽`
	stats.worth.caption.Text = if died then "SAVED VALUE" else "LOOT VALUE"
	stats.items.value.Text = tostring(#result.items)

	local count = result.friends or 0
	local bonus = if count > 0
		then ` ({count} {if count == 1 then "friend" else "friends"}: {Friends.text(Friends.multiplier(count))})`
		else ""
	summary.Text = `+{result.xp} XP{bonus}{if result.levelUps > 0 then ` · LEVEL UP x{result.levelUps}!` else ""}{if result.kills > 0
		then ` · Mutants killed: {result.kills}`
		else ""}`

	local bad = {}
	if result.lostValue > 0 then
		table.insert(bad, `Lost: {Kit.money(result.lostValue)} ₽`)
	end
	if result.insured then
		table.insert(bad, `Insurance returned your {Items[result.insured].name}`)
	end
	if result.sickness then
		table.insert(bad, "☣ You have radiation sickness")
	end
	notes.Text = table.concat(bad, " · ")

	Components.rebuild(grid, function()
		for index, stack in result.items do
			card(stack, index)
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
	local body = Components.frame(root, UDim2.fromOffset(WIDTH, HEIGHT), UDim2.fromScale(0.5, 0.5))
	body.AnchorPoint = Vector2.new(0.5, 0.5)
	body.Active = true
	panel = HudPanel.new(body, 11, Tactical.Green)

	code = HudPanel.text(body, "EX-00 // DEBRIEF", UDim2.fromOffset(140, 10), UDim2.fromOffset(14, 7), 9)
	code.TextXAlignment = Enum.TextXAlignment.Left
	title = HudPanel.text(body, "", UDim2.fromOffset(240, 30), UDim2.fromOffset(12, 19), 30)
	title.FontFace = Tactical.Title
	title.TextXAlignment = Enum.TextXAlignment.Left
	subtitle = HudPanel.text(body, "", UDim2.fromOffset(240, 16), UDim2.new(1, -254, 0, 28), 13)
	subtitle.TextXAlignment = Enum.TextXAlignment.Right
	subtitle.TextColor3 = Theme.Muted

	local width = (WIDTH - 16 - 18) / 4
	local tiles = {
		{ "time", "Clock", "TIME IN RUN", Tactical.Bright },
		{ "rad", "Rad", "RADIATION", Tactical.Orange },
		{ "worth", "Money", "LOOT VALUE", Tactical.Hazard },
		{ "items", "Bag", "ITEMS", Tactical.Bright },
	}
	for index, entry in tiles do
		local key, icon, caption = entry[1] :: string, entry[2] :: string, entry[3] :: string
		local tile = Components.frame(body, UDim2.fromOffset(width, 40), UDim2.fromOffset(8 + (index - 1) * (width + 6), 55))
		HudPanel.new(tile, 7, entry[4] :: Color3)
		local indent = if HudPanel.icon(tile, icon, UDim2.fromOffset(28, 28), UDim2.fromOffset(6, 6)) then 38 else 8
		local value = HudPanel.text(tile, "", UDim2.new(1, -indent - 4, 0, 18), UDim2.fromOffset(indent, 5), 17)
		value.TextXAlignment = Enum.TextXAlignment.Left
		local name = HudPanel.text(tile, caption, UDim2.new(1, -indent - 4, 0, 10), UDim2.fromOffset(indent, 24), 9)
		name.TextXAlignment = Enum.TextXAlignment.Left
		name.TextColor3 = Theme.Muted
		stats[key] = { value = value, caption = name }
	end

	summary = HudPanel.text(body, "", UDim2.new(1, -16, 0, 18), UDim2.fromOffset(8, 101), 14)
	notes = HudPanel.text(body, "", UDim2.new(1, -16, 0, 16), UDim2.fromOffset(8, 119), 12)
	notes.TextColor3 = Tactical.Orange
	notes.TextTruncate = Enum.TextTruncate.AtEnd
	grid = Components.grid(body, UDim2.new(1, -16, 1, -198), UDim2.fromOffset(8, 139), Vector2.new(91, 86))
	grid.BackgroundTransparency = 1
	grid.ZIndex = 4
	proceed = Components.button(body, {
		text = "Continue",
		color = "green",
		size = UDim2.new(1, -16, 0, 48),
		position = UDim2.new(0, 8, 1, -54),
		textSize = 19,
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
