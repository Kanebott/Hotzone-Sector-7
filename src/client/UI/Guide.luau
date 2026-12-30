--!strict
-- The guide of the tutorial: Flare's portrait with a speech bubble, the task of the moment, and a marker in the world.
-- What he says comes from Config/Tutorial; the server decides which step it is.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local GuideArt = require(ReplicatedStorage.Shared.Config.GuideArt)
local Tutorial = require(ReplicatedStorage.Shared.Config.Tutorial)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Theme = require("./TacticalTheme")

local WIDE = { portrait = 156, width = 286, height = 142 }
local SMALL = { portrait = 92, width = 262, height = 108 } -- touch: at the top, away from the thumbs
local TYPING = 70 -- characters per second
local SLIDE = TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local ARROWS = { "↑", "↗", "→", "↘", "↓", "↙", "←", "↖" }
local STUDS_PER_METER = 3.57
local BEAM = 60
local DEPOT_BAR = 86 -- the buttons at the bottom of the depot stay free

local Guide = {}

local gui: ScreenGui
local card: Frame
local portrait: Frame
local face: ImageLabel
local plate: Frame
local bubble: Frame
local panel: HudPanel.Panel
local counter: TextLabel
local say: TextLabel
local rule: Frame
local tick: TextLabel
local task_: TextLabel
local way: TextLabel
local bars: { Frame } = {}
local button: Components.Button
local strip: Frame
local stripGui: ScreenGui
local stripText: TextLabel
local marker: Part?
local sign: BillboardGui?
local signText: TextLabel?

local view: Types.GuideView? = nil
local shownStep: (number | string)? = nil
local typed = 0
local length = 0
local startsAt: number? = nil
local reported: number? = nil
local small = false
local isMenuOpen: () -> boolean
local isMapOpen: () -> boolean

local function device(): number
	if Components.usingGamepad() then
		return 2
	end
	local touch = UserInputService:GetLastInputType() == Enum.UserInputType.Touch
		or UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	return if touch then 3 else 1
end

local function keys(text: string): string
	local kind = device()
	return (text:gsub("{(%w+)}", function(name)
		local names = Tutorial.Keys[name]
		return if names then names[kind] else name
	end))
end

local function layout()
	small = device() == 3
	local size = if small then SMALL else WIDE
	card.Size = UDim2.fromOffset(size.portrait + size.width - 14, math.max(size.portrait, size.height))
	card.AnchorPoint = if small then Vector2.new(0.5, 0) else Vector2.new(0, 1)
	card.Position = if small then UDim2.new(0.5, 0, 0, 62) else UDim2.new(0, 6, 1, if view and view.lobby then -DEPOT_BAR else -6)
	portrait.Size = UDim2.fromOffset(size.portrait, size.portrait)
	portrait.Position = UDim2.new(0, 0, 1, -size.portrait)
	bubble.Size = UDim2.fromOffset(size.width, size.height)
	bubble.Position = UDim2.new(0, size.portrait - 14, if small then 0 else 1, if small then 0 else -size.height - 6)
	say.TextSize = if small then 12 else 14
	task_.TextSize = if small then 12 else 14
	local foot = if small then 38 else 42
	say.Size = UDim2.new(1, -28, 1, -foot - 28)
	rule.Position = UDim2.new(0, 14, 1, -foot)
	tick.Position = UDim2.new(0, 14, 1, -foot + 5)
	task_.Position = UDim2.new(0, 34, 1, -foot + 3)
	task_.Size = UDim2.new(1, -92, 0, foot - 14)
	way.Position = UDim2.new(1, -62, 1, -foot + 5)
	button.root.Position = UDim2.new(0, 14, 1, -foot + 4)
end

local function hideMarker()
	if marker then
		marker:Destroy()
		marker, sign, signText = nil, nil, nil
	end
end

local function showMarker(target: Types.GuideTarget?)
	if not target then
		hideMarker()
		return
	end
	local color = if target.enemy then Theme.Red else Theme.Orange
	local part = marker
	if not part then
		local made = Instance.new("Part")
		made.Name = "HotzoneGuideMarker"
		made.Anchored = true
		made.CanCollide = false
		made.CanTouch = false
		made.CanQuery = false
		made.CastShadow = false
		made.Material = Enum.Material.Neon
		made.Parent = workspace

		local board = Instance.new("BillboardGui")
		board.Name = "HotzoneGuideSign"
		board.AlwaysOnTop = true
		board.ResetOnSpawn = false
		board.Size = UDim2.fromOffset(120, 44)
		board.Adornee = made
		signText = HudPanel.text(board, "", UDim2.fromScale(1, 1), UDim2.new(), 17)
		board.Parent = Components.playerGui
		made.Destroying:Connect(function()
			board:Destroy()
		end)
		marker, sign, part = made, board, made
	end
	local column = part :: Part
	-- A thin column of light over a place; only the sign over an enemy.
	column.Size = Vector3.new(0.5, BEAM, 0.5)
	column.Transparency = if target.enemy then 1 else 0.45
	column.Color = color
	column.CFrame = CFrame.new(target.position + Vector3.new(0, BEAM / 2, 0));
	(sign :: BillboardGui).StudsOffsetWorldSpace = Vector3.new(0, (if target.enemy then 1.5 else 5) - BEAM / 2, 0);
	(signText :: TextLabel).TextColor3 = color
