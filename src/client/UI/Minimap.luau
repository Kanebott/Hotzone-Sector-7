--!strict
-- The minimap at the top right: the block from above with north up, what is nearby, the button for the full map
-- and the nearest way out. Sizes are those of the design; a UIScale shrinks the whole panel to 40 %.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Extraction = require(ReplicatedStorage.Shared.Config.Extraction)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local MapPictures = require(ReplicatedStorage.Shared.Config.MapPictures)
local Zones = require(ReplicatedStorage.Shared.Config.Zones)
local Types = require(ReplicatedStorage.Shared.Types)
local Components = require("./Components")
local MapUi = require("./MapUi")
local Tactical = require("./TacticalTheme")

local WIDTH = 412
local SHARE = 0.4
local VIEW = 400
local MAP_STUDS = Zones.PingRange * Game.StudsPerMeter -- from the centre to the rim
local OTHER_LEVEL = 9 -- studs up or down before an exit gets an arrow
local IN_SIGHT = 60 -- metres
local MARKER = 24 -- the side of a marker's dot, in the units of the design
local UNDER_TINT = Color3.new(0.28, 0.28, 0.3)

export type Point = { position: Vector3, icon: MapUi.Icon, color: Color3, fill: Color3, edge: boolean }

local Minimap = {}
Minimap.Width = WIDTH

local holder: Frame
local scaler: UIScale
local view: Frame
local top: ImageLabel
local under: ImageLabel
local arrow: GuiObject
local toMarker: Frame -- the line from the player to their own marker
local coords: TextLabel
local keyBox: Frame
local openButton: Frame
local exitCard: Frame
local exitTitle: TextLabel
local exitLine: TextLabel
local markers: { { frame: Frame, point: Point } } = {}
local pings: { { frame: Frame, zone: Types.PingZone } } = {}
local shownPictures: string?

local function picture(zIndex: number): ImageLabel
	local label = Instance.new("ImageLabel")
	label.BackgroundTransparency = 1
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.ZIndex = zIndex
	label.Visible = false
	label.Parent = view
	return label
end

local function show(label: ImageLabel, id: number)
	label.Image = if id > 0 then `rbxassetid://{id}` else ""
	label.Visible = id > 0
end

function Minimap.start(parent: GuiObject, open: () -> ())
	holder = MapUi.frame(parent, 0, 0, WIDTH, 626)
	holder.Name = "Minimap"
	holder.AnchorPoint = Vector2.new(1, 0)
	holder.Position = UDim2.new(1, -8, 0, 4)
	scaler = Instance.new("UIScale")
	scaler.Parent = holder

	local panel = MapUi.frame(holder, 0, 0, WIDTH, 460, Tactical.Panel, Tactical.Line)
	local head = MapUi.frame(panel, 0, 0, 150, 46, Tactical.Head, Tactical.Line)
	MapUi.text(head, "MAP", 16, 5, 120, 30)
	coords = MapUi.text(panel, "", 150, 10, 254, 24, Tactical.Muted, Enum.TextXAlignment.Right)
	view = MapUi.frame(panel, 6, 52, VIEW, VIEW, Tactical.Slot)
	view.Name = "View"
	view.ClipsDescendants = true
	top = picture(1)
	under = picture(2)
	for i = 1, 5 do
		local down = MapUi.frame(view, i * VIEW / 6, 0, 1, VIEW, Tactical.Text)
		down.BackgroundTransparency = 0.88
		down.ZIndex = 3
		local across = MapUi.frame(view, 0, i * VIEW / 6, VIEW, 1, Tactical.Text)
		across.BackgroundTransparency = 0.88
		across.ZIndex = 3
	end
	MapUi.text(view, "N", VIEW / 2 - 15, 4, 30, 24, nil, Enum.TextXAlignment.Center).ZIndex = 8
	arrow = MapUi.icon(view, "you", 0, 0, 26, Color3.new(1, 1, 1))
	arrow.Name = "You"
	arrow.AnchorPoint = Vector2.new(0.5, 0.5)
	arrow.Position = UDim2.fromScale(0.5, 0.5)
	arrow.ZIndex = 9
	toMarker = MapUi.frame(view, 0, 0, 0, 3, Tactical.Hazard)
	toMarker.Name = "MarkerLine"
	toMarker.AnchorPoint = Vector2.new(0.5, 0.5)
	toMarker.ZIndex = 4
	toMarker.Visible = false
	-- The whole map is a button too: on a phone the button below it is small.
	local whole = MapUi.button(panel, "OpenMap", open)
	whole.Selectable = false
	whole.ZIndex = 10

	local button = MapUi.frame(holder, 0, 468, WIDTH, 56, Tactical.TabActive, Tactical.Bright)
	MapUi.text(button, "OPEN MAP", 100, 11, 180, 28)
	openButton = button
	keyBox = MapUi.frame(button, 288, 13, 30, 30, Tactical.Slot, Tactical.Bright)
	MapUi.text(keyBox, "M", 0, 3, 30, 20, nil, Enum.TextXAlignment.Center)
	MapUi.button(button, "OpenMapButton", open).Selectable = false

	exitCard = MapUi.frame(holder, WIDTH - 260, 532, 260, 94, Tactical.GreenBg, Tactical.Green)
	exitCard.Name = "Exit"
	MapUi.icon(exitCard, "exit", 14, 26, 42, Tactical.Green)
	exitTitle = MapUi.text(exitCard, "", 68, 6, 186, 24, Tactical.Green)
	exitLine = MapUi.text(exitCard, "", 68, 50, 186, 26)
	exitCard.Visible = false
