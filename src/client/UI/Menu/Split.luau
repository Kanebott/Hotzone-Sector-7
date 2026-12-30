--!strict
-- The window for splitting a stack: drag the bar to the right to choose how many to drop.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local Components = require("../Components")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")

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

	local panel = Kit.panel(shade, (Kit.WIDTH - 560) / 2 + 1500, 280 + 900, 560, 360, "SPLIT STACK")
	panel.Active = true
	Kit.button(panel, "SplitClose", 506, 3, 50, 36, "X", "red", close)

	Kit.picture(panel, 24, 58, 150, 100, stack.id, Items[stack.id].name)
	Kit.text(panel, 192, 66, string.upper(Items[stack.id].name), 30, Theme.Text)
	local count = Kit.text(panel, 192, 106, "", 38, Theme.Orange)
	count.Name = "SplitCount"

	local bar = Kit.rect(panel, 60, 186, WIDE, 12, Theme.Slot, Theme.Bright)
	track = bar
	local fill = Kit.rect(bar, 0, 0, 0, 12, Theme.Text)
	local knob = Kit.rect(bar, -7, -12, 14, 36, Theme.TabActive, Theme.Text)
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
	Kit.text(panel, 60, 224, "0", 22, Theme.Muted, "Center", 60)
	Kit.text(panel, 500, 224, tostring(stack.n), 22, Theme.Muted, "Center", 60)

	Kit.button(panel, "SplitLess", 210, 214, 60, 44, "-", "plain", function()
		set(amount - 1)
	end)
	Kit.button(panel, "SplitMore", 290, 214, 60, 44, "+", "plain", function()
		set(amount + 1)
	end)
	local drop = Kit.button(panel, "SplitDrop", 24, 282, 512, 56, "", "red", function()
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
		fill.Size = UDim2.fromOffset(math.floor(WIDE * alpha), 12)
		fill.Visible = amount > 0
		knob.Position = UDim2.fromOffset(math.floor(WIDE * alpha) - 7, -12)
		drop.setText(if amount > 0 then `DROP {amount}` else "DRAG THE BAR")
		drop.setEnabled(amount > 0)
	end
	show()
	if UserInputService.GamepadEnabled then
		Components.focus(drop.face)
	end
end

return Split