end

local function pose(name: string)
	local art = GuideArt.portrait(name)
	face.Visible = art ~= nil
	plate.Visible = art == nil
	if art then
		face.Image = art.image
		face.ImageRectOffset = art.offset
		face.ImageRectSize = art.size
	end
end

local function speak(id: number | string, name: string, text: string)
	if shownStep == id then
		return
	end
	shownStep = id
	pose(name)
	say.Text = text
	typed = 0
	length = utf8.len(text) or #text
	say.MaxVisibleGraphemes = 0
	portrait.Position = UDim2.new(0, -20, 1, -portrait.Size.Y.Offset)
	TweenService:Create(portrait, SLIDE, { Position = UDim2.new(0, 0, 1, -portrait.Size.Y.Offset) }):Play()
end

local function refresh()
	local current = view
	local depot = current and current.lobby
	local fits = if depot then State.place == "Lobby" and State.travel == nil else State.run ~= nil
	if not current or not fits then
		gui.Enabled = false
		stripGui.Enabled = false
		hideMarker()
		return
	end
	gui.Enabled = true
	stripGui.Enabled = true
	layout()
	button.root.Visible = depot ~= nil
	for _, part in { rule, tick, task_, way, counter } :: { GuiObject } do
		part.Visible = depot == nil
	end
	for _, bar in bars do
		bar.Visible = depot == nil
	end
	if depot then
		local talk = Tutorial.Talks[depot]
		speak(depot, talk.pose, talk.say)
		panel.paint(Theme.Orange, 0.1)
		card.Visible = not Components.menuOpen()
		strip.Visible = false
		hideMarker()
		return
	end

	local index = current.step or 1
	local step = Tutorial.Steps[index]
	local done = current.done == true
	speak(index, step.pose, step.say)
	if done then
		pose("Good")
	end
	panel.paint(if done then Theme.Green elseif step.pose == "Warn" then Theme.Red else Theme.Orange, 0.1)
	counter.Text = `{index} / {#Tutorial.Steps}`
	tick.Text = if done then "✓" else "□"
	tick.TextColor3 = if done then Theme.Green else Theme.Orange
	task_.Text = keys(step.task) .. (if step.count then ` ({current.count or 0}/{step.count})` else "")
	task_.TextColor3 = if done then Theme.Green else Theme.Text
	for number, bar in bars do
		bar.BackgroundColor3 = if number < index or number == index and done
			then Theme.Green
			elseif number == index then Theme.Orange
			else Theme.Line
	end

	-- A window covers the bubble, so only the task stays, on a strip under it.
	local window = Components.menuOpen()
	card.Visible = not window
	strip.Visible = window and not small
	stripText.Text = if done or step.window then task_.Text else "Close this window to go on"
	showMarker(if done then nil else current.target)
end

local function point()
	local target = view and view.target
	local root = State.root()
	if not marker or not target or not root then
		way.Text = ""
		return
	end
	local offset = target.position - root.Position
	local metres = `{math.floor(Vector3.new(offset.X, 0, offset.Z).Magnitude / STUDS_PER_METER + 0.5)} m`
	local here = workspace.CurrentCamera.CFrame:VectorToObjectSpace(offset)
	local turn = math.atan2(here.X, -here.Z)
	way.Text = `{ARROWS[math.floor(turn / (math.pi / 4) + 0.5) % 8 + 1]} {metres}`;
	(signText :: TextLabel).Text = `▼\n{metres}`
end