end

-- width: how wide the panel is, in the units of the HUD. A compact panel is for phones, where the touch buttons start
-- right below it: the map itself is then the button, and the exit card moves beside it, `drop` units down.
function Minimap.resize(width: number, showKey: boolean, compact: boolean, drop: number)
	local scale = width / WIDTH
	scaler.Scale = scale
	keyBox.Visible = showKey
	openButton.Visible = not compact
	exitCard.Position = if compact
		then UDim2.fromOffset(-268, drop / scale)
		else UDim2.fromOffset(WIDTH - 260, 532)
end

function Minimap.setPoints(points: { Point })
	for _, entry in markers do
		entry.frame:Destroy()
	end
	table.clear(markers)
	for _, point in points do
		local frame, dot = MapUi.marker(view, point.icon, MARKER, point.color, point.fill, if point.edge then 7 else 5)
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(0.5, 0)
		round.Parent = dot
		table.insert(markers, { frame = frame, point = point })
	end
end

-- The radiation a Geiger ping found.
function Minimap.setPing(zones: { Types.PingZone })
	for _, entry in pings do
		entry.frame:Destroy()
	end
	table.clear(pings)
	for _, zone in zones do
		local color = if zone.level == "Red" then Tactical.Red else Tactical.Orange
		local frame = MapUi.frame(view, 0, 0, 0, 0, color)
		frame.AnchorPoint = Vector2.new(0.5, 0.5)
		frame.BackgroundTransparency = 0.5
		-- Higher levels win where zones overlap.
		frame.ZIndex = if zone.level == "Red" then 4 else 3
		table.insert(pings, { frame = frame, zone = zone })
	end
end

local function showPicture(block: string?, below: boolean)
	local key = `{block}`
	local ids = if block then MapPictures.Blocks[block] else nil
	local gray = ids ~= nil and ids.gray > 0
	if key ~= shownPictures then
		shownPictures = key
		show(top, if not ids then 0 elseif gray then ids.gray else ids.top)
		show(under, if not ids then 0 elseif ids.underGray > 0 then ids.underGray else ids.under)
		-- The colour picture is bright; dimmed it fits the panel until the grey one is uploaded.
		top:SetAttribute("Tint", if gray then 1 else 0.6)
	end
	local tint = (top:GetAttribute("Tint") or 1) :: number
	top.ImageColor3 = if below then UNDER_TINT else Color3.new(tint, tint, tint)
	under.ImageTransparency = if below then 0 else 1
