--!strict
-- Building blocks of the full-screen menus. They are laid out on a fixed 1672 x 941 canvas, like the designs,
-- which is scaled to fit the screen.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Theme = require("../TacticalTheme")

local Kit = {}

Kit.WIDTH = 1672
Kit.HEIGHT = 941

export type Button = {
	face: TextButton,
	setText: (string) -> (),
	setEnabled: (boolean) -> (),
}
export type Style = "plain" | "green" | "red" | "on"

local STYLES = {
	plain = { fill = Color3.fromRGB(35, 36, 36), line = Theme.Bright, text = Theme.Text },
	green = { fill = Theme.GreenBg, line = Color3.fromRGB(61, 106, 53), text = Theme.Green },
	red = { fill = Theme.RedBg, line = Color3.fromRGB(110, 42, 39), text = Theme.Red },
	on = { fill = Theme.TabActive, line = Theme.Bright, text = Color3.new(1, 1, 1) },
}

-- 12345 -> "12,345"
function Kit.money(amount: number): string
	local digits = tostring(math.floor(amount))
	return (digits:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", ""))
end

-- A ScreenGui with the canvas in the middle.
function Kit.screen(name: string, order: number): (Frame, ScreenGui)
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.DisplayOrder = order
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets

	local canvas = Instance.new("Frame")
	canvas.Name = "Canvas"
	canvas.BackgroundColor3 = Theme.Bg
	canvas.BorderSizePixel = 0
	canvas.Active = true -- clicks do not reach the world
	canvas.AnchorPoint = Vector2.new(0.5, 0.5)
	canvas.Position = UDim2.fromScale(0.5, 0.5)
	canvas.Size = UDim2.fromOffset(Kit.WIDTH, Kit.HEIGHT)
	canvas.Parent = gui
	local scale = Instance.new("UIScale")
	scale.Parent = canvas
	local function fit()
		local size = gui.AbsoluteSize
		scale.Scale = math.min(size.X / Kit.WIDTH, size.Y / Kit.HEIGHT)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	fit()
	return canvas, gui
end

function Kit.stroke(object: GuiObject, color: Color3, thickness: number?)
	local stroke = Instance.new("UIStroke")
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Color = color
	stroke.Thickness = thickness or 1.5
	stroke.Parent = object
end

function Kit.rect(parent: Instance, x: number, y: number, w: number, h: number, fill: Color3?, line: Color3?): Frame
	local frame = Instance.new("Frame")
	frame.BorderSizePixel = 0
	frame.Position = UDim2.fromOffset(x, y)
	frame.Size = UDim2.fromOffset(w, h)
	if fill then
		frame.BackgroundColor3 = fill
	else
		frame.BackgroundTransparency = 1
	end
	if line then
		Kit.stroke(frame, line)
	end
	frame.Parent = parent
	return frame
end

-- `align` says which point of the text `x` is.
function Kit.text(
	parent: Instance,
	x: number,
	y: number,
	text: string,
	size: number,
	color: Color3?,
	align: ("Left" | "Center" | "Right")?,
	width: number?
): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.FontFace = Theme.Bold
	label.Text = text
	label.TextSize = size
	label.TextColor3 = color or Theme.Text
	local side = align or "Left"
	local w = width or 420
	label.TextXAlignment = (Enum.TextXAlignment :: any)[side]
	label.TextYAlignment = Enum.TextYAlignment.Top
	label.TextWrapped = width ~= nil
	label.Size = UDim2.fromOffset(w, if width then size * 4 else size * 1.3)
	label.Position = UDim2.fromOffset(if side == "Right" then x - w elseif side == "Center" then x - w / 2 else x, y)
	label.Parent = parent
	return label
end

function Kit.panel(parent: Instance, x: number, y: number, w: number, h: number, title: string?): Frame
	local panel = Kit.rect(parent, x, y, w, h, Theme.Panel, Theme.Line)
	if title then
		Kit.rect(panel, 0, 0, w, 42, Theme.Head, Theme.Line)
		Kit.text(panel, 18, 4, title, 27)
	end
	return panel
end

function Kit.button(
	parent: Instance,
	name: string,
	x: number,
	y: number,
	w: number,
	h: number,
	text: string,
	style: Style?,
	onClick: () -> ()
): Button
	local look = STYLES[style or "plain"]
	local face = Instance.new("TextButton")
	face.Name = name
	face.BorderSizePixel = 0
	face.Position = UDim2.fromOffset(x, y)
	face.Size = UDim2.fromOffset(w, h)
	face.BackgroundColor3 = look.fill
	face.FontFace = Theme.Bold
	face.Text = text
	face.TextSize = math.min(26, math.floor(h * 0.46))
	face.TextColor3 = look.text
	Kit.stroke(face, look.line)
	face.Parent = parent
	local enabled = true
	face.Activated:Connect(function()
		if enabled then
			onClick()
		end
	end)
	return {
		face = face,
		setText = function(value)
			face.Text = value
		end,
		setEnabled = function(value)
			enabled = value
			face.AutoButtonColor = value
			face.TextColor3 = if value then look.text else Theme.Muted
			face.BackgroundTransparency = if value then 0 else 0.6
		end,
	}
end

-- A picture from the atlases, fitted into the box. Until the atlases are uploaded it shows `fallback` instead.
function Kit.picture(parent: Instance, x: number, y: number, w: number, h: number, key: string, fallback: string?, tint: Color3?)
	-- Ammunition without a picture of its own is the ammo box with its gun in front of it.
	local gun = key:match("^Ammo(%a+)$")
	if gun and not Icons.get(key) and Icons.get("Ammo") then
		Kit.picture(parent, x, y, w, h, "Ammo", fallback, tint)
		Kit.picture(parent, x, y + math.floor(h * 0.55), math.floor(w * 0.8), math.ceil(h * 0.45), gun, nil, tint)
		return
	end
	local icon = Icons.get(key)
	if not icon then
		if fallback then
			local label = Kit.text(parent, x, y, fallback, math.clamp(math.floor(h / 4), 14, 20), Theme.Muted, "Left", w)
			label.Size = UDim2.fromOffset(w, h)
			label.TextXAlignment = Enum.TextXAlignment.Center
			label.TextYAlignment = Enum.TextYAlignment.Center
		end
		return
	end
	local scale = math.min(w / icon.size.X, h / icon.size.Y)
	local image = Instance.new("ImageLabel")
	image.Name = key
	image.BackgroundTransparency = 1
	image.Image = icon.image
	image.ImageRectOffset = icon.offset
	image.ImageRectSize = icon.size
	image.ImageColor3 = tint or Color3.new(1, 1, 1)
	image.Size = UDim2.fromOffset(icon.size.X * scale, icon.size.Y * scale)
	image.Position = UDim2.fromOffset(x + (w - icon.size.X * scale) / 2, y + (h - icon.size.Y * scale) / 2)
	image.Parent = parent
end

-- Removes what was drawn in a frame before drawing it again.
function Kit.clear(frame: Instance)
	for _, child in frame:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

return Kit
