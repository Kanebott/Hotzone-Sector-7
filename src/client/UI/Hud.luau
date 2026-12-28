--!strict
-- In-run display: body state, Geiger dial, minimap, timer, extraction, channel bar and quick actions.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Extraction = require(ReplicatedStorage.Shared.Config.Extraction)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Zones = require(ReplicatedStorage.Shared.Config.Zones)
local Types = require(ReplicatedStorage.Shared.Types)
local Input = require("../Controllers/Input")
local State = require("../Controllers/State")
local Components = require("./Components")
local Theme = require("./Theme")

local MAP = 96
local MAP_STUDS = Zones.PingRange * Game.StudsPerMeter -- from the centre to the rim
local DIAL = 72
local QUICK_SLOTS = 4
local QUICK_ORDER: { [string]: number } = { radaway = 1, medicine = 2, filter = 3 }

local Hud = {}

local root: Frame
local gui: ScreenGui
local healthBar: Components.Bar
local radBar: Components.Bar
local zoneLabel: TextLabel
local maskLabel: TextLabel
local weightLabel: TextLabel
local warning: TextLabel
local needle: Frame
local map: CanvasGroup
local arrow: TextLabel
local timer: TextLabel
local extractions: TextLabel
local countdown: TextLabel
local channelBar: Components.Bar
local quick: Frame
local touchPad: Frame
local hint: TextLabel

local dots: { Frame } = {}
local zoneFrames: { { frame: Frame, zone: Types.PingZone } } = {}
local zonesUntil = 0
local channelStarted = 0
local needleAngle = 180

local function buildStatus(toggleInventory: () -> ())
	local body = Components.panel(root, UDim2.fromOffset(196, 112), UDim2.fromOffset(8, 4))
	healthBar = Components.bar(body, UDim2.new(1, -16, 0, 20), UDim2.fromOffset(8, 8), Theme.Red)
	radBar = Components.bar(body, UDim2.new(1, -16, 0, 22), UDim2.fromOffset(8, 34), Theme.Green)
	for _, at in { Zones.BlurAt, Zones.SickAt, Zones.LethalAt } do
		local tick = Components.frame(radBar.root, UDim2.new(0, 2, 1, 0), UDim2.new(at / 100, -2, 0, 0))
		tick.BackgroundTransparency = 0.2
		tick.BackgroundColor3 = Theme.Text
		tick.BorderSizePixel = 0
		tick.ZIndex = 2
	end
	zoneLabel = Components.label(body, "", UDim2.fromOffset(100, 18), UDim2.fromOffset(8, 62), 13)
	zoneLabel.TextXAlignment = Enum.TextXAlignment.Left
	maskLabel = Components.label(body, "", UDim2.fromOffset(80, 18), UDim2.fromOffset(108, 62), 13)
	maskLabel.TextXAlignment = Enum.TextXAlignment.Right
	weightLabel = Components.label(body, "", UDim2.new(1, -16, 0, 18), UDim2.fromOffset(8, 84), 13)
	warning = Components.label(root, "⚠ OVERWEIGHT: slowed", UDim2.fromOffset(196, 18), UDim2.fromOffset(8, 122), 13)
	warning.TextColor3 = Theme.Yellow
	warning.Visible = false

	-- The status panel also opens the bag, for mouse users.
	local open = Instance.new("TextButton")
	open.BackgroundTransparency = 1
	open.Text = ""
	open.Selectable = false
	open.Size = UDim2.fromScale(1, 1)
	open.Parent = body
	open.Activated:Connect(toggleInventory)
end

