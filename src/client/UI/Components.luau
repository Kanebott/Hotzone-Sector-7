--!strict
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local HudPanel = require("./HudPanel")
local Tactical = require("./TacticalTheme")
local Theme = require("./Theme")

local PRESS = TweenInfo.new(0.06)

-- The colour names of the buttons, as accents of the cut-corner panels.
local ACCENTS: { [string]: Color3 } = {
	green = Tactical.Green,
	yellow = Tactical.Orange,
	red = Tactical.Red,
	olive = Tactical.Bright,
	grey = Tactical.Line,
}

local ERRORS: { [string]: string } = {
	NotOwned = "You don't have that item",
	TooMany = "Too many of that kind in your backpack",
	TooHeavy = "Too heavy to carry",
	NoMoney = "Not enough rubles",
	QuestGone = "That daily quest is over",
	QuestClaimed = "Already claimed",
	QuestOpen = "Not finished yet",
	StashFull = "Your stash is full",
	NoRoom = "No room in your backpack or your stash",
	NotTrading = "Nobody is trading with you",
	TradeLimit = "That is as much as one trade takes",
	TradeChanged = "The offer changed, check it again",
	TradeLocked = "The offer just changed, wait a moment",
	TradeFull = "One of you has no room in the stash for this",
	NotReady = "Not ready yet",
	InRun = "Not possible during a run",
	Busy = "You are busy",
	Cooldown = "Wait a moment",
	NotNeeded = "You don't need that now",
	NoMask = "You have no mask",
	NoBolts = "No bolts left",
	Locked = "Still locked",
	TooFar = "Too far away",
	BagFull = "Your bag is full",
	NotAllowed = "Not allowed",
	NoAmmo = "Out of ammo",
	Full = "Magazine is full",
	Stunned = "You are stunned",
	TrainingFirst = "Do the training run with Flare first",
	GateClosed = "This gate is closed right now",
	GateFull = "This run is full",
	LeftGate = "You left the gate",
	DepartureFailed = "The departure failed. Your gear is still in the stash",
	CrateEmpty = "The crate is empty. Come back later",
	EventSoon = "Dead Signal has not started yet",
	EventTaken = "Today's reward is taken. Come back tomorrow",
	EventDone = "You have claimed every reward",
	EventOver = "Dead Signal is over",
	HasSquad = "This player already has a squad",
	SquadFull = "The squad is full",
	DoesNotFit = "That part does not fit this gun",
	NotPacked = "Put it in your backpack first",
	NoBlueprint = "You need the blueprint first",
	QueueFull = "The crafting queue is full",
	NoMaterials = "You are missing materials",
	InviteGone = "This invitation is no longer valid",
	Owned = "You already have it",
	NotForSale = "Not for sale yet",
	Restricted = "Crates are not available in your region",
	DailyLimit = "No more insured runs today",
	TooBig = "Too big for the extra pouch slot",
}

export type Button = {
	root: Frame,
	face: TextButton,
	setText: (text: string) -> (),
	setColor: (color: string) -> (),
	setEnabled: (enabled: boolean) -> (),
}
export type ButtonProps = {
	text: string,
	color: string?,
	size: UDim2,
	position: UDim2?,
	anchorPoint: Vector2?,
	layoutOrder: number?,
	name: string?,
	textSize: number?,
	onClick: (() -> ())?,
}
export type Bar = { root: Frame, track: Frame, set: (alpha: number, text: string, color: Color3?) -> () }

local Components = {}

-- Windows that need the mouse. First person locks it, so it is only free while one of them is open.
local menus: { () -> boolean } = {}

function Components.menu(isOpen: () -> boolean)
	table.insert(menus, isOpen)
end

function Components.menuOpen(): boolean
	for _, isOpen in menus do
		if isOpen() then
			return true
		end
	end
	return false
end

-- Keys are shown on the buttons, because first person locks the mouse. Empty without a keyboard.
function Components.key(name: string): string
	return if UserInputService.KeyboardEnabled then `[{name}]` else ""
