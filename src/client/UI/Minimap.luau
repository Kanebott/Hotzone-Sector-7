--!strict
-- The picture of the block on the minimap. Below ground the tunnels light up and the streets stay as a faint shadow.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MapPictures = require(ReplicatedStorage.Shared.Config.MapPictures)

local STREETS = Color3.new(1, 1, 1)
local STREETS_FROM_BELOW = Color3.new(0.28, 0.28, 0.3)

local Minimap = {}

local top: ImageLabel
local under: ImageLabel
local shownBlock: string?

local function picture(map: GuiObject, zIndex: number): ImageLabel
	local label = Instance.new("ImageLabel")
	label.BackgroundTransparency = 1
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.ZIndex = zIndex -- under the radiation zones, which start at 1
	label.Visible = false
	label.Parent = map
	return label
end

local function show(label: ImageLabel, id: number)
	label.Image = if id > 0 then `rbxassetid://{id}` else ""
	label.Visible = id > 0
end

function Minimap.start(map: GuiObject)
	top = picture(map, -1)
	under = picture(map, 0)
end

-- toScreen turns a world direction into the minimap's right and down; scale is pixels per stud.
function Minimap.update(block: string?, position: Vector3, scale: number, toScreen: (Vector3) -> (number, number))
	if block ~= shownBlock then
		shownBlock = block
		local ids = if block then MapPictures.Blocks[block] else nil
		show(top, if ids then ids.top else 0)
		show(under, if ids then ids.under else 0)
	end
	local below = position.Y < MapPictures.UnderBelow
	top.ImageColor3 = if below then STREETS_FROM_BELOW else STREETS
	under.ImageTransparency = if below then 0 else 1

	-- Blocks stand with their middle at the world's origin.
	local x, y = toScreen(-position)
	local axisX, axisY = toScreen(Vector3.xAxis)
	local at = UDim2.new(0.5, x * scale, 0.5, y * scale)
	local size = UDim2.fromOffset(MapPictures.Side * scale, MapPictures.Side * scale)
	local rotation = math.deg(math.atan2(axisY, axisX))
	for _, label in { top, under } do
		label.Position = at
		label.Size = size
		label.Rotation = rotation
	end
end

return Minimap