local function buildInstruments()
	local holder = Components.frame(root, UDim2.fromOffset(MAP, MAP), UDim2.new(1, -MAP - 8, 0, 4))
	map = Instance.new("CanvasGroup")
	map.Size = UDim2.fromScale(1, 1)
	map.BackgroundColor3 = Theme.Well
	map.BackgroundTransparency = 0.15
	Components.corner(map, MAP / 2)
	map.Parent = holder
	local rim = Components.frame(holder, UDim2.fromScale(1, 1))
	Components.corner(rim, MAP / 2)
	Components.stroke(rim, 3, Theme.Trim)
	arrow = Components.label(holder, "▲", UDim2.fromOffset(20, 20), UDim2.fromScale(0.5, 0.5), 16)
	arrow.AnchorPoint = Vector2.new(0.5, 0.5)
	arrow.ZIndex = 3

	local dial = Components.box(root, UDim2.fromOffset(DIAL, DIAL), UDim2.new(1, -MAP - DIAL - 16, 0, 4), Theme.PanelBottom, DIAL / 2)
	Components.stroke(dial, 3, Theme.Trim)
	Components.label(dial, "☢", UDim2.fromScale(1, 0.4), UDim2.fromScale(0, 0.55), 18).TextColor3 = Theme.Yellow
	needle = Components.frame(dial, UDim2.fromScale(1, 1))
	local tip = Components.box(needle, UDim2.new(0, 4, 0.42, 0), UDim2.new(0.5, -2, 0.08, 0), Theme.Red, 2)
	Components.stroke(tip, 1)
	Components.box(dial, UDim2.fromOffset(8, 8), UDim2.new(0.5, -4, 0.5, -4), Theme.Text, 4)
end

local function buildCentre()
	local pill = Components.box(root, UDim2.fromOffset(96, 28), UDim2.new(0.5, -48, 0, 4), Theme.PanelBottom, 8)
	Components.stroke(pill, 2, Theme.Trim)
	timer = Components.label(pill, "", UDim2.fromScale(1, 1), nil, 18)
	timer.Font = Theme.Title
	extractions = Components.label(root, "", UDim2.fromOffset(200, 54), UDim2.new(0.5, -100, 0, 36), 13)
	extractions.TextYAlignment = Enum.TextYAlignment.Top

	countdown = Components.label(root, "", UDim2.fromOffset(400, 44), UDim2.new(0.5, -200, 0, 98), 34)
	countdown.Font = Theme.Title
	countdown.TextColor3 = Theme.Green
	countdown.Visible = false

	channelBar = Components.bar(root, UDim2.fromOffset(240, 24), UDim2.new(0.5, -120, 1, -92), Theme.Yellow)
	channelBar.root.Visible = false

	quick = Components.frame(root, UDim2.fromOffset(QUICK_SLOTS * 58, 54), UDim2.new(0.5, 0, 1, -6))
	quick.AnchorPoint = Vector2.new(0.5, 1)
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.Padding = UDim.new(0, 6)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = quick
end

local function buildControls(toggleInventory: () -> ())
	touchPad = Components.frame(root, UDim2.fromOffset(110, 110), nil)
	touchPad.AnchorPoint = Vector2.new(1, 1)
	local function pad(text: string, x: number, y: number, onClick: () -> ()): Components.Button
		return Components.button(touchPad, {
			text = text,
			size = UDim2.fromOffset(52, 52),
			position = UDim2.fromOffset(x, y),
			textSize = 13,
			onClick = onClick,
		})
	end
	local sprint = pad("🏃\nRun", 0, 0, function()
		Input.setSprint(not State.sprint)
	end)
	pad("📡\nPing", 58, 0, Input.ping)
	pad("🔩\nBolt", 0, 58, Input.throwBolt)
	pad("🎒\nBag", 58, 58, toggleInventory)
	State.changed("sprint", function(on)
		sprint.setColor(if on then "yellow" else "olive")
	end)

	hint = Components.label(root, "", UDim2.fromOffset(200, 48), UDim2.new(1, -8, 1, -8), 12)
	hint.AnchorPoint = Vector2.new(1, 1)
	hint.TextXAlignment = Enum.TextXAlignment.Right
	hint.TextColor3 = Theme.Muted
end

