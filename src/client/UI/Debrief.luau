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
local WIDTH, HEIGHT = 640, 352 -- fits the smallest screen the HUD is made for
local CARD, GAP, COLUMNS = 86, 6, 5
local SLOTS = COLUMNS * 2 -- the rows that show without scrolling
local COUNT_SECONDS = 0.9 -- the loot value runs up to its number
local POP = TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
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
local header: HudPanel.Panel
local title: TextLabel
local subtitle: TextLabel
local worth: TextLabel
local worthCaption: TextLabel
local summary: TextLabel
local level: TextLabel
local notes: TextLabel
local heading: TextLabel
local pop: UIScale
local stats: { [string]: TextLabel } = {}
local total = 0 -- the loot value of the run on screen
local shown = 0 -- counts the screens, so an old animation stops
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
	shown += 1
	if pending then
		task.cancel(pending)
		pending = nil
	end
	backdrop.Enabled = false
	content.Enabled = false
	Components.unfocus(content)
end

local function picture(parent: Instance, stack: Types.Stack)
	local art = Icons.get(stack.id)
	if not art then
		HudPanel.text(parent, Theme.icon(stack.id, Items[stack.id].category), UDim2.new(1, 0, 0, 40), UDim2.fromOffset(0, 14), 28)
		return
	end
	-- Sized to the picture's own shape, inside 72 x 30.
	local scale = math.min(72 / art.size.X, 30 / art.size.Y)
	local image = Instance.new("ImageLabel")
	image.BackgroundTransparency = 1
	image.Image = art.image
	image.ImageRectOffset = art.offset
	image.ImageRectSize = art.size
	image.Size = UDim2.fromOffset(art.size.X * scale, art.size.Y * scale)
	image.AnchorPoint = Vector2.new(0.5, 0.5)
	image.Position = UDim2.new(0.5, 0, 0, 29)
	image.ZIndex = 4
	image.Parent = parent
end

-- One item as a small cut-corner panel in the colour of its rarity. Without a stack it is an empty slot.
local function card(stack: Types.Stack?, order: number): Frame
	local root = Components.frame(grid, UDim2.new())
	root.Name = if stack then `Item{stack.uid}` else "Empty"
	root.LayoutOrder = order
	if not stack then
		HudPanel.new(root, 6, Tactical.Line).paint(Tactical.Line, 0.04)
		return root
	end
	local item = Items[stack.id]
	local rarity = Theme.Rarity[item.rarity]
	HudPanel.new(root, 6, rarity).paint(rarity, 0.3)
	picture(root, stack)

	local amount = if stack.n > 1 then `x{stack.n}` else Components.condition(stack) or ""
	-- A blueprint says so in its corner, which leaves the name room.
	local title, blueprint = item.name:gsub("^Blueprint: ", "")
	if blueprint > 0 then
		local tag = HudPanel.text(root, "PLAN", UDim2.fromOffset(34, 11), UDim2.fromOffset(8, 3), 9)
		tag.TextXAlignment = Enum.TextXAlignment.Left
		tag.TextColor3 = rarity:Lerp(Color3.new(1, 1, 1), 0.35)
	end
	local detail = HudPanel.text(root, (amount:gsub("^Filter ", "")), UDim2.new(1, -14, 0, 11), UDim2.fromOffset(7, 3), 11)
	detail.TextXAlignment = Enum.TextXAlignment.Right
	-- Two lines with room to the frame on both sides, so a long name never runs over it.
	local name = HudPanel.text(root, title, UDim2.new(1, -12, 0, 25), UDim2.fromOffset(6, 45), 11)
	name.TextWrapped = true
	-- The longest names get smaller letters, and shrink further rather than spill over the frame.
	name.TextSize = if #title > 15 then 9 else 11
	name.TextScaled = true
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize, limit.MinTextSize = name.TextSize, 7
	limit.Parent = name
	name.TextTruncate = Enum.TextTruncate.AtEnd
	name.ClipsDescendants = true
	local value = HudPanel.text(root, `{Kit.money(Inventory.value({ stack }))} ₽`, UDim2.new(1, -14, 0, 13), UDim2.new(0, 7, 1, -16), 13)
	value.TextColor3 = rarity:Lerp(Color3.new(1, 1, 1), 0.35)
	return root
end

