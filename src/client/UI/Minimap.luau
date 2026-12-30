--!strict
-- The minimap at the top right: the block from above with north up, what is nearby, the button for the full map
-- and the nearest way out. Sizes are those of the design; a UIScale shrinks the whole panel to 40 %.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Extraction = require(ReplicatedStorage.Shared.Config.Extraction)
local Noise = require(ReplicatedStorage.Shared.Config.Noise)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local MapPictures = require(ReplicatedStorage.Shared.Config.MapPictures)
local Zones = require(ReplicatedStorage.Shared.Config.Zones)
local Types = require(ReplicatedStorage.Shared.Types)
local Components = require("./Components")
local LootAreas = require("./LootAreas")
local MapUi = require("./MapUi")
local Tactical = require("./TacticalTheme")
local MapIntel = require(ReplicatedStorage.Shared.Logic.MapIntel)
local State = require("../Controllers/State")
local Mates = require("../Controllers/Mates")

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
local ring: Frame -- how far the player can be heard right now
local ringEdge: UIStroke
local noise = 0 -- metres
local reach = 0 -- the radius of the ring on screen; it follows the noise smoothly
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
local areas: { { zone: Frame, bar: Frame, loot: Types.MapLoot } } = {}
local mates: { GuiObject } = {}
local lootCard: Frame
local lootTitle: TextLabel
local lootOdds: { TextLabel } = {}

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
	ring = MapUi.zone(view, 0, 0, Tactical.Green, 4)
	ring.Name = "NoiseRing"
	ring.Position = UDim2.fromScale(0.5, 0.5)
	ring.BackgroundTransparency = 0.86
	ringEdge = ring:FindFirstChildOfClass("UIStroke") :: UIStroke
	ringEdge.Thickness = 3
	ring.Visible = false
	State.changed("stealth", function(stealth: Types.Stealth?)
		noise = if stealth then stealth.noise else 0
	end)
	State.changed("run", function(run)
		if not run then
			noise, reach = 0, 0
			ring.Visible = false
		end
	end)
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

	lootCard = MapUi.frame(holder, 0, 634, WIDTH, 84, Tactical.Panel, Tactical.Line)
	lootCard.Name = "LootCard"
	lootCard.Visible = false
	lootTitle = MapUi.text(lootCard, "", 12, 6, WIDTH - 24, 24)
	lootTitle.TextTruncate = Enum.TextTruncate.AtEnd
	for index, rarity in LootAreas.Rarities do
		local x = (index - 1) * WIDTH / 4
		MapUi.text(lootCard, rarity.name:upper(), x, 36, WIDTH / 4, 15, rarity.color, Enum.TextXAlignment.Center)
		lootOdds[index] = MapUi.text(lootCard, "", x, 56, WIDTH / 4, 21, nil, Enum.TextXAlignment.Center)
	end
end

-- width: how wide the panel is, in the units of the HUD. A compact panel is for phones, where the touch buttons start
-- right below it: the map itself is then the button, and the exit card moves beside it, `drop` units down.
function Minimap.resize(width: number, showKey: boolean, compact: boolean, drop: number)
	local scale = width / WIDTH
	scaler.Scale = scale
	keyBox.Visible = showKey
	openButton.Visible = not compact
	lootCard.Position = UDim2.fromOffset(0, if compact then 468 else 634) -- takes the button's place on a phone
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

-- Highlighted areas where loot is likely, each with its chances of rarity.
function Minimap.setLoot(list: { Types.MapLoot })
	for _, entry in areas do
		entry.zone:Destroy()
		entry.bar:Destroy()
	end
	table.clear(areas)
	for _, loot in list do
		local zone = MapUi.zone(view, 0, 0, LootAreas.color(loot.odds), 3)
		zone.Name = "LootArea"
		zone.BackgroundTransparency = LootAreas.transparency(loot.count)
		local bar = LootAreas.bar(view, 0, 0, 64, 9, loot.odds)
		bar.ZIndex = 6
		table.insert(areas, { zone = zone, bar = bar, loot = loot })
	end
end

-- The area the player stands in, or else the nearest one.
local function showLoot(position: Vector3)
	local best: Types.MapLoot? = nil
	local bestAway = math.huge
	for _, entry in areas do
		local loot = entry.loot
		local away = Vector2.new(loot.position.X - position.X, loot.position.Z - position.Z).Magnitude - loot.radius
		if away < bestAway then
			best, bestAway = loot, away
		end
	end
	lootCard.Visible = best ~= nil
	if best then
		local where = if bestAway <= 0 then "HERE" else `{math.ceil(bestAway / Game.StudsPerMeter)} m`
		lootTitle.Text = `LOOT · {MapIntel.title(best.name):upper()} · {where}`
		for index, label in lootOdds do
			label.Text = LootAreas.percent(best.odds[index] or 0)
		end
	end
end

local function showMates(position: Vector3, scale: number)
	local squad = State.squadmates()
	for index, mate in squad do
		local icon = mates[index]
		if not icon then
			icon = MapUi.icon(view, "you", 0, 0, 26, Tactical.Green)
			icon.Name = "Mate"
			icon.AnchorPoint = Vector2.new(0.5, 0.5)
			icon.ZIndex = 9
			mates[index] = icon
		end
		-- Held at the rim, so a far mate still shows the way.
		local x, y = (mate.position.X - position.X) * scale, (mate.position.Z - position.Z) * scale
		local rim = VIEW / 2 - 16
		local far = math.max(math.abs(x), math.abs(y))
		if far > rim then
			x, y = x * rim / far, y * rim / far
		end
		icon.Position = UDim2.fromOffset(VIEW / 2 + x, VIEW / 2 + y)
		icon.Rotation = math.deg(math.atan2(mate.look.X, -mate.look.Z))
		MapUi.tint(icon, Mates.color(Players:GetPlayerByUserId(mate.userId)))
		icon.Visible = true
	end
	for index = #squad + 1, #mates do
		mates[index].Visible = false
	end
end

-- The circle around the player that noise reaches, to the scale of the map. A shot carries further than the minimap
-- shows: the ring then stays at the rim.
local function showNoise(scale: number)
	local radius = if noise > 0 then math.clamp(noise * Game.StudsPerMeter * scale, 16, VIEW / 2 - 4) else 0
	reach += (radius - reach) * 0.25
	ring.Visible = reach > 3
	ring.Size = UDim2.fromOffset(reach * 2, reach * 2)
	local color = if noise <= Noise.SearchQuiet then Tactical.Green elseif noise < Noise.Sprint then Tactical.Orange else Tactical.Red
	if noise > 0 then -- while it shrinks it keeps the colour it had
		ring.BackgroundColor3 = color
		ringEdge.Color = color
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
	for _, entry in areas do
		local loot = entry.loot
		local x = VIEW / 2 + (loot.position.X - position.X) * scale
		local y = VIEW / 2 + (loot.position.Z - position.Z) * scale
		entry.zone.Position = UDim2.fromOffset(x, y)
		entry.zone.Size = UDim2.fromOffset(loot.radius * 2 * scale, loot.radius * 2 * scale)
		entry.bar.Position = UDim2.fromOffset(x - 32, y - 4)
	end
	showNoise(scale)
	showLoot(position)
	showMates(position, scale)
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
