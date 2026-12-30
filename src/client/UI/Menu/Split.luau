--!strict
-- The window for splitting a stack: drag the bar to the right to choose how many to drop. Studs style.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local Components = require("../Components")
local Kit = require("./Kit")

local rgb = Color3.fromRGB
local INK = rgb(20, 26, 42)
local GOLD = rgb(255, 205, 80)
local WHITE = rgb(255, 255, 255)
local DIM = rgb(201, 210, 223)
local GREEN = { rgb(110, 209, 58), rgb(62, 154, 27), rgb(184, 242, 122) }
local RED = { rgb(232, 69, 60), rgb(169, 42, 36), rgb(255, 138, 128) }
local BLUE = { rgb(63, 169, 245), rgb(31, 111, 191), rgb(158, 216, 255) }
local GREY = { rgb(140, 150, 163), rgb(90, 98, 112), rgb(210, 216, 224) }
local WIDE = 440 -- of the bar

local Split = {}

local uid: number?
local amount = 0
local most = 0
local track: Frame?
local show: () -> () = function() end
local held: InputObject?
local listening = false

function Split.open(stack: number)
	uid = stack
	amount = 0
	held = nil
end

function Split.close()
	uid = nil
	held = nil
	track = nil
end

local function round(object: GuiObject, radius: number)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, radius)
	corner.Parent = object
end

local function box(parent: Instance, x: number, y: number, w: number, h: number, color: Color3, radius: number, line: number?): Frame
	local frame = Kit.rect(parent, x, y, w, h, color)
	round(frame, radius)
	if line then
		Kit.stroke(frame, INK, line)
	end
	return frame
end

-- White text with a dark outline.
local function label(parent: Instance, x: number, y: number, w: number, h: number, text: string, size: number, color: Color3?): TextLabel
	local made = Instance.new("TextLabel")
	made.BackgroundTransparency = 1
	made.Position = UDim2.fromOffset(x, y)
	made.Size = UDim2.fromOffset(w, h)
	made.Font = Enum.Font.FredokaOne
	made.Text = text
	made.TextSize = size
	made.TextColor3 = color or WHITE
	made.TextWrapped = false
	local stroke = Instance.new("UIStroke")
	stroke.Color = INK
	stroke.Thickness = 2.5
	stroke.Parent = made
	made.Parent = parent
	return made
end

-- A coloured face on a darker lip, with a shine strip.
local function button(parent: Instance, name: string, x: number, y: number, w: number, h: number, text: string, colors: { Color3 }, onClick: () -> ()): (TextButton, (string, { Color3 }) -> ())
	local lip = box(parent, x, y, w, h, colors[2], 10, 3)
	local face = Instance.new("TextButton")
	face.Name = name
	face.AutoButtonColor = false
	face.BorderSizePixel = 0
	face.Size = UDim2.fromOffset(w, h - 5)
	face.BackgroundColor3 = colors[1]
	face.Text = ""
	round(face, 10)
	face.Parent = lip
	local shine = box(face, 6, 4, w - 12, math.floor((h - 5) * 0.3), colors[3], 6)
	shine.BackgroundTransparency = 0.45
	local caption = label(face, 0, 0, w, h - 5, text, math.min(30, math.floor(h * 0.5)))
	face.MouseButton1Down:Connect(function()
		face.Position = UDim2.fromOffset(0, 4)
	end)
	face.MouseButton1Up:Connect(function()
		face.Position = UDim2.fromOffset(0, 0)
	end)
	face.MouseLeave:Connect(function()
		face.Position = UDim2.fromOffset(0, 0)
	end)
	face.Activated:Connect(onClick)
	return face, function(newText, newColors)
		caption.Text = newText
		lip.BackgroundColor3 = newColors[2]
		face.BackgroundColor3 = newColors[1]
		shine.BackgroundColor3 = newColors[3]
	end
end

local function set(n: number)
	amount = math.clamp(n, 0, most)
	show()
end

local function slide(input: InputObject)
	local bar = track
	if bar and bar.AbsoluteSize.X > 0 then
		local alpha = math.clamp((input.Position.X - bar.AbsolutePosition.X) / bar.AbsoluteSize.X, 0, 1)
		set(math.floor(alpha * most + 0.5))
	end
end

local function listen()
	if listening then
		return
	end
	listening = true
	UserInputService.InputChanged:Connect(function(input)
		local active = held
		if active and (input == active or active.UserInputType == Enum.UserInputType.MouseButton1 and input.UserInputType == Enum.UserInputType.MouseMovement) then
			slide(input)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		local active = held
		if active and (input == active or input.UserInputType == Enum.UserInputType.MouseButton1) then
			held = nil
		end
	end)
