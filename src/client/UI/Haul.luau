--!strict
-- Back in the depot after an extraction: what was brought out, on a panel that slides in from the right and leaves
-- again once nobody has touched it for a while.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Inventory = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Tactical = require("./TacticalTheme")
local Theme = require("./Theme")

local WIDTH = 232
local ROW = 40
local GAP = 4
local HEAD = 48
local FOOT = 34
local FEWEST, MOST = 4, 5 -- rows the panel has room for; more scroll
local IDLE_SECONDS = 5
local LEAVE_SECONDS = 0.45
local SETTLE_SECONDS = 1 -- the curtain of the depot lifts first
local WHEEL = ROW + GAP
local SLIDE_IN = TweenInfo.new(0.5, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
local SLIDE_OUT = TweenInfo.new(LEAVE_SECONDS, Enum.EasingStyle.Quint, Enum.EasingDirection.In)

local Haul = {}

local gui: ScreenGui
local holder: Frame
local list: ScrollingFrame
local count: TextLabel
local total: TextLabel
local phase: "none" | "waiting" | "shown" | "leaving" = "none"
local settle, idle = 0, 0
local finger: InputObject? -- a finger or button that is held on the panel

local function place(out: boolean): UDim2
	return if out then UDim2.new(1, WIDTH + 24, 0.45, 0) else UDim2.new(1, -8, 0.45, 0)
end

-- Anything the player does with the panel starts the wait again.
local function touched()
	idle = 0
	if phase == "leaving" then
		phase = "shown"
		TweenService:Create(holder, SLIDE_IN, { Position = place(false) }):Play()
	end
end

local function close()
	phase = "none"
	finger = nil
	gui.Enabled = false
	State.haul = nil
end

local function money(value: number): string
	local text = tostring(math.floor(value))
	repeat
		local changed
		text, changed = text:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until changed == 0
	return text .. " ₽"
end

local function row(stack: Types.Stack, order: number)
	local item = Items[stack.id]
	local rarity = Theme.Rarity[item.rarity]
	local frame = Components.box(list, UDim2.new(1, -2, 0, ROW), nil, Tactical.Slot, 0)
	frame.Name = `Haul{order}`
	frame.LayoutOrder = order
	frame.BackgroundTransparency = 0.15
	Components.box(frame, UDim2.new(0, 3, 1, 0), nil, rarity, 0)

	local art = Icons.get(stack.id)
	if art then
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Image = art.image
		image.ImageRectOffset = art.offset
		image.ImageRectSize = art.size
		image.ScaleType = Enum.ScaleType.Fit
		image.Size = UDim2.fromOffset(36, 36)
		image.Position = UDim2.fromOffset(7, 2)
		image.Parent = frame
	else
		Components.label(frame, Theme.icon(stack.id, item.category), UDim2.fromOffset(36, 36), UDim2.fromOffset(7, 2), 22)
	end

	local name = Components.label(frame, item.name, UDim2.new(1, -52, 0, 16), UDim2.fromOffset(48, 4), 14)
	name.TextXAlignment = Enum.TextXAlignment.Left
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local amount = if stack.n > 1 then `x{stack.n}` else Components.condition(stack) or ""
	local detail = Components.label(frame, amount, UDim2.fromOffset(80, 14), UDim2.fromOffset(48, 22), 12)
	detail.TextXAlignment = Enum.TextXAlignment.Left
	detail.TextColor3 = Theme.Muted
	local worth = Components.label(frame, money(Inventory.value({ stack })), UDim2.fromOffset(90, 14), UDim2.new(1, -96, 0, 22), 13)
	worth.TextXAlignment = Enum.TextXAlignment.Right
	worth.TextColor3 = rarity:Lerp(Color3.new(1, 1, 1), 0.35)
end

local function fill(items: { Types.Stack })
	-- The most valuable first.
	local sorted = table.clone(items)
	table.sort(sorted, function(a, b)
		return Inventory.value({ a }) > Inventory.value({ b })
	end)
	local rows = math.clamp(#sorted, FEWEST, MOST)
	local height = rows * (ROW + GAP) - GAP
	holder.Size = UDim2.fromOffset(WIDTH, HEAD + height + FOOT)
	list.Size = UDim2.new(1, -16, 0, height)
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
	for order, stack in sorted do
		row(stack, order)
	end
	list.CanvasPosition = Vector2.zero
	count.Text = if #sorted == 1 then "1 item" else `{#sorted} items`
	total.Text = money(Inventory.value(sorted))
end

local function arrive(items: { Types.Stack }?)
	if not items then
		return
	end
	fill(items)
	phase, settle, idle, finger = "waiting", 0, 0, nil
	gui.Enabled = false
end

function Haul.update(dt: number)
	if phase == "none" then
		return
	end
	-- Only in the depot with no window in front; the wait does not run while the panel cannot be seen.
	-- A cutscene of the depot sets the attribute while it has the camera.
	local seen = State.place == "Lobby"
		and State.travel == nil
		and not Components.menuOpen()
		and not State.cutscene
		and not Players.LocalPlayer:GetAttribute("Cutscene")
	if phase == "waiting" then
		settle = if seen then settle + dt else 0
		if settle >= SETTLE_SECONDS then
			phase = "shown"
			holder.Position = place(true)
			gui.Enabled = true
			TweenService:Create(holder, SLIDE_IN, { Position = place(false) }):Play()
		end
		return
	end
	gui.Enabled = seen
	if not seen then
		finger = nil
		return
	end
	if finger then
		idle = 0
		return
	end
	idle += dt
	if phase == "shown" and idle >= IDLE_SECONDS then
		phase = "leaving"
		TweenService:Create(holder, SLIDE_OUT, { Position = place(true) }):Play()
	elseif phase == "leaving" and idle >= IDLE_SECONDS + LEAVE_SECONDS then
		close()
	end
end

function Haul.start()
	local root, screen = Components.screen("HotzoneHaul", 2) -- under the depot's buttons and invites
	gui = screen
	gui.Enabled = false
	holder = Components.frame(root, UDim2.fromOffset(WIDTH, HEAD + FOOT), place(true))
	holder.Name = "HaulPanel"
	holder.AnchorPoint = Vector2.new(1, 0.5)
	local body = Components.frame(holder, UDim2.fromScale(1, 1))
	body.Name = "Body"
	body.Active = true
	HudPanel.new(body, 11, Tactical.Green)

	local title = HudPanel.text(body, "EXTRACTED", UDim2.new(1, -24, 0, 20), UDim2.fromOffset(12, 8), 19)
	title.TextXAlignment = Enum.TextXAlignment.Left
	title.TextColor3 = Tactical.Green
	local sub = HudPanel.text(body, "BROUGHT BACK", UDim2.fromOffset(120, 14), UDim2.fromOffset(12, 28), 11)
	sub.TextXAlignment = Enum.TextXAlignment.Left
	sub.TextColor3 = Tactical.Muted
	count = HudPanel.text(body, "", UDim2.fromOffset(80, 14), UDim2.new(1, -92, 0, 28), 11)
	count.TextXAlignment = Enum.TextXAlignment.Right
	count.TextColor3 = Tactical.Muted

	list = Instance.new("ScrollingFrame")
	list.Name = "HaulList"
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.Position = UDim2.fromOffset(8, HEAD)
	list.ScrollBarThickness = 4
	list.ScrollBarImageColor3 = Tactical.Bright
	list.ScrollingDirection = Enum.ScrollingDirection.Y
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.Selectable = false
	list.ZIndex = 4
	list.Parent = body
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, GAP)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = list

	local worth = HudPanel.text(body, "VALUE", UDim2.fromOffset(60, 18), UDim2.new(0, 12, 1, -27), 13)
	worth.TextXAlignment = Enum.TextXAlignment.Left
	worth.TextColor3 = Tactical.Muted
	total = HudPanel.text(body, "", UDim2.fromOffset(140, 18), UDim2.new(1, -152, 1, -27), 17)
	total.TextXAlignment = Enum.TextXAlignment.Right

	list:GetPropertyChangedSignal("CanvasPosition"):Connect(touched)
	body.MouseMoved:Connect(touched)
	list.MouseMoved:Connect(touched)
	local function hold(input: InputObject)
		local kind = input.UserInputType
		if kind == Enum.UserInputType.Touch or kind == Enum.UserInputType.MouseButton1 then
			finger = input
			touched()
		end
	end
	body.InputBegan:Connect(hold)
	list.InputBegan:Connect(hold)
	UserInputService.InputEnded:Connect(function(input)
		if finger and (input == finger or input.UserInputType == Enum.UserInputType.MouseButton1) then
			finger = nil
			touched()
		end
	end)
	-- First person holds the mouse in the middle of the screen, so the wheel scrolls the list from there too.
	UserInputService.InputChanged:Connect(function(input)
		if input.UserInputType ~= Enum.UserInputType.MouseWheel or not gui.Enabled or State.freeMouse then
			return
		end
		local bottom = math.max(0, list.AbsoluteCanvasSize.Y - list.AbsoluteWindowSize.Y)
		list.CanvasPosition = Vector2.new(0, math.clamp(list.CanvasPosition.Y - input.Position.Z * WHEEL, 0, bottom))
		touched()
	end)

	State.changed("haul", arrive)
	State.changed("run", function(run)
		if run then
			close()
		end
	end)
end

return Haul