end

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui") :: PlayerGui
Components.playerGui = playerGui

-- A ScreenGui with a root frame that is scaled up on large screens. 667x375 is scale 1.
function Components.screen(name: string, order: number, insets: Enum.ScreenInsets?): (Frame, ScreenGui)
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.DisplayOrder = order
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ScreenInsets = insets or Enum.ScreenInsets.CoreUISafeInsets

	local root = Instance.new("Frame")
	root.Name = "Root"
	root.BackgroundTransparency = 1
	root.Size = UDim2.fromScale(1, 1)
	root.Parent = gui
	local scale = Instance.new("UIScale")
	scale.Parent = root

	local function fit()
		local size = gui.AbsoluteSize
		local factor = math.clamp(math.min(size.X / 800, size.Y / 450), 1, 1.5)
		scale.Scale = factor
		root.Size = UDim2.fromScale(1 / factor, 1 / factor)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	gui.Parent = playerGui
	fit()
	return root, gui
end

function Components.corner(object: GuiObject, radius: number?)
	local corner = Instance.new("UICorner")
	-- Flat military look: corners stay nearly square. Big radii are kept for round things.
	local round = radius or 10
	corner.CornerRadius = UDim.new(0, if round > 16 then round else math.min(round, 2))
	corner.Parent = object
end

function Components.stroke(object: GuiObject, thickness: number, color: Color3?)
	local stroke = Instance.new("UIStroke")
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Thickness = thickness
	stroke.Color = color or Theme.Ink
	stroke.Parent = object
end

function Components.frame(parent: Instance, size: UDim2, position: UDim2?): Frame
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.Size = size
	frame.Position = position or UDim2.new()
	frame.Parent = parent
	return frame
end

function Components.box(parent: Instance, size: UDim2, position: UDim2?, color: Color3, radius: number?): Frame
	local frame = Components.frame(parent, size, position)
	frame.BackgroundTransparency = 0
	frame.BackgroundColor3 = color
	Components.corner(frame, radius)
	return frame
end

function Components.label(parent: Instance, text: string, size: UDim2, position: UDim2?, textSize: number?): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = size
	label.Position = position or UDim2.new()
	label.Font = Theme.Body
	label.Text = text
	label.TextColor3 = Theme.Text
	label.TextSize = textSize or 14
	label.TextWrapped = true
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 1.5
	stroke.Color = Theme.Ink
	stroke.Parent = label
	label.Parent = parent
	return label
end

-- A cut-corner panel. The body is where the contents go.
function Components.panel(parent: Instance, size: UDim2, position: UDim2?, anchor: Vector2?): (Frame, Frame)
	local root = Components.frame(parent, size, position)
	root.AnchorPoint = anchor or Vector2.zero
	local body = Components.frame(root, UDim2.fromScale(1, 1))
	body.Active = true
	HudPanel.new(body, 11, Tactical.Hazard)
	return body, root
end

function Components.button(parent: Instance, props: ButtonProps): Button
	local root = Components.frame(parent, props.size, props.position)
	root.Name = props.name or props.text
	root.AnchorPoint = props.anchorPoint or Vector2.zero
	root.LayoutOrder = props.layoutOrder or 0

	local face = Instance.new("TextButton")
	face.Name = "Face"
	face.AutoButtonColor = false
	face.Text = ""
	face.BackgroundTransparency = 1
	face.Size = UDim2.fromScale(1, 1)
	face.Parent = root
	local panel = HudPanel.new(face, 7, Tactical.Bright)

	local label = Components.label(face, props.text, UDim2.new(1, -8, 1, 0), UDim2.fromOffset(4, 0), props.textSize)
	label.FontFace = Tactical.Bold

	local color = props.color or "olive"
	local enabled, held = true, false
	local function paint()
		local accent = ACCENTS[if enabled then color else "grey"]
		local strength = if held then 0.6 elseif color == "yellow" then 0.42 elseif color == "olive" then 0.2 else 0.3
		panel.paint(accent, if enabled then strength else 0.08)
		label.TextColor3 = if enabled then Theme.Text else Theme.Muted
	end
	paint()

	local function press(down: boolean)
		held = down and enabled
		paint()
		TweenService:Create(face, PRESS, { Position = UDim2.fromOffset(0, if held then 2 else 0) }):Play()
	end
	face.MouseButton1Down:Connect(function()
		press(true)
	end)
	face.MouseButton1Up:Connect(function()
		press(false)
	end)
	face.MouseLeave:Connect(function()
		press(false)
	end)
	face.Activated:Connect(function()
		press(false)
		if enabled and props.onClick then
			props.onClick()
		end
	end)

	return {
		root = root,
		face = face,
		setText = function(text)
			label.Text = text
		end,
		setColor = function(value)
			color = value
			paint()
		end,
		setEnabled = function(value)
			enabled = value
			paint()
		end,
	}