end

-- Draws the window over the page, if a stack is being split. The page is redrawn often; the choice stays.
function Split.draw(canvas: Instance, run: Types.RunView?, redraw: () -> ())
	local stack = if run and uid then (Stacks.find(run.items, uid)) else nil
	if not stack or stack.n < 2 then
		Split.close()
		return
	end
	local chosen = stack.uid
	most = stack.n
	amount = math.min(amount, most)
	listen()

	local function close()
		Split.close()
		redraw()
	end

	-- Swallows clicks on the page behind.
	local shade = Instance.new("TextButton")
	shade.Name = "SplitShade"
	shade.AutoButtonColor = false
	shade.BorderSizePixel = 0
	shade.Text = ""
	shade.Modal = true
	shade.BackgroundColor3 = Color3.new(0, 0, 0)
	shade.BackgroundTransparency = 0.45
	shade.Position = UDim2.fromOffset(-1500, -900)
	shade.Size = UDim2.fromOffset(Kit.WIDTH + 3000, Kit.HEIGHT + 1800)
	shade.ZIndex = 30
	shade.Parent = canvas

	local x, y = (Kit.WIDTH - 560) / 2 + 1500, 270 + 900
	box(shade, x, y + 8, 560, 370, Color3.new(0, 0, 0), 14).BackgroundTransparency = 0.5
	local panel = box(shade, x, y, 560, 370, rgb(31, 39, 62), 14, 3.5)
	panel.Active = true
	Kit.stroke(box(panel, 6, 6, 548, 358, rgb(31, 39, 62), 10), GOLD, 2)

	local ribbon = box(panel, 140, -30, 280, 62, BLUE[1], 10, 3)
	ribbon.Rotation = -4
	label(ribbon, 0, 0, 280, 62, "SPLIT STACK", 34)
	button(panel, "SplitClose", 526, -20, 54, 56, "X", RED, close)

	Kit.picture(panel, 40, 50, 92, 78, stack.id, Items[stack.id].name)
	label(panel, 148, 56, 380, 32, Items[stack.id].name, 26, DIM).TextXAlignment = Enum.TextXAlignment.Left
	local count = label(panel, 148, 88, 380, 48, "", 44, GOLD)
	count.Name = "SplitCount"
	count.TextXAlignment = Enum.TextXAlignment.Left

	local bar = box(panel, 60, 166, WIDE, 30, rgb(45, 51, 64), 15, 3)
	track = bar
	local fill = box(bar, 0, 0, 0, 30, GREEN[1], 15)
	local knob = box(bar, -22, -9, 44, 48, GOLD, 12, 3)
	box(knob, 14, 12, 4, 24, rgb(214, 148, 22), 2)
	box(knob, 26, 12, 4, 24, rgb(214, 148, 22), 2)
	-- Taller than the bar, so a finger can hit it.
	local grip = Instance.new("TextButton")
	grip.Name = "SplitBar"
	grip.BackgroundTransparency = 1
	grip.Text = ""
	grip.Selectable = false
	grip.Position = UDim2.fromOffset(-22, -18)
	grip.Size = UDim2.fromOffset(WIDE + 44, 66)
	grip.ZIndex = 3
	grip.Parent = bar
	grip.InputBegan:Connect(function(input)
		local type = input.UserInputType
		if type == Enum.UserInputType.MouseButton1 or type == Enum.UserInputType.Touch then
			held = input
			slide(input)
		end
	end)
	label(panel, 24, 212, 72, 24, "0", 20, DIM)
	label(panel, 464, 212, 72, 24, tostring(stack.n), 20, DIM)

	button(panel, "SplitLess", 150, 214, 60, 50, "-", BLUE, function()
		set(amount - 1)
	end)
	button(panel, "SplitMore", 350, 214, 60, 50, "+", BLUE, function()
		set(amount + 1)
	end)
	local drop, restyle = button(panel, "SplitDrop", 60, 284, 440, 64, "", GREY, function()
		local n = amount
		if n < 1 then
			return
		end
		Split.close()
		if not Components.request("SplitItem", chosen, n) then
			Split.open(chosen)
		end
		redraw()
	end)

	show = function()
		local alpha = amount / most
		count.Text = `{amount} / {most}`
		fill.Size = UDim2.fromOffset(math.floor(WIDE * alpha), 30)
		fill.Visible = amount > 0
		knob.Position = UDim2.fromOffset(math.floor(WIDE * alpha) - 22, -9)
		restyle(if amount > 0 then `DROP {amount}` else "DRAG THE BAR", if amount > 0 then GREEN else GREY)
	end
	show()
	if UserInputService.GamepadEnabled then
		Components.focus(drop)
	end
end

return Split
