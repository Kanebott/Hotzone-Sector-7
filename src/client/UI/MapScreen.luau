--!strict
-- The full-screen map of the running raid: loot points, lairs, high radiation, ways out and a marker of your own.
-- Laid out in the pixels of the 1672 x 941 design and scaled to the screen.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Blocks = require(ReplicatedStorage.Shared.Config.Blocks)
local Danger = require(ReplicatedStorage.Shared.Config.Danger)
local Extraction = require(ReplicatedStorage.Shared.Config.Extraction)
local Tutorial = require(ReplicatedStorage.Shared.Config.Tutorial)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local MapPictures = require(ReplicatedStorage.Shared.Config.MapPictures)
local Zones = require(ReplicatedStorage.Shared.Config.Zones)
local MapIntel = require(ReplicatedStorage.Shared.Logic.MapIntel)
local Loot = require(ReplicatedStorage.Shared.Logic.Loot)
local Squads = require(ReplicatedStorage.Shared.Config.Squads)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Mates = require("../Controllers/Mates")
local Components = require("./Components")
local LootAreas = require("./LootAreas")
local MapUi = require("./MapUi")
local Tactical = require("./TacticalTheme")

local WIDTH, HEIGHT = 1672, 941
local VIEW_W, VIEW_H = 1264, 827
local ANGLED = VIEW_H / MapPictures.Camera.height -- the angled picture fills the view from top to bottom
local ABOVE = VIEW_H / 1200 -- pixels per stud of the view from straight above
local DASHES = 40
local STREET = 3 -- the height of a marker set on open ground
local LIFT = 30 -- pixels the diamond of a marked place stands above its sign

local HOSTILES: { [string]: string } = {
	Green = "Blind Ones, Moths, Criers",
	Yellow = "Blind Ones, Burrowers, Rippers, Still Ones, Moths, Snatchers, Criers",
	Red = "Burrowers, Rippers, Pack Hunters, Still Ones, Moths, Snatchers, Brutes",
}
type Kind = "loot" | "danger" | "rad" | "exit"
-- "point" is a free spot of the map that the player clicked.
type Picked = { kind: Kind | "point", name: string, position: Vector3, area: Types.MapArea?, count: number?, odds: { number }? }

local MapScreen = {}

local gui: ScreenGui
local root: Frame
local scaler: UIScale
local view: Frame
local backdrop: ImageLabel
local underneath: ImageLabel
local layers: { [string]: Frame } = {}
local shown: { [string]: boolean } = { loot = true, danger = true, rad = true, exit = true }
local labels: { TextLabel } = {}
local holders: { UIScale } = {}
local you: Frame
local youIcon: GuiObject
local dashes: { Frame } = {}
local waypointFrame: Frame
local titleName: TextLabel
local titleThreat: TextLabel
local details: Frame
local timeLeft: TextLabel
local openExits: TextLabel
local scaleBar: Frame
local scaleText: TextLabel
local selected: Picked?
local waypoint: Vector3?
local lift = 0
local legendBox: Frame
local titleBox: Frame
local mates: { GuiObject } = {}
local angled = false
local drawn: any -- the intel on screen
local drawnBelow = false
local markerScale = 1

-- Set by the player on this screen; the minimap shows it too. While the marked place is on the other side of the street,
-- in the tunnels or above them, this is the stairs that lead there.
function MapScreen.waypoint(): Vector3?
	local body, match = State.root(), State.match
	if not waypoint or not body or not match then
		return waypoint
	end
	return MapIntel.way(match.entrances, body.Position, waypoint)
end

function MapScreen.clearWaypoint()
	waypoint = nil
end

function MapScreen.isOpen(): boolean
	return if gui then gui.Enabled else false
end

local function below(): boolean
	local body = State.root()
	return body ~= nil and body.Position.Y < MapPictures.UnderBelow
end

local function sameLevel(position: Vector3): boolean
	return MapIntel.isUnder(position) == below()
end

-- What a name on the map gets when the place is not on the player's own level.
local function levelNote(position: Vector3): string
	return if sameLevel(position) then "" elseif below() then " · UP" else " · TUNNELS"
end

-- A point of the world in the pixels of the map view.
local function toView(position: Vector3): (number, number)
	if angled then
		local u, v = MapIntel.project(MapPictures.Camera, position)
		return (VIEW_W - MapPictures.Camera.width * ANGLED) / 2 + u * ANGLED, v * ANGLED
	end
	return VIEW_W / 2 + position.X * ABOVE, VIEW_H / 2 + position.Z * ABOVE
