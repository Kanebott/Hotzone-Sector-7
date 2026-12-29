--!strict
-- The cut-corner panels of the in-run HUD: a dark body, a wash of the accent colour and the outline.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local HudArt = require(ReplicatedStorage.Shared.Config.HudArt)
local Theme = require("./TacticalTheme")

local ART_CUT = 44 -- corner cut in the panel pictures
local ART_SIZE = 256
local MARGIN = 108
local PRESS = TweenInfo.new(0.06)
local BODY = Color3.fromRGB(14, 16, 16)

export type Panel = {
	root: Frame,
	paint: (accent: Color3, strength: number) -> (),
}
export type Button = {
	root: Frame,
	face: TextButton,
	panel: Panel,
	setOn: (on: boolean) -> (),
	setEnabled: (enabled: boolean) -> (),
}
export type ButtonProps = {
	name: string,
	size: UDim2,
	accent: Color3,
	position: UDim2?,
	anchorPoint: Vector2?,
	layoutOrder: number?,
	label: string?,
	labelSize: number?,
	icon: string?, -- a picture of HudArt
	code: string?,
	cut: number?,
	onClick: (() -> ())?,
}

local HudPanel = {}

function HudPanel.text(parent: Instance, text: string, size: UDim2, position: UDim2, textSize: number): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.FontFace = Theme.Bold
	label.Text = text
	label.TextSize = textSize
	label.TextColor3 = Theme.Text
	label.Size = size
	label.Position = position
	label.ZIndex = 5
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 1
	stroke.Color = Theme.Bg
	stroke.Parent = label
	label.Parent = parent
	return label
end

local function slice(parent: Instance, image: string, cut: number, order: number): ImageLabel
	local label = Instance.new("ImageLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Image = image
	label.ScaleType = Enum.ScaleType.Slice
	label.SliceCenter = Rect.new(MARGIN, MARGIN, ART_SIZE - MARGIN, ART_SIZE - MARGIN)
	label.SliceScale = cut / ART_CUT
	label.ZIndex = order
	label.Parent = parent
	return label
end

-- A picture of the HUD atlas, or nil while it is not uploaded.
function HudPanel.icon(parent: Instance, name: string, size: UDim2, position: UDim2): ImageLabel?
	local art = HudArt.icon(name)
	if not art then
		return nil
	end
	local image = Instance.new("ImageLabel")
	image.Name = name .. "Icon"
	image.BackgroundTransparency = 1
	image.Image = art.image
	image.ImageRectOffset = art.offset
	image.ImageRectSize = art.size
	image.ScaleType = Enum.ScaleType.Fit
	image.Size = size
	image.Position = position
	image.ZIndex = 4
	image.Parent = parent
	return image
end

function HudPanel.new(parent: Instance, cut: number, accent: Color3): Panel
	local root = Instance.new("Frame")
	root.Name = "Panel"
	root.BackgroundTransparency = 1
	root.Size = UDim2.fromScale(1, 1)
	root.ZIndex = 0 -- under whatever the panel holds
	root.Parent = parent

	local fill, lines = HudArt.image("fill"), HudArt.image("lines")
	local paint: (Color3, number) -> ()
	if fill and lines then
		local body = slice(root, fill, cut, 1)
		body.ImageColor3 = BODY
		body.ImageTransparency = 0.07
		local wash = slice(root, fill, cut, 2)
		local gradient = Instance.new("UIGradient")
		gradient.Rotation = 90
		gradient.Parent = wash
		local edge = slice(root, lines, cut, 3)
		paint = function(color: Color3, strength: number)
			wash.ImageColor3 = color
			gradient.Transparency = NumberSequence.new(1 - strength * 0.45, 1 - strength)
			edge.ImageColor3 = color
		end
	else
		root.BackgroundTransparency = 0.07
		root.BorderSizePixel = 0
		local stroke = Instance.new("UIStroke")
		stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		stroke.Thickness = 1.5
		stroke.Parent = root
		paint = function(color: Color3, strength: number)
			root.BackgroundColor3 = BODY:Lerp(color, strength)
			stroke.Color = color
		end
	end
	paint(accent, 0.14)
	return { root = root, paint = paint }
end

function HudPanel.button(parent: Instance, props: ButtonProps): Button
	local root = Instance.new("Frame")
	root.Name = props.name
	root.BackgroundTransparency = 1
	root.Size = props.size
	root.Position = props.position or UDim2.new()
	root.AnchorPoint = props.anchorPoint or Vector2.zero
	root.LayoutOrder = props.layoutOrder or 0
	root.Parent = parent

	local face = Instance.new("TextButton")
	face.Name = "Face"
	face.Text = ""
	face.AutoButtonColor = false
	face.BackgroundTransparency = 1
	face.Size = UDim2.fromScale(1, 1)
	face.Parent = root

	local panel = HudPanel.new(face, props.cut or 8, props.accent)

	local art = if props.icon then HudArt.icon(props.icon) else nil
	local picture: ImageLabel? = nil
	if art then
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Image = art.image
		image.ImageRectOffset = art.offset
		image.ImageRectSize = art.size
		image.ScaleType = Enum.ScaleType.Fit
		image.Position = UDim2.new(0, 4, 0, 9)
		image.Size = UDim2.new(1, -8, 1, if props.label then -23 else -18)
		image.ZIndex = 4
		image.Parent = face
		picture = image
	end

	local label: TextLabel? = nil
	if props.label then
		-- Without the picture the name takes the middle.
		label = HudPanel.text(
			face,
			props.label,
			UDim2.new(1, 0, 0, 14),
			if art then UDim2.new(0, 0, 1, -16) else UDim2.new(0, 0, 0.5, -7),
			props.labelSize or 12
		)
	end
	local code: TextLabel? = nil
	if props.code then
		local mark = HudPanel.text(face, props.code, UDim2.fromOffset(34, 8), UDim2.fromOffset(10, 3), 7)
		mark.TextXAlignment = Enum.TextXAlignment.Left
		code = mark
	end

	local on, enabled, held = false, true, false
	local function paint()
		local accent = if enabled then props.accent else Theme.Line:Lerp(Theme.Bright, 0.6)
		panel.paint(accent, if not enabled then 0.04 elseif held then 0.6 elseif on then 0.42 else 0.14)
		if label then
			label.TextColor3 = if not enabled then Theme.Muted elseif on then props.accent else Theme.Text
		end
		if code then
			code.TextColor3 = accent
		end
		if picture then
			picture.ImageTransparency = if enabled then 0 else 0.7
		end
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
		panel = panel,
		setOn = function(value)
			on = value
			paint()
		end,
		setEnabled = function(value)
			enabled = value
			paint()
		end,
	}
end

return HudPanel