local function fill(result: Types.Debrief)
	local died = result.outcome == "Died"
	local accent = if died then Tactical.Red else Tactical.Green
	panel.paint(accent, 0.08)
	header.paint(accent, 0.28)
	title.Text = if died then "YOU DIED" else "EXTRACTED"
	title.TextColor3 = accent:Lerp(Color3.new(1, 1, 1), 0.2)
	local cause = result.cause and (CAUSES[result.cause] or result.cause)
	subtitle.Text = cause or if died then "" else "You made it out"

	total = result.lootValue
	worthCaption.Text = if died then "SAVED VALUE" else "LOOT VALUE"
	stats.time.Text = Components.clock(result.seconds)
	stats.rad.Text = `{math.floor(result.rad)}%`
	stats.kills.Text = tostring(result.kills)

	local count = result.friends or 0
	local bonus = if count > 0
		then ` ({count} {if count == 1 then "friend" else "friends"}: {Friends.text(Friends.multiplier(count))})`
		else ""
	summary.Text = `+{result.xp} XP{bonus}`
	level.Text = if result.levelUps > 0 then `LEVEL UP x{result.levelUps}!` else ""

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
	notes.Text = table.concat(bad, "\n")

	-- The best finds first.
	local items = table.clone(result.items)
	table.sort(items, function(a, b)
		return Inventory.value({ a }) > Inventory.value({ b })
	end)
	local number = if #items == 1 then "1 ITEM" else `{#items} ITEMS`
	heading.Text = `{if died then "SAVED" else "BROUGHT OUT"} // {number}{if #items > SLOTS then "  ·  SCROLL FOR MORE" else ""}`
	grid.CanvasPosition = Vector2.zero
	Components.rebuild(grid, function()
		-- Empty slots keep the rows whole.
		for index = 1, math.max(SLOTS, math.ceil(#items / COLUMNS) * COLUMNS) do
			card(items[index], index)
		end
	end)
end

-- The screen pops up, the cards land one after the other and the value runs up.
local function animate()
	local mine = shown
	pop.Scale = 0.86
	TweenService:Create(pop, POP, { Scale = 1 }):Play()
	for _, child in grid:GetChildren() do
		if child:IsA("Frame") and child.Name ~= "Empty" and child.LayoutOrder <= SLOTS then
			child.Visible = false
			task.delay(0.15 + 0.06 * child.LayoutOrder, function()
				child.Visible = true
			end)
		end
	end
	worth.Text = "0 ₽"
	task.spawn(function()
		local passed = 0
		while passed < COUNT_SECONDS and shown == mine do
			passed += task.wait()
			local share = math.min(1, passed / COUNT_SECONDS)
			worth.Text = `{Kit.money(total * (1 - (1 - share) ^ 3))} ₽`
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
		animate()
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
	pop = Instance.new("UIScale")
	pop.Parent = body
	panel = HudPanel.new(body, 12, Tactical.Green)

	local function box(x: number, y: number, w: number, h: number): Frame
		local frame = Components.frame(body, UDim2.fromOffset(w, h), UDim2.fromOffset(x, y))
		return frame
	end
	local function write(parent: Instance, text: string, x: number, y: number, w: number, h: number, size: number, align: Enum.TextXAlignment): TextLabel
		local label = HudPanel.text(parent, text, UDim2.fromOffset(w, h), UDim2.fromOffset(x, y), size)
		label.TextXAlignment = align
		return label
	end
	local left, right = Enum.TextXAlignment.Left, Enum.TextXAlignment.Right

	-- The outcome on the left, what it was worth on the right.
	local top = box(8, 8, WIDTH - 16, 68)
	header = HudPanel.new(top, 10, Tactical.Green)
	write(top, "EX-00 // DEBRIEF", 14, 5, 160, 10, 9, left).TextColor3 = Theme.Muted
	title = write(top, "", 13, 16, 300, 34, 36, left)
	title.FontFace = Tactical.Title
	subtitle = write(top, "", 14, 50, 300, 13, 12, left)
	subtitle.TextColor3 = Theme.Muted
	worthCaption = write(top, "", WIDTH - 276, 8, 244, 11, 10, right)
	worthCaption.TextColor3 = Theme.Muted
	worth = write(top, "", WIDTH - 276, 22, 244, 38, 38, right)
	worth.Name = "Worth"
	worth.FontFace = Tactical.Title
	worth.TextColor3 = Theme.Rarity.Legendary

	-- The run in numbers.
	local rows = {
		{ "time", "Clock", "TIME", Tactical.Bright },
		{ "rad", "Rad", "RADIATION", Tactical.Orange },
		{ "kills", "Warn", "KILLS", Tactical.Red },
	}
	for index, entry in rows do
		local key, icon, caption = entry[1] :: string, entry[2] :: string, entry[3] :: string
		local row = box(8, 82 + (index - 1) * 42, 150, 38)
		HudPanel.new(row, 7, entry[4] :: Color3)
		HudPanel.icon(row, icon, UDim2.fromOffset(28, 28), UDim2.fromOffset(6, 5))
		write(row, caption, 40, 5, 104, 10, 9, left).TextColor3 = Theme.Muted
		stats[key] = write(row, "", 40, 16, 104, 18, 18, left)
	end
	local gained = box(8, 208, 150, 86)
	HudPanel.new(gained, 8, Tactical.Green)
	write(gained, "EXPERIENCE", 10, 7, 130, 10, 9, left).TextColor3 = Theme.Muted
	summary = write(gained, "", 10, 20, 132, 40, 17, left)
	summary.TextWrapped = true
	level = write(gained, "", 10, 63, 132, 14, 13, left)
	level.TextColor3 = Theme.Rarity.Legendary

	local loot = box(164, 82, WIDTH - 172, 212)
	HudPanel.new(loot, 9, Tactical.Bright)
	heading = write(loot, "", 12, 6, WIDTH - 196, 12, 11, left)
	heading.TextColor3 = Theme.Muted
	grid = Components.grid(loot, UDim2.fromOffset(COLUMNS * (CARD + GAP) + 6, 2 * CARD + GAP), UDim2.fromOffset(5, 24), Vector2.new(CARD, CARD))
	grid.BackgroundTransparency = 1
	grid.ScrollBarThickness = 4
	grid.ZIndex = 4
	local layout = grid:FindFirstChildOfClass("UIGridLayout") :: UIGridLayout
	layout.CellPadding = UDim2.fromOffset(GAP, GAP)
	local padding = grid:FindFirstChildOfClass("UIPadding") :: UIPadding
	padding.PaddingTop, padding.PaddingBottom = UDim.new(), UDim.new()
	padding.PaddingRight = UDim.new()

	notes = write(body, "", 12, 301, 370, 44, 13, left)
	notes.TextWrapped = true
	notes.TextColor3 = Tactical.Orange
	proceed = Components.button(body, {
		text = "Continue",
		color = "green",
		size = UDim2.fromOffset(240, 46),
		position = UDim2.fromOffset(WIDTH - 248, 299),
		textSize = 20,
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