end

-- Width and height on screen of a flat area around a point.
local function spanOf(position: Vector3, width: number, depth: number): (number, number)
	local left = toView(position - Vector3.new(width / 2, 0, 0))
	local right = toView(position + Vector3.new(width / 2, 0, 0))
	local _, near = toView(position + Vector3.new(0, 0, depth / 2))
	local _, far = toView(position - Vector3.new(0, 0, depth / 2))
	return math.abs(right - left), math.abs(near - far)
end

-- The reverse of toView, at height y.
local function toWorld(x: number, y: number, height: number): Vector3
	local at: Vector3
	if angled then
		local u = (x - (VIEW_W - MapPictures.Camera.width * ANGLED) / 2) / ANGLED
		at = MapIntel.unproject(MapPictures.Camera, u, y / ANGLED, height)
	else
		at = Vector3.new((x - VIEW_W / 2) / ABOVE, height, (y - VIEW_H / 2) / ABOVE)
	end
	local edge = MapPictures.Side / 2 -- nothing outside the block can be marked
	return Vector3.new(math.clamp(at.X, -edge, edge), height, math.clamp(at.Z, -edge, edge))
end

-- The radiation area a point lies in; red wins where areas overlap.
local function areaAt(position: Vector3): Types.MapArea?
	local match = State.match
	local intel = match and match.intel
	local best: Types.MapArea? = nil
	local areas: { Types.MapArea } = if intel then intel.areas else {}
	for _, area in areas do
		local away = area.cframe:PointToObjectSpace(position)
		if math.abs(away.X) <= area.size.X / 2 and math.abs(away.Z) <= area.size.Z / 2 then
			if not best or area.level == "Red" then
				best = area
			end
		end
	end
	return best
end

local function empty(parent: Instance)
	for _, child in parent:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

local function line(parent: Instance, y: number, text: string, value: string, color: Color3)
	MapUi.text(parent, text, 18, y, 130, 20)
	local right = MapUi.text(parent, value, 110, y, 216, 18, color, Enum.TextXAlignment.Right)
	right.TextTruncate = Enum.TextTruncate.AtEnd
end

local function levelOf(picked: Picked): Zones.Level
	return if picked.area then picked.area.level else "Green"
end

local showDetails: () -> ()

local function setMarker()
	local picked = selected
	if not picked then
		return
	end
	waypoint = if waypoint == picked.position then nil else picked.position
	lift = if picked.kind == "point" then 0 else LIFT
	showDetails()
end