end

function Components.bar(parent: Instance, size: UDim2, position: UDim2?, color: Color3): Bar
	local root = Components.frame(parent, size, position)
	HudPanel.new(root, 5, Tactical.Bright)
	local track = Components.box(root, UDim2.new(1, -8, 1, -6), UDim2.fromOffset(4, 3), Tactical.Bg, 0)
	track.BackgroundTransparency = 0.3
	local fill = Components.box(track, UDim2.fromScale(0, 1), nil, color, 0)
	local label = Components.label(root, "", UDim2.fromScale(1, 1), nil, 13)
	label.FontFace = Tactical.Bold
	label.ZIndex = 3
	return {
		root = root,
		track = track,
		set = function(alpha, text, newColor)
			alpha = math.clamp(alpha, 0, 1)
			fill.Size = UDim2.fromScale(alpha, 1)
			fill.Visible = alpha > 0
			fill.BackgroundColor3 = newColor or color
			label.Text = text
		end,
	}
end

-- Item card with rarity colour. Without onClick it is only a picture that other buttons can sit on.
function Components.card(parent: Instance, stack: Types.Stack, detail: string, onClick: (() -> ())?): (TextButton, TextLabel)
	local item = Items[stack.id]
	local rarity = Theme.Rarity[item.rarity]

	local card = Instance.new("TextButton")
	card.Name = `Item{stack.uid}`
	card.Text = ""
	card.AutoButtonColor = onClick ~= nil
	card.Active = onClick ~= nil
	card.Selectable = onClick ~= nil
	card.BackgroundColor3 = rarity:Lerp(Theme.Ink, 0.65)
	Components.corner(card)
	Components.stroke(card, 2.5, rarity)
	card.Parent = parent

	local count = if stack.n > 1 then ` x{stack.n}` else ""
	Components.label(card, Theme.icon(stack.id, item.category), UDim2.new(1, 0, 0, 28), UDim2.fromOffset(0, 3), 24)
	local name = Components.label(card, item.name .. count, UDim2.new(1, -6, 0, 30), UDim2.fromOffset(3, 31), 12)
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local info = Components.label(card, detail, UDim2.new(1, -6, 0, 26), UDim2.fromOffset(3, 61), 12)
	info.TextColor3 = rarity:Lerp(Color3.new(1, 1, 1), 0.4)

	if onClick then
		card.Activated:Connect(onClick)
	end
	return card, info
end

-- Durability, filter time or rookie mark, if the stack has any.
function Components.condition(stack: Types.Stack): string?
	if stack.bound then
		return "Rookie gear"
	end
	local category = Items[stack.id].category
	if not stack.dur then
		return nil
	elseif category == "mask" then
		return `Filter {Components.clock(stack.dur)}`
	end
	return `{math.floor(stack.dur)}%`
end