local function layoutControls()
	local touch = UserInputService:GetLastInputType() == Enum.UserInputType.Touch
		or UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled and not Components.usingGamepad()
	touchPad.Visible = touch
	hint.Visible = not touch
	hint.Text = if Components.usingGamepad()
		then "L3 Run · ↑ Ping\n↓ Bolt · ← Bag"
		else "Shift Run · G Ping\nB Bolt · Tab Bag"

	-- Stay above Roblox's jump button, which is larger on big screens.
	local size = gui.AbsoluteSize
	local jump = if math.min(size.X, size.Y) <= 500 then 100 else 220
	local scale = (root:FindFirstChildOfClass("UIScale") :: UIScale).Scale
	touchPad.Position = UDim2.new(1, -10, 1, -jump / scale)
end

local function showRun(run: Types.RunView)
	weightLabel.Text = string.format("⚖ %.1f / %d kg   🔩 %d", run.weight, run.capacity, run.bolts)
	warning.Visible = run.weight > run.capacity

	-- One button per usable item kind.
	local totals: { [string]: number } = {}
	local first: { [string]: Types.Stack } = {}
	local ids: { string } = {}
	for _, stack in run.items do
		if Items[stack.id].use then
			if not first[stack.id] then
				first[stack.id] = stack
				table.insert(ids, stack.id)
			end
			totals[stack.id] = (totals[stack.id] or 0) + stack.n
		end
	end
	table.sort(ids, function(a, b)
		local left = QUICK_ORDER[Items[a].category] or 9
		local right = QUICK_ORDER[Items[b].category] or 9
		return if left == right then a < b else left < right
	end)

	Components.rebuild(quick, function()
		for index, id in ids do
			if index > QUICK_SLOTS then
				break
			end
			local item = Items[id]
			Components.button(quick, {
				name = id,
				text = `{Theme.icon(id, item.category)}\nx{totals[id]}`,
				size = UDim2.fromOffset(52, 54),
				layoutOrder = index,
				textSize = 14,
				onClick = function()
					Components.request("UseConsumable", first[id].uid)
				end,
			})
		end
	end)
end

local function showVitals(vitals: Types.Vitals)
	local color = if vitals.rad >= Zones.SickAt
		then Theme.Red
		elseif vitals.rad >= Zones.BlurAt then Theme.Yellow
		else Theme.Green
	local state = if vitals.rad >= Zones.SickAt then " SICK" else ""
	radBar.set(vitals.rad / 100, `☢ {math.floor(vitals.rad)}%{state}`, color)
	zoneLabel.Text = `{vitals.zone:upper()} ZONE`
	zoneLabel.TextColor3 = Theme.Zone[vitals.zone]
	maskLabel.Text = if vitals.filter then `😷 {Components.clock(vitals.filter)}` else "No mask"
	maskLabel.TextColor3 = if vitals.filter and vitals.filter <= 0 then Theme.Red else Theme.Text
	countdown.Visible = vitals.extract ~= nil
	if vitals.extract then
		countdown.Text = `EXTRACTING {math.ceil(vitals.extract)}`
	end
end

local function showZones(zones: { Types.PingZone }?)
	for _, entry in zoneFrames do
		entry.frame:Destroy()
	end
	table.clear(zoneFrames)
	if not zones then
		return
	end
	zonesUntil = os.clock() + Zones.PingShowSeconds
	for _, zone in zones do
		local frame = Components.frame(map, UDim2.new())
		frame.AnchorPoint = Vector2.new(0.5, 0.5)
		frame.BackgroundTransparency = 0.45
		frame.BackgroundColor3 = Theme.Zone[zone.level]
		frame.BorderSizePixel = 0
		-- Higher levels win where zones overlap.
		frame.ZIndex = table.find(Zones.Order, zone.level) or 1
		table.insert(zoneFrames, { frame = frame, zone = zone })
	end
end

local function addDot(): Frame
	local dot = Components.box(map.Parent :: Instance, UDim2.fromOffset(10, 10), nil, Theme.Green, 5)
	dot.AnchorPoint = Vector2.new(0.5, 0.5)
	dot.ZIndex = 2
	Components.stroke(dot, 1.5)
	table.insert(dots, dot)
	return dot
end