showDetails = function()
	empty(details)
	local head = MapUi.frame(details, 0, 0, 344, 46, Tactical.Head, Tactical.Line)
	MapUi.text(head, "LOCATION", 16, 5, 300, 30)
	local picked = selected
	if not picked then
		MapUi.text(details, "Pick a point on the map", 18, 70, 308, 20, Tactical.Muted)
		return
	end
	local level = levelOf(picked)
	MapUi.text(details, MapIntel.title(picked.name):upper(), 18, 58, 308, 32).TextTruncate = Enum.TextTruncate.AtEnd
	local about = if picked.kind == "point"
		then "Your own marker. The line on the minimap leads to it."
		elseif picked.kind == "exit"
		then `Stay inside for {if State.guide then Tutorial.HoldSeconds else Extraction.HoldSeconds} seconds to get out.`
		elseif picked.kind == "danger" then "Mutants gather here in the radiation."
		elseif picked.kind == "rad" then "High radiation in this raid. Watch your mask filter."
		elseif sameLevel(picked.position) then "Containers in and around this place."
		elseif below() then "Containers up on the surface. A marker leads you to the nearest stairs first."
		else "Containers down in the tunnels. A marker leads you to the nearest stairs first."
	local note = MapUi.text(details, about, 18, 100, 308, 18, Tactical.Muted)
	note.TextWrapped = true
	note.Size = UDim2.fromOffset(308, 52)
	note.TextYAlignment = Enum.TextYAlignment.Top

	local high = level == "Red" or picked.kind == "danger"
	local match = State.match
	local block = match and Blocks.Pool[match.block]
	local threat = if high then "HIGH" elseif block then Danger.Levels[block.danger].name:upper() else "NORMAL"
	local color = if high then Tactical.Red else Tactical.Orange
	local box = MapUi.frame(details, 18, 162, 308, 38, if high then Tactical.RedBg else Tactical.Slot, color)
	MapUi.text(box, "THREAT", 14, 6, 100, 20, color)
	MapUi.text(box, threat, 90, 6, 204, 20, color, Enum.TextXAlignment.Right)

	line(details, 214, "Radiation", if level == "Red" then "HIGH · mask advised" else "Normal", if level == "Red" then Tactical.Orange else Tactical.Green)
	if picked.count then
		line(details, 240, "Containers", tostring(picked.count), Tactical.Text)
	end
	MapUi.text(details, "Hostiles", 18, 266, 130, 20)
	local hostiles = MapUi.text(details, HOSTILES[level], 18, 288, 308, 13, Tactical.Red)
	hostiles.TextWrapped = true -- two lines
	hostiles.Size = UDim2.fromOffset(308, 28)
	hostiles.TextYAlignment = Enum.TextYAlignment.Top

	if picked.kind ~= "exit" and picked.kind ~= "point" then
		MapUi.frame(details, 18, 316, 308, 2, Tactical.Line)
		MapUi.text(details, "LOOT ODDS", 18, 328, 200, 20, Tactical.Green)
		-- A loot area knows its own chances; other places go by their radiation and the danger of the map.
		local odds = picked.odds
		if not odds then
			local by = Loot.odds(level, if block then block.danger else 1)
			odds = { by.Common, by.Uncommon, by.Rare, by.Legendary }
		end
		local row = 0
		for index, rarity in LootAreas.Rarities do
			local weight = (odds :: { number })[index]
			if weight and weight > 0 then
				MapUi.frame(details, 18, 366 + row * 30, 8, 18, rarity.color)
				MapUi.text(details, rarity.name, 36, 362 + row * 30, 160, 19)
				MapUi.text(details, LootAreas.percent(weight), 200, 362 + row * 30, 126, 19, rarity.color, Enum.TextXAlignment.Right)
				row += 1
			end
		end
	end

	local button = MapUi.frame(details, 18, 556, 308, 46, Tactical.TabActive, Tactical.Bright)
	MapUi.text(button, if waypoint == picked.position then "REMOVE MARKER" else "SET MARKER", 0, 9, 308, 22, nil, Enum.TextXAlignment.Center)
	MapUi.button(button, "SetMarker", setMarker)
end

-- aside: pixels beside its place, where another marker already stands.
local function addMarker(
	picked: Picked,
	icon: MapUi.Icon,
	color: Color3,
	fill: Color3,
	label: string?,
	aside: number?
)
	local holder = MapUi.marker(layers[picked.kind :: Kind], icon, 36, color, fill, 6)
	holder.Name = picked.kind
	local x, y = toView(picked.position)
	holder.Position = UDim2.fromOffset(x + (aside or 0) * markerScale, y)
	local grow = Instance.new("UIScale")
	grow.Scale = markerScale
	grow.Parent = holder
	table.insert(holders, grow)
	if label then
		local wide = 9 * #label + 16
		local back = MapUi.frame(holder, -wide / 2, 21, wide, 22, Tactical.Bg)
		back.BackgroundTransparency = 0.14
		local text = MapUi.text(back, label, 0, 1, wide, 16, nil, Enum.TextXAlignment.Center)
		table.insert(labels, text)
		back.Visible = markerScale <= 1.2 or picked.kind == "exit"
	end
	local hit = MapUi.frame(holder, -24, -24, 48, 48)
	MapUi.button(hit, `Pick{picked.kind}`, function()
		selected = picked
		showDetails()
	end)
end

local function addZone(layer: Kind, position: Vector3, width: number, depth: number, color: Color3)
	local x, y = toView(position)
	local w, h = spanOf(position, width, depth)
	local zone = MapUi.zone(layers[layer], w, h, color, 3)
	zone.Position = UDim2.fromOffset(x, y)
end

