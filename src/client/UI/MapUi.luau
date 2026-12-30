--!strict
-- The small pieces the minimap and the full map are built from, in the pixels of the Figma design.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MapPictures = require(ReplicatedStorage.Shared.Config.MapPictures)
local Tactical = require("./TacticalTheme")

export type Icon = "loot" | "danger" | "rad" | "exit" | "you"

local ICON_SIDE = 128
local ICONS: { [string]: { at: number, text: string } } = {
	loot = { at = 0, text = "▣" },
	danger = { at = 1, text = "☠" },
	rad = { at = 2, text = "☢" },
	exit = { at = 3, text = "➤" },
	you = { at = 4, text = "▲" },
}

local MapUi = {}

function MapUi.frame(
	parent: Instance,
	x: number,
	y: number,
	width: number,
	height: number,
	color: Color3?,
	stroke: Color3?
): Frame
	local frame = Instance.new("Frame")
	frame.Position = UDim2.fromOffset(x, y)
	frame.Size = UDim2.fromOffset(width, height)
	frame.BorderSizePixel = 0
	if color then
		frame.BackgroundColor3 = color
	else
		frame.BackgroundTransparency = 1
	end
	if stroke then
		MapUi.stroke(frame, stroke, 2)
	end
	frame.Parent = parent
	return frame
end

function MapUi.stroke(object: GuiObject, color: Color3, thickness: number)
	local stroke = Instance.new("UIStroke")
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Color = color
	stroke.Thickness = thickness
	stroke.Parent = object
end

function MapUi.text(
	parent: Instance,
	text: string,
	x: number,
	y: number,
	width: number,
	size: number,
	color: Color3?,
	align: Enum.TextXAlignment?
): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Position = UDim2.fromOffset(x, y)
	label.Size = UDim2.fromOffset(width, math.ceil(size * 1.3))
	label.FontFace = Tactical.Bold
	label.TextSize = size
	label.TextColor3 = color or Tactical.Text
	label.TextXAlignment = align or Enum.TextXAlignment.Left
	label.TextWrapped = false
	label.Text = text
	label.Parent = parent
	return label
end

-- A button that fills its parent or a rectangle of it.
function MapUi.button(parent: Instance, name: string, onClick: () -> ()): TextButton
	local button = Instance.new("TextButton")
	button.Name = name
	button.Text = ""
	button.BackgroundTransparency = 1
	button.AutoButtonColor = false
	button.Selectable = true
	button.Size = UDim2.fromScale(1, 1)
	button.Parent = parent
	button.Activated:Connect(onClick)
	return button
end

function MapUi.icon(parent: Instance, icon: Icon, x: number, y: number, side: number, color: Color3): GuiObject
	local spec = ICONS[icon]
	if MapPictures.Icons > 0 then
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Position = UDim2.fromOffset(x, y)
		image.Size = UDim2.fromOffset(side, side)
		image.Image = `rbxassetid://{MapPictures.Icons}`
		image.ImageRectOffset = Vector2.new(spec.at * ICON_SIDE, 0)
		image.ImageRectSize = Vector2.new(ICON_SIDE, ICON_SIDE)
		image.ImageColor3 = color
		image.Parent = parent
		return image
	end
	local label = MapUi.text(parent, spec.text, x, y, side, side, color, Enum.TextXAlignment.Center)
	label.Size = UDim2.fromOffset(side, side)
	return label
end

-- Recolours an icon, which is a picture or, while there is none, a letter.
function MapUi.tint(icon: GuiObject, color: Color3)
	if icon:IsA("ImageLabel") then
		icon.ImageColor3 = color
	elseif icon:IsA("TextLabel") then
		icon.TextColor3 = color
	end
end

-- A square marker with its icon, centred on a point. The holder has no size, so it can be scaled about that point.
function MapUi.marker(
	parent: Instance,
	icon: Icon,
	side: number,
	color: Color3,
	fill: Color3,
	zIndex: number
): (Frame, Frame)
	local holder = MapUi.frame(parent, 0, 0, 0, 0)
	holder.ZIndex = zIndex
	local box = MapUi.frame(holder, -side / 2, -side / 2, side, side, fill, color)
	box.BackgroundTransparency = 0.05
	MapUi.icon(box, icon, side * 0.15, side * 0.15, side * 0.7, color)
	return holder, box
end

-- A see-through ring or patch around a point.
function MapUi.zone(parent: Instance, width: number, height: number, color: Color3, zIndex: number): Frame
	local zone = MapUi.frame(parent, 0, 0, width, height, color)
	zone.AnchorPoint = Vector2.new(0.5, 0.5)
	zone.BackgroundTransparency = 0.82
	zone.ZIndex = zIndex
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = zone
	MapUi.stroke(zone, color, 2)
	return zone
end

return MapUi