end

function Minimap.update(
	block: string?,
	position: Vector3,
	facing: Vector3,
	exits: { Types.ExitSign }
)
	showPicture(block, position.Y < MapPictures.UnderBelow)
	local scale = VIEW / 2 / MAP_STUDS
	-- Blocks stand with their middle at the world's origin.
	local size = UDim2.fromOffset(MapPictures.Side * scale, MapPictures.Side * scale)
	local at = UDim2.fromOffset(VIEW / 2 - position.X * scale, VIEW / 2 - position.Z * scale)
	for _, label in { top, under } do
		label.Position = at
		label.Size = size
	end
	arrow.Rotation = math.deg(math.atan2(facing.X, -facing.Z))
	local offset = Vector2.new(position.X, position.Z) + Vector2.one * MapPictures.Side / 2
	coords.Text = `X: {math.floor(offset.X / Game.StudsPerMeter)}   Y: {math.floor(offset.Y / Game.StudsPerMeter)}`

	toMarker.Visible = false
	for _, entry in markers do
		local point = entry.point
		local x = (point.position.X - position.X) * scale
		local y = (point.position.Z - position.Z) * scale
		local rim = VIEW / 2 - MARKER / 2 - 3
		local far = math.max(math.abs(x), math.abs(y))
		if point.edge and far > rim then
			x, y = x * rim / far, y * rim / far
		end
		entry.frame.Position = UDim2.fromOffset(VIEW / 2 + x, VIEW / 2 + y)
		entry.frame.Visible = math.max(math.abs(x), math.abs(y)) <= VIEW / 2
		-- "you" is the icon of the player's own marker.
		if point.icon == "you" then
			toMarker.Position = UDim2.fromOffset(VIEW / 2 + x / 2, VIEW / 2 + y / 2)
			toMarker.Size = UDim2.fromOffset(math.sqrt(x * x + y * y), 3)
			toMarker.Rotation = math.deg(math.atan2(y, x))
			toMarker.Visible = true
		end
	end
	for _, entry in pings do
		local zone = entry.zone
		local right = zone.cframe.RightVector
		entry.frame.Position = UDim2.fromOffset(
			VIEW / 2 + (zone.cframe.Position.X - position.X) * scale,
			VIEW / 2 + (zone.cframe.Position.Z - position.Z) * scale
		)
		entry.frame.Size = UDim2.fromOffset(zone.size.X * scale, zone.size.Z * scale)
		entry.frame.Rotation = math.deg(math.atan2(right.Z, right.X))
	end

	local nearest: Types.ExitSign? = nil
	local best = math.huge
	for _, exit in exits do
		local distance = (exit.position - position).Magnitude
		if distance < best then
			nearest, best = exit, distance
		end
	end
	exitCard.Visible = nearest ~= nil
	if nearest then
		local metres = math.floor(best / Game.StudsPerMeter)
		local rise = nearest.rise
		-- Exits can be on another level, for example a tunnel under the street.
		local level = if rise > OTHER_LEVEL then " ▲" elseif rise < -OTHER_LEVEL then " ▼" else ""
		local kind: string = (Extraction.Kinds :: any)[nearest.kind] or nearest.kind
		exitTitle.Text = if metres <= IN_SIGHT then "EXIT IN SIGHT" else kind:upper()
		exitLine.Text = `{metres} m{level}  ›`
	end
end

-- The width the panel gets, in screen pixels, and whether it is the compact one: 40 % of the design's size.
-- hudScale: the HUD's UIScale. room: screen pixels between the top and the touch buttons below.
function Minimap.screenWidth(hudScale: number, touch: boolean, room: number): (number, boolean)
	local width = WIDTH * SHARE * hudScale
	if touch then
		return math.max(math.min(width, room * WIDTH / 460), 90), true
	end
	return width, false
end

function Minimap.key(): boolean
	return UserInputService.KeyboardEnabled and not Components.usingGamepad()
end

return Minimap