-- A highlighted area where loot is likely, with its chances of rarity. No crate: the loot is somewhere in there.
local function addLoot(picked: Picked, radius: number, label: string?, lift: number)
	local odds = picked.odds :: { number }
	local color = LootAreas.color(odds)
	local x, y = toView(picked.position)
	local w, h = spanOf(picked.position, radius * 2, radius * 2)
	local zone = MapUi.zone(layers.loot, w, h, color, 3)
	zone.Name = "LootArea"
	zone.Position = UDim2.fromOffset(x, y)
	zone.BackgroundTransparency = LootAreas.transparency(picked.count or 1)

	local holder = MapUi.frame(layers.loot, x, y - lift * markerScale, 0, 0)
	holder.Name = "loot"
	holder.ZIndex = 6
	local grow = Instance.new("UIScale")
	grow.Scale = markerScale
	grow.Parent = holder
	table.insert(holders, grow)
	LootAreas.bar(holder, 0, 0, 78, 10, odds)
	local good = `RARE {LootAreas.percent(odds[3])} · LEG {LootAreas.percent(odds[4])}`
	local wide = math.max(9 * #(label or "") + 16, 140)
	local back = MapUi.frame(holder, -wide / 2, 9, wide, if label then 40 else 21, Tactical.Bg)
	back.BackgroundTransparency = 0.14
	if label then
		table.insert(labels, MapUi.text(back, label, 0, 1, wide, 16, nil, Enum.TextXAlignment.Center))
	end
	table.insert(labels, MapUi.text(back, good, 0, if label then 20 else 1, wide, 14, color, Enum.TextXAlignment.Center))
	back.Visible = markerScale <= 1.2
	local hit = MapUi.frame(holder, -39, -20, 78, 40)
	MapUi.button(hit, "Pickloot", function()
		selected = picked
		showDetails()
	end)
end

-- Everything that stays put during a raid: picture and markers.
local function draw()
	local match = State.match
	local intel = match and match.intel
	local block = match and match.block
	local under = below()
	local ids = if block then MapPictures.Blocks[block] else nil
	angled = not under and ids ~= nil and ids.full > 0

	backdrop.Visible = ids ~= nil
	underneath.Visible = false
	if ids then
		if angled then
			local camera = MapPictures.Camera
			backdrop.Image = `rbxassetid://{ids.full}`
			backdrop.Position = UDim2.fromOffset((VIEW_W - camera.width * ANGLED) / 2, 0)
			backdrop.Size = UDim2.fromOffset(camera.width * ANGLED, camera.height * ANGLED)
			backdrop.ImageColor3 = Color3.new(1, 1, 1)
		else
			local side = MapPictures.Side * ABOVE
			local at = UDim2.fromOffset((VIEW_W - side) / 2, (VIEW_H - side) / 2)
			local gray = ids.gray > 0
			backdrop.Image = `rbxassetid://{if gray then ids.gray else ids.top}`
			backdrop.Position, backdrop.Size = at, UDim2.fromOffset(side, side)
			local tint = if under then 0.25 elseif gray then 1 else 0.6
			backdrop.ImageColor3 = Color3.new(tint, tint, tint)
			if under then
				underneath.Visible = true
				underneath.Image = `rbxassetid://{if ids.underGray > 0 then ids.underGray else ids.under}`
				underneath.Position, underneath.Size = at, UDim2.fromOffset(side, side)
			end
		end
	end

	for _, layer in layers do
		empty(layer)
	end
	table.clear(labels)
	table.clear(holders)
	local config = block and Blocks.Pool[block]
	titleName.Text = if config then config.name:upper() else "UNKNOWN SECTOR"
	titleThreat.Text = if config then `SECTOR 7 · THREAT: {Danger.Levels[config.danger].name:upper()}` else "SECTOR 7"

	local areas: { Types.MapArea } = if intel then intel.areas else {}
	-- A red place carries one name: the count of its containers joins the name of its radiation marker.
	local counts: { [number]: Types.MapLoot } = {}
	local spots: { Types.MapLoot } = if intel then intel.loot else {}
	for _, loot in spots do
		if loot.area then
			counts[loot.area] = loot
		end
	end
	for index, area in areas do
		if area.level == "Red" then
			local position = area.cframe.Position
			local here = counts[index]
			-- Loot stands exactly where it is, so this sign makes room when both fall on one spot.
			local aside = 0
			if here then
				local x, y = toView(position)
				local lootX, lootY = toView(here.position)
				if math.abs(lootX - x) < 40 and math.abs(lootY - y) < 40 then
					aside = lootX + 40 - x
				end
			end
			addZone("rad", position, area.size.X, area.size.Z, Tactical.Orange)
			addMarker(
				{ kind = "rad", name = area.name, position = position, area = area },
				"rad",
				Tactical.Orange,
				Tactical.Bg,
				if here
					then `{MapIntel.title(area.name):upper()} · {here.count}{levelNote(here.position)}`
					else MapIntel.title(area.name):upper(),
				aside
			)
		end
	end
	if intel then
		for _, lair in intel.danger do
			addZone("danger", lair.position, 70, 70, Tactical.Red)
			local area = areaAt(lair.position)
			addMarker(
				{ kind = "danger", name = "Lair", position = lair.position, area = area },
				"danger",
				Tactical.Red,
				Tactical.RedBg,
				nil,
				if area and area.level == "Red" then -40 else 0
			)
		end
		for _, loot in intel.loot do
			local area = if loot.area then areas[loot.area] else nil
			-- A place that is already named by its radiation marker shows only its chances, above it.
			local red = area ~= nil and area.level == "Red"
			local label = if red then nil else `{MapIntel.title(loot.name):upper()} · {loot.count}{levelNote(loot.position)}`
			addLoot(
				{ kind = "loot", name = loot.name, position = loot.position, area = area, count = loot.count, odds = loot.odds },
				loot.radius,
				label,
				if red then 46 else 0 -- above the radiation marker and its name
			)
		end
	end
	-- The picture shows the street, so an exit under it is marked at the door that leads down.
	local root = State.root()
	local street = if root then Vector3.new(root.Position.X, 0, root.Position.Z) else Vector3.zero
	local exits: { Types.ExitSign } = if match then MapIntel.guide(match.extractions, match.entrances, street) else {}
	for _, exit in exits do
		local kind: string = (Extraction.Kinds :: any)[exit.kind] or exit.kind
		addZone("exit", exit.position, 50, 50, Tactical.Green)
		addMarker(
			{ kind = "exit", name = `Exit: {kind}`, position = exit.position, area = areaAt(exit.position) },
			"exit",
			Tactical.Green,
			Tactical.GreenBg,
			`EXTRACT · {kind:upper()}`
		)
	end
	openExits.Text = tostring(#exits)

	local metres = 50
	local span = spanOf(Vector3.zero, metres * Game.StudsPerMeter, 1)
	scaleBar.Size = UDim2.fromOffset(span, 4)
	scaleBar.Position = UDim2.fromOffset(VIEW_W - 24 - span, VIEW_H - 24)
	scaleText.Position = UDim2.fromOffset(VIEW_W - 124, VIEW_H - 52)
	drawn, drawnBelow = intel, under
	showDetails()
end

-- A click on the map itself, not on a sign: the marker goes to that very spot.
local function markAt(screen: Vector2)
	local size = view.AbsoluteSize
	if size.X <= 0 or size.Y <= 0 then
		return
	end
	local x = (screen.X - view.AbsolutePosition.X) / size.X * VIEW_W
	local y = (screen.Y - view.AbsolutePosition.Y) / size.Y * VIEW_H
	-- The legend and the title lie on the map; a click on them marks nothing.
	for _, box in { legendBox, titleBox } do
		local at, span = box.Position, box.Size
		if x >= at.X.Offset and x <= at.X.Offset + span.X.Offset and y >= at.Y.Offset and y <= at.Y.Offset + span.Y.Offset then
			return
		end
	end
	local body = State.root()
	-- The picture shows the player's own level: the street, or the tunnels.
	local position = toWorld(x, y, if body and below() then body.Position.Y else STREET)
	selected = { kind = "point", name = "Marker", position = position, area = areaAt(position) }
	waypoint, lift = position, 0
	showDetails()
	MapScreen.update()
end

local function fit()
	local size = gui.AbsoluteSize
	local scale = math.max(math.min(size.X / WIDTH, size.Y / HEIGHT), 0.1)
	scaler.Scale = scale
	-- On a phone the design is small: markers grow and only the ways out keep their names.
	markerScale = math.clamp(0.75 / scale, 1, 1.8)
	for _, grow in holders do
		grow.Scale = markerScale
	end
end

function MapScreen.close()
	if gui then
		gui.Enabled = false
	end
end

function MapScreen.open()
	if not State.run then
		return
	end
	gui.Enabled = true
	fit()
	draw()
	MapScreen.update()
end

function MapScreen.toggle()
	if MapScreen.isOpen() then
		MapScreen.close()
	else
		MapScreen.open()
	end
end

local function legend()
	local box = MapUi.frame(view, 16, 28, 232, 344, Tactical.Panel, Tactical.Line)
	box.ZIndex = 20
	legendBox = box
	local head = MapUi.frame(box, 0, 0, 232, 46, Tactical.Head, Tactical.Line)
	MapUi.text(head, "LEGEND", 16, 5, 200, 30)
	local rows: { { icon: MapUi.Icon, name: string, color: Color3, kind: Kind? } } = {
		{ icon = "loot", name = "LOOT AREA", color = Tactical.Text, kind = "loot" },
		{ icon = "danger", name = "DANGER", color = Tactical.Red, kind = "danger" },
		{ icon = "rad", name = "HIGH RADIATION", color = Tactical.Orange, kind = "rad" },
		{ icon = "exit", name = "EXTRACTION", color = Tactical.Green, kind = "exit" },
		{ icon = "you", name = "YOU", color = Color3.new(1, 1, 1) },
		{ icon = "you", name = "SQUAD", color = Squads.Colors[1] },
	}
	for index, row in rows do
		local y = 56 + (index - 1) * 34
		MapUi.icon(box, row.icon, 14, y, 24, row.color)
		MapUi.text(box, row.name, 48, y + 1, 150, 18)
		local kind = row.kind
		if kind then
			local tick = MapUi.frame(box, 204, y + 5, 16, 16, Tactical.Slot, Tactical.Bright)
			local on = MapUi.frame(tick, 4, 4, 8, 8, row.color)
			local hit = MapUi.frame(box, 0, y - 4, 232, 34)
			MapUi.button(hit, `Show{kind}`, function()
				shown[kind] = not shown[kind]
				on.Visible = shown[kind]
				layers[kind].Visible = shown[kind]
			end)
		elseif row.name == "SQUAD" then
			-- Every mate has a colour of their own.
			for extra = 2, #Squads.Colors do
				MapUi.icon(box, row.icon, 104 + extra * 22, y, 24, Squads.Colors[extra])
			end
		end
	end
	for index, rarity in LootAreas.Rarities do
		local x, y = 14 + ((index - 1) % 2) * 100, 268 + math.floor((index - 1) / 2) * 30
		MapUi.frame(box, x, y + 3, 10, 16, rarity.color)
		MapUi.text(box, rarity.name, x + 16, y, 90, 16)
	end
end

local function showMates()
	local squad = State.squadmates()
	for index, mate in squad do
		local icon = mates[index]
		if not icon then
			icon = MapUi.icon(view, "you", 0, 0, 34, Tactical.Green)
			icon.Name = "Mate"
			icon.AnchorPoint = Vector2.new(0.5, 0.5)
			icon.ZIndex = 10
			mates[index] = icon
		end
		local x, y = toView(mate.position)
		local ax, ay = toView(mate.position + mate.look * 10)
		icon.Position = UDim2.fromOffset(x, y)
		icon.Rotation = math.deg(math.atan2(ax - x, y - ay))
		MapUi.tint(icon, Mates.color(Players:GetPlayerByUserId(mate.userId)))
		icon.Visible = true
	end
	for index = #squad + 1, #mates do
		mates[index].Visible = false
	end
end

function MapScreen.start()
	gui = Instance.new("ScreenGui")
	gui.Name = "HotzoneMap"
	gui.DisplayOrder = 6
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
	gui.Enabled = false
	gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")

	-- Behind everything, so nothing of the game shows through and no click reaches it.
	local shade = Instance.new("TextButton")
	shade.Name = "Shade"
	shade.Text = ""
	shade.AutoButtonColor = false
	shade.Selectable = false
	shade.BackgroundColor3 = Tactical.Bg
	shade.BorderSizePixel = 0
	shade.Position = UDim2.fromScale(-0.5, -0.5)
	shade.Size = UDim2.fromScale(2, 2)
	shade.Parent = gui

	root = MapUi.frame(gui, 0, 0, WIDTH, HEIGHT)
	root.AnchorPoint = Vector2.new(0.5, 0.5)
	root.Position = UDim2.fromScale(0.5, 0.5)
	root.ZIndex = 2
	scaler = Instance.new("UIScale")
	scaler.Parent = root

	-- The menu owns the tab bar. Without it, a plain heading.
	local menu = script.Parent:FindFirstChild("Menu")
	local tabs = menu and menu:FindFirstChild("TabBar")
	if tabs then
		(require(tabs :: ModuleScript) :: any).mount(root, "MAP")
	else
		local head = MapUi.frame(root, 24, 14, 232, 50, Tactical.TabActive, Tactical.Bright)
		MapUi.text(head, "MAP", 0, 8, 232, 28, nil, Enum.TextXAlignment.Center)
	end

	view = MapUi.frame(root, 24, 90, VIEW_W, VIEW_H, Tactical.Slot, Tactical.Line)
	view.Name = "MapView"
	view.ClipsDescendants = true
	backdrop = Instance.new("ImageLabel")
	backdrop.BackgroundTransparency = 1
	backdrop.Parent = view
	underneath = Instance.new("ImageLabel")
	underneath.BackgroundTransparency = 1
	underneath.ZIndex = 1
	underneath.Parent = view
	for i = 1, 7 do
		local down = MapUi.frame(view, i * VIEW_W / 8, 0, 1, VIEW_H, Tactical.Text)
		down.BackgroundTransparency = 0.91
		down.ZIndex = 2
	end
	for i = 1, 6 do
		local across = MapUi.frame(view, 0, i * VIEW_H / 7, VIEW_W, 1, Tactical.Text)
		across.BackgroundTransparency = 0.91
		across.ZIndex = 2
	end
	for i, letter in { "A", "B", "C", "D", "E", "F", "G", "H" } do
		MapUi.text(view, letter, (i - 1) * VIEW_W / 8 + 70, 4, 24, 16, Tactical.Muted).ZIndex = 2
	end
	for i = 1, 7 do
		MapUi.text(view, tostring(i), 8, (i - 1) * VIEW_H / 7 + 48, 16, 16, Tactical.Muted).ZIndex = 2
	end

	-- Under the signs: a click that hits none of them marks the spot.
	local ground = MapUi.frame(view, 0, 0, VIEW_W, VIEW_H)
	ground.ZIndex = 2
	local click = Instance.new("TextButton")
	click.Name = "MapGround"
	click.Text = ""
	click.AutoButtonColor = false
	click.Selectable = false
	click.BackgroundTransparency = 1
	click.Size = UDim2.fromScale(1, 1)
	click.Activated:Connect(function(input: InputObject)
		markAt(Vector2.new(input.Position.X, input.Position.Y))
	end)
	click.Parent = ground

	-- Zones and markers, one layer for each kind so the legend can switch it off.
	for index, kind in { "rad", "danger", "loot", "exit" } :: { Kind } do
		local layer = MapUi.frame(view, 0, 0, VIEW_W, VIEW_H)
		layer.Name = `Layer_{kind}`
		layer.ZIndex = 2 + index
		layers[kind] = layer
	end

	for i = 1, DASHES do
		local dash = MapUi.frame(view, 0, 0, 12, 3, Tactical.Green)
		dash.AnchorPoint = Vector2.new(0.5, 0.5)
		dash.ZIndex = 8
		dash.Visible = false
		dashes[i] = dash
	end
	waypointFrame = MapUi.frame(view, 0, 0, 22, 22, Tactical.Hazard, Tactical.Text)
	waypointFrame.Name = "Waypoint"
	waypointFrame.AnchorPoint = Vector2.new(0.5, 0.5)
	waypointFrame.Rotation = 45
	waypointFrame.ZIndex = 9
	waypointFrame.Visible = false

	you = MapUi.frame(view, 0, 0, 0, 0)
	you.ZIndex = 10
	youIcon = MapUi.icon(you, "you", 0, 0, 40, Color3.new(1, 1, 1))
	youIcon.AnchorPoint = Vector2.new(0.5, 0.5)
	youIcon.Position = UDim2.fromOffset(0, 0)
	MapUi.text(you, "YOU", -30, 20, 60, 16, Color3.new(1, 1, 1), Enum.TextXAlignment.Center)

	legend()
	local title = MapUi.frame(view, 434, 26, 396, 58, Tactical.Panel, Tactical.Bright)
	title.ZIndex = 20
	titleBox = title
	titleName = MapUi.text(title, "", 0, 2, 396, 30, nil, Enum.TextXAlignment.Center)
	titleThreat = MapUi.text(title, "", 0, 34, 396, 16, Tactical.Orange, Enum.TextXAlignment.Center)
	scaleBar = MapUi.frame(view, 0, 0, 100, 4, Tactical.Text)
	scaleBar.ZIndex = 20
	scaleText = MapUi.text(view, "50 m", 0, 0, 100, 18, nil, Enum.TextXAlignment.Right)
	scaleText.ZIndex = 20

	details = MapUi.frame(root, 1304, 90, 344, 620, Tactical.Panel, Tactical.Line)
	details.Name = "Details"
	local raid = MapUi.frame(root, 1304, 720, 344, 121, Tactical.Panel, Tactical.Line)
	local raidHead = MapUi.frame(raid, 0, 0, 344, 46, Tactical.Head, Tactical.Line)
	MapUi.text(raidHead, "RAID", 16, 5, 200, 30)
	MapUi.text(raid, "Time left", 18, 54, 160, 20, Tactical.Muted)
	timeLeft = MapUi.text(raid, "--:--", 150, 50, 176, 26, Tactical.Red, Enum.TextXAlignment.Right)
	MapUi.text(raid, "Open exits", 18, 86, 160, 20, Tactical.Muted)
	openExits = MapUi.text(raid, "0", 150, 86, 176, 20, Tactical.Green, Enum.TextXAlignment.Right)
	-- The tab bar has its own X: without the bar this is the way to close the map.
	if not tabs then
		local close = MapUi.frame(root, 1304, 851, 344, 66, Tactical.RedBg, Tactical.Red)
		local closeText = MapUi.text(close, "✕  CLOSE   [M]", 0, 16, 344, 28, Tactical.Red, Enum.TextXAlignment.Center)
		MapUi.button(close, "CloseMap", MapScreen.close)
		local function keys()
			closeText.Text = if UserInputService.KeyboardEnabled and not Components.usingGamepad() then "✕  CLOSE   [M]" else "✕  CLOSE"
		end
		keys()
		UserInputService.LastInputTypeChanged:Connect(keys)
	end

	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	State.changed("match", function()
		local match = State.match
		if MapScreen.isOpen() and (not match or match.intel ~= drawn) then
			draw()
		end
	end)
	State.changed("run", function(run: Types.RunView?)
		if not run then
			MapScreen.close()
			waypoint, selected = nil, nil
		end
	end)
end

-- A new block: what was picked and marked belongs to the old one.
function MapScreen.newBlock()
	waypoint, selected = nil, nil
end

function MapScreen.update()
	if not MapScreen.isOpen() then
		return
	end
	if below() ~= drawnBelow then
		draw()
	end
	local match = State.match
	timeLeft.Text = if match and match.endsAt
		then Components.clock(match.endsAt - workspace:GetServerTimeNow())
		else "--:--"

	local body = State.root()
	local marked = MapScreen.waypoint()
	local target: Vector3? = nil
	if body then
		local x, y = toView(body.Position)
		you.Position = UDim2.fromOffset(x, y)
		local ax, ay = toView(body.Position + body.CFrame.LookVector * 10)
		youIcon.Rotation = math.deg(math.atan2(ax - x, y - ay))
		if not marked and match then
			local best = math.huge
			for _, exit in MapIntel.guide(match.extractions, match.entrances, body.Position) do
				local distance = (exit.position - body.Position).Magnitude
				if distance < best then
					target, best = exit.position, distance
				end
			end
		end
	end
	you.Visible = body ~= nil
	showMates()
	waypointFrame.Visible = marked ~= nil
	if marked then
		local x, y = toView(marked)
		waypointFrame.Position = UDim2.fromOffset(x, y - lift)
	end

	-- The dashed line to the nearest way out. To your own marker only the minimap draws a line.
	local count, fromX, fromY, stepX, stepY, turn = 0, 0, 0, 0, 0, 0
	if body and target then
		fromX, fromY = toView(body.Position)
		local toX, toY = toView(target)
		local length = math.sqrt((toX - fromX) ^ 2 + (toY - fromY) ^ 2)
		count = math.min(DASHES, math.floor(length / 24))
		if count > 0 then
			stepX, stepY = (toX - fromX) / (count + 1), (toY - fromY) / (count + 1)
			turn = math.deg(math.atan2(toY - fromY, toX - fromX))
		end
	end
	for index, dash in dashes do
		dash.Visible = index <= count
		if dash.Visible then
			dash.Position = UDim2.fromOffset(fromX + stepX * index, fromY + stepY * index)
			dash.Rotation = turn
		end
	end
end

return MapScreen