local function build()
	local root, screen = Components.screen("HotzoneGuide", 4)
	gui = screen
	card = Components.frame(root, UDim2.new())
	card.Name = "Guide"

	bubble = Components.frame(card, UDim2.new())
	bubble.Name = "Bubble"
	panel = HudPanel.new(bubble, 12, Theme.Orange)
	local name = HudPanel.text(bubble, "FLARE // GUIDE", UDim2.fromOffset(140, 14), UDim2.fromOffset(16, 9), 11)
	name.TextXAlignment = Enum.TextXAlignment.Left
	name.TextColor3 = Theme.Orange
	counter = HudPanel.text(bubble, "", UDim2.fromOffset(60, 14), UDim2.new(1, -76, 0, 9), 11)
	counter.TextXAlignment = Enum.TextXAlignment.Right
	counter.TextColor3 = Theme.Muted
	say = HudPanel.text(bubble, "", UDim2.new(), UDim2.fromOffset(14, 26), 14)
	say.TextWrapped = true
	say.TextXAlignment = Enum.TextXAlignment.Left
	say.TextYAlignment = Enum.TextYAlignment.Top
	say.FontFace = Theme.Body
	rule = Components.box(bubble, UDim2.new(1, -28, 0, 1), nil, Theme.Bright, 0)
	rule.ZIndex = 5
	tick = HudPanel.text(bubble, "", UDim2.fromOffset(16, 18), UDim2.new(), 16)
	task_ = HudPanel.text(bubble, "", UDim2.new(), UDim2.new(), 14)
	task_.Name = "Task"
	task_.TextWrapped = true
	task_.TextXAlignment = Enum.TextXAlignment.Left
	way = HudPanel.text(bubble, "", UDim2.fromOffset(48, 18), UDim2.new(), 13)
	way.TextXAlignment = Enum.TextXAlignment.Right
	way.TextColor3 = Theme.Orange
	local share = 1 / #Tutorial.Steps
	for number = 1, #Tutorial.Steps do
		local holder = Components.frame(bubble, UDim2.new(1, -28, 0, 3), UDim2.new(0, 14, 1, -8))
		holder.ZIndex = 5
		bars[number] = Components.box(holder, UDim2.new(share, -2, 1, 0), UDim2.fromScale((number - 1) * share, 0), Theme.Line, 0)
	end
	button = Components.button(bubble, {
		name = "GuideButton",
		text = "",
		color = "yellow",
		size = UDim2.new(1, -28, 0, 30),
		textSize = 14,
		onClick = function()
			Guide.press()
		end,
	})
	button.root.ZIndex = 6

	-- In front of the bubble, so that a hand can reach over its edge.
	portrait = Components.frame(card, UDim2.new())
	portrait.Name = "Portrait"
	portrait.ZIndex = 3
	face = Instance.new("ImageLabel")
	face.Name = "Flare"
	face.BackgroundTransparency = 1
	face.Size = UDim2.fromScale(1, 1)
	face.ScaleType = Enum.ScaleType.Fit
	face.Parent = portrait
	plate = Components.frame(portrait, UDim2.fromScale(0.72, 0.72), UDim2.fromScale(0.1, 0.28))
	HudPanel.new(plate, 12, Theme.Orange)
	HudPanel.icon(plate, "Mask", UDim2.fromScale(0.6, 0.6), UDim2.fromScale(0.2, 0.08))
	HudPanel.text(plate, "FLARE", UDim2.new(1, 0, 0, 16), UDim2.new(0, 0, 1, -22), 14).TextColor3 = Theme.Orange

	-- Over every window but the result screen.
	local over, overGui = Components.screen("HotzoneGuideStrip", 9)
	stripGui = overGui
	strip = Components.frame(over, UDim2.fromOffset(372, 34), UDim2.new(0, 22, 1, -30))
	strip.Name = "GuideStrip"
	strip.AnchorPoint = Vector2.new(0, 1)
	HudPanel.new(strip, 7, Theme.Orange)
	stripText = HudPanel.text(strip, "", UDim2.new(1, -24, 1, 0), UDim2.fromOffset(12, 0), 13)
	stripText.TextXAlignment = Enum.TextXAlignment.Left
end

-- The button in the depot, also on a key because the mouse may be locked.
function Guide.press()
	local depot = view and view.lobby
	if not depot or not gui.Enabled or not card.Visible then
		return
	elseif depot == "Home" then
		view = nil
	else
		startsAt = nil
		button.setEnabled(false)
		Net.event("StartTraining"):FireServer()
	end
	refresh()
end

function Guide.start(menuIsOpen: () -> boolean, mapIsOpen: () -> boolean)
	isMenuOpen, isMapOpen = menuIsOpen, mapIsOpen
	build()
	gui.Enabled = false
	stripGui.Enabled = false
	State.changed("guide", function(value: Types.GuideView?)
		view = value
		reported = nil
		if value and value.lobby then
			shownStep = nil
			startsAt = if value.seconds then os.clock() + value.seconds else nil
			button.setEnabled(true)
		end
		refresh()
	end)
	State.changed("run", function(run)
		if not run and view and view.step then
			view = nil
		end
		refresh()
	end)
	State.changed("place", refresh)
	State.changed("travel", refresh)
	UserInputService.LastInputTypeChanged:Connect(refresh)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and (input.KeyCode == Enum.KeyCode.Return or input.KeyCode == Enum.KeyCode.ButtonX) then
			Guide.press()
		end
	end)
end

local wasOpen = false
function Guide.update(dt: number)
	local current = view
	if not current or not gui.Enabled then
		return
	end
	local open = Components.menuOpen()
	if open ~= wasOpen then
		wasOpen = open
		refresh()
	end
	if typed < length then
		typed = math.min(length, typed + dt * TYPING)
		say.MaxVisibleGraphemes = if typed >= length then -1 else math.floor(typed)
	end
	if current.lobby then
		local talk = Tutorial.Talks[current.lobby]
		local left = if startsAt then math.max(0, math.ceil(startsAt - os.clock())) else nil
		button.setText(talk.button .. (if left then ` ({left})` else "") .. (if device() == 1 then "  [ENTER]" else ""))
		return
	end
	local index = current.step or 1
	local step = Tutorial.Steps[index]
	if step.client and not current.done and reported ~= index then
		if step.id == "Bag" and isMenuOpen() or step.id == "Map" and isMapOpen() then
			reported = index
			Net.event("GuideStep"):FireServer(index)
		end
	end
	point()
end

return Guide