function Components.grid(parent: Instance, size: UDim2, position: UDim2?, cell: Vector2): ScrollingFrame
	local scroll = Instance.new("ScrollingFrame")
	scroll.Size = size
	scroll.Position = position or UDim2.new()
	scroll.BackgroundColor3 = Theme.Well
	scroll.BorderSizePixel = 0
	scroll.ScrollBarThickness = 6
	scroll.ScrollBarImageColor3 = Theme.Trim
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	scroll.CanvasSize = UDim2.new()
	scroll.Selectable = false
	scroll.Parent = parent

	local layout = Instance.new("UIGridLayout")
	layout.CellSize = UDim2.fromOffset(cell.X, cell.Y)
	layout.CellPadding = UDim2.fromOffset(8, 8)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = scroll

	local padding = Instance.new("UIPadding")
	padding.PaddingTop = UDim.new(0, 6)
	padding.PaddingBottom = UDim.new(0, 6)
	padding.PaddingLeft = UDim.new(0, 6)
	padding.PaddingRight = UDim.new(0, 8)
	padding.Parent = scroll
	return scroll
end

function Components.usingGamepad(): boolean
	return UserInputService:GetLastInputType().Name:match("^Gamepad") ~= nil
end

function Components.focus(object: GuiObject)
	if Components.usingGamepad() then
		GuiService.SelectedObject = object
	end
end

function Components.unfocus(container: Instance)
	local selected = GuiService.SelectedObject
	if selected and selected:IsDescendantOf(container) then
		GuiService.SelectedObject = nil
	end
end

-- Replaces the items of a list, keeping the gamepad selection on the entry with the same name.
function Components.rebuild(container: GuiObject, build: () -> ())
	local path: { string } = {}
	local selected: Instance? = GuiService.SelectedObject
	if selected and selected:IsDescendantOf(container) then
		while selected and selected ~= container do
			table.insert(path, 1, selected.Name)
			selected = selected.Parent
		end
	end
	for _, child in container:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
	build()
	if #path > 0 then
		local found: Instance? = container
		for _, name in path do
			found = found and found:FindFirstChild(name)
		end
		GuiService.SelectedObject = if found and found:IsA("GuiObject")
			then found
			else container:FindFirstChildWhichIsA("GuiButton", true)
	end
end

function Components.clock(seconds: number): string
	local whole = math.max(0, math.ceil(seconds))
	return string.format("%d:%02d", whole // 60, whole % 60)
end

local toasts: Frame?

function Components.toast(text: string, color: Color3?, seconds: number?)
	local holder = toasts
	if not holder then
		local root = Components.screen("HotzoneToasts", 50)
		local created = Components.frame(root, UDim2.fromOffset(300, 120), UDim2.fromScale(0.5, 0.36))
		created.AnchorPoint = Vector2.new(0.5, 0) -- above the crosshair, clear of every button
		local layout = Instance.new("UIListLayout")
		layout.Padding = UDim.new(0, 4)
		layout.SortOrder = Enum.SortOrder.LayoutOrder
		layout.Parent = created
		holder = created
		toasts = created
	end
	local parent = holder :: Frame
	local existing = parent:FindFirstChild(text)
	if existing then
		return
	end
	local toast = Components.frame(parent, UDim2.new(1, 0, 0, 32))
	toast.Name = text
	toast.LayoutOrder = math.floor(os.clock() * 100)
	HudPanel.new(toast, 8, color or Tactical.Bright)
	Components.label(toast, text, UDim2.fromScale(1, 1))
	task.delay(seconds or 2.5, toast.Destroy, toast)
end

function Components.refuse(code: string)
	-- The one notice with a name in it: "Snatched:<item id>".
	local stolen = Items[string.match(code, "^Snatched:(%w+)$") or ""]
	if stolen then
		Components.toast(`A Snatcher took your {stolen.name}! Kill it to get it back.`, Theme.Red, 5)
		return
	end
	Components.toast(ERRORS[code] or "Something went wrong", Theme.Red)
end

-- Sends a request to the server and shows why it was refused.
-- The second value is what the server had to add to a yes, if anything.
function Components.request(name: string, ...: any): (boolean, string?)
	local called, ok, code = pcall(function(...)
		return Net.func(name):InvokeServer(...)
	end, ...)
	if called and ok then
		return true, code
	end
	Components.toast(called and ERRORS[code] or "Something went wrong", Theme.Red)
	return false
end

return Components