function Hud.start(toggleInventory: () -> ())
	root, gui = Components.screen("HotzoneHud", 2)
	gui.Enabled = false
	buildStatus(toggleInventory)
	buildInstruments()
	buildCentre()
	buildControls(toggleInventory)

	layoutControls()
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layoutControls)
	UserInputService.LastInputTypeChanged:Connect(layoutControls)

	State.changed("run", function(run: Types.RunView?)
		gui.Enabled = run ~= nil
		if run then
			showRun(run)
		else
			countdown.Visible = false
			radBar.set(0, "☢ 0%")
		end
	end)
	State.changed("vitals", function(vitals: Types.Vitals?)
		if vitals then
			showVitals(vitals)
		end
	end)
	State.changed("health", function(health: State.Health)
		healthBar.set(health.health / math.max(health.max, 1), `❤ {math.ceil(health.health)}`)
	end)
	State.changed("ping", showZones)
	State.changed("channel", function(channel: Types.ChannelView?)
		channelBar.root.Visible = channel ~= nil
		channelStarted = os.clock()
	end)
end

function Hud.update(dt: number)
	if not State.run then
		return
	end
	local match = State.match
	timer.Text = if match and match.endsAt
		then Components.clock(match.endsAt - workspace:GetServerTimeNow())
		else "--:--"

	local channel = State.channel
	if channel then
		local alpha = math.clamp((os.clock() - channelStarted) / math.max(channel.seconds, 0.01), 0, 1)
		channelBar.set(alpha, channel.label)
	end

	local body = State.root()
	if not body then
		return
	end

	-- The map and the needle turn with the camera: up is where you look.
	local look = workspace.CurrentCamera.CFrame.LookVector
	local forward = Vector3.new(look.X, 0, look.Z)
	forward = if forward.Magnitude > 0.01 then forward.Unit else Vector3.new(0, 0, -1)
	local right = Vector3.new(-forward.Z, 0, forward.X)
	local function toScreen(direction: Vector3): (number, number)
		return direction:Dot(right), -direction:Dot(forward)
	end

	local vitals = State.vitals
	local target = 180
	if vitals and vitals.needle then
		local x, y = toScreen(vitals.needle)
		target = math.deg(math.atan2(x, -y))
	end
	needleAngle += ((target - needleAngle + 180) % 360 - 180) * math.min(1, dt * 8)
	needle.Rotation = needleAngle

	local facingX, facingY = toScreen(body.CFrame.LookVector)
	arrow.Rotation = math.deg(math.atan2(facingX, -facingY))

	local lines: { string } = {}
	local points: { Types.ExtractionView } = if match then match.extractions else {}
	for index, point in points do
		local offset = point.position - body.Position
		local kind = (Extraction.Kinds :: any)[point.kind] or point.kind
		table.insert(lines, `🚩 {kind}  {math.floor(offset.Magnitude / Game.StudsPerMeter)} m`)

		local dot = dots[index] or addDot()
		local x, y = toScreen(offset)
		local length = math.max(math.sqrt(x * x + y * y), 0.01)
		local reach = math.min(length / MAP_STUDS * MAP / 2, MAP / 2 - 6)
		dot.Position = UDim2.new(0.5, x / length * reach, 0.5, y / length * reach)
		dot.Visible = true
	end
	for index = #points + 1, #dots do
		dots[index].Visible = false
	end
	extractions.Text = table.concat(lines, "\n")

	if #zoneFrames > 0 then
		if os.clock() > zonesUntil then
			showZones(nil)
		end
		local scale = MAP / 2 / MAP_STUDS
		for _, entry in zoneFrames do
			local zone = entry.zone
			local x, y = toScreen(zone.cframe.Position - body.Position)
			local axisX, axisY = toScreen(zone.cframe.RightVector)
			entry.frame.Position = UDim2.new(0.5, x * scale, 0.5, y * scale)
			entry.frame.Size = UDim2.fromOffset(zone.size.X * scale, zone.size.Z * scale)
			entry.frame.Rotation = math.deg(math.atan2(axisY, axisX))
		end
	end
end

return Hud
