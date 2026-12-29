--!strict
-- In-run display: body state, Geiger dial, minimap, timer, extraction, channel bar and quick actions.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Zones = require(ReplicatedStorage.Shared.Config.Zones)
local Types = require(ReplicatedStorage.Shared.Types)
local Combat = require("../Controllers/Combat")
local Input = require("../Controllers/Input")
local Movement = require("../Controllers/Movement")
local State = require("../Controllers/State")
local Components = require("./Components")
local Minimap = require("./Minimap")
local Theme = require("./Theme")
local MapScreen = require("./MapScreen")
local Tactical = require("./TacticalTheme")

local DIAL = 72
local QUICK_SLOTS = 4
local FIRE = 72
local RELOAD = 52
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
local dial: Frame
local minimapWidth = 150 -- in the units of the HUD
local timer: TextLabel
local countdown: TextLabel
local channelBar: Components.Bar
local staminaBar: Components.Bar
local quick: Frame
local quickIds: { string } = {}
local touchPad: Frame
local hint: TextLabel
local weaponPanel: TextButton
local weaponIcon: TextLabel
local weaponName: TextLabel
local ammoLabel: TextLabel
local weaponKey: TextLabel
local jamLabel: TextLabel
local wearTrack: Frame
local wearFill: Frame
local fire: TextButton
local reload: Components.Button
local safeBadge: Frame
local stunLabel: TextLabel
local crosshair: Frame
local fireInput: InputObject? -- the finger or click holding Fire

local shownBlock: string?
local pointsKey: string?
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
	Minimap.start(root, MapScreen.toggle)

	dial = Components.box(root, UDim2.fromOffset(DIAL, DIAL), UDim2.new(1, -DIAL - 16, 0, 4), Theme.PanelBottom, DIAL / 2)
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

	countdown = Components.label(root, "", UDim2.fromOffset(400, 44), UDim2.new(0.5, -200, 0, 98), 34)
	countdown.Font = Theme.Title
	countdown.TextColor3 = Theme.Green
	countdown.Visible = false

	channelBar = Components.bar(root, UDim2.fromOffset(240, 24), UDim2.new(0.5, -120, 1, -108), Theme.Yellow)
	channelBar.root.Visible = false
	staminaBar = Components.bar(root, UDim2.fromOffset(240, 14), UDim2.new(0.5, -120, 1, -80), Theme.Yellow)
	staminaBar.root.Name = "Stamina"

	quick = Components.frame(root, UDim2.fromOffset(QUICK_SLOTS * 58, 54), UDim2.new(0.5, 0, 1, -6))
	quick.AnchorPoint = Vector2.new(0.5, 1)
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.Padding = UDim.new(0, 6)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = quick
end

local function releaseFire()
	if fireInput then
		fireInput = nil
		Combat.setTrigger(false)
	end
end

local function buildWeapon()
	weaponPanel = Instance.new("TextButton")
	weaponPanel.Name = "WeaponPanel"
	weaponPanel.Text = ""
	weaponPanel.AutoButtonColor = false
	weaponPanel.Selectable = false -- gamepads switch with Y
	weaponPanel.AnchorPoint = Vector2.new(1, 1)
	weaponPanel.Size = UDim2.fromOffset(152, 54)
	weaponPanel.BackgroundColor3 = Theme.PanelBottom
	Components.corner(weaponPanel, 8)
	Components.stroke(weaponPanel, 2, Theme.Trim)
	weaponPanel.Parent = root
	weaponPanel.Activated:Connect(Combat.nextWeapon)

	weaponIcon = Components.label(weaponPanel, "", UDim2.fromOffset(32, 42), UDim2.fromOffset(3, 2), 24)
	weaponName = Components.label(weaponPanel, "", UDim2.new(1, -40, 0, 18), UDim2.fromOffset(36, 4), 11)
	weaponName.TextXAlignment = Enum.TextXAlignment.Left
	weaponName.TextWrapped = false
	weaponName.TextTruncate = Enum.TextTruncate.AtEnd
	ammoLabel = Components.label(weaponPanel, "", UDim2.fromOffset(84, 20), UDim2.fromOffset(36, 23), 15)
	ammoLabel.TextXAlignment = Enum.TextXAlignment.Left
	ammoLabel.Font = Theme.Bold
	weaponKey = Components.label(weaponPanel, "", UDim2.fromOffset(28, 20), UDim2.new(1, -32, 0, 23), 14)
	jamLabel = Components.label(weaponPanel, "⚠ JAMMING", UDim2.new(1, 0, 0, 16), UDim2.fromOffset(0, -18), 13)
	jamLabel.TextColor3 = Theme.Red
	wearTrack = Components.box(weaponPanel, UDim2.new(1, -12, 0, 4), UDim2.new(0, 6, 1, -8), Theme.Well, 2)
	wearFill = Components.box(wearTrack, UDim2.fromScale(1, 1), nil, Theme.Green, 2)

	fire = Instance.new("TextButton")
	fire.Name = "Fire"
	fire.Text = ""
	fire.AutoButtonColor = false
	fire.Selectable = false
	fire.AnchorPoint = Vector2.new(1, 1)
	fire.Size = UDim2.fromOffset(FIRE, FIRE)
	fire.BackgroundColor3 = Theme.Button.red.face
	Components.corner(fire, FIRE / 2)
	Components.stroke(fire, 3, Theme.Trim)
	fire.Parent = root
	Components.label(fire, "🎯\nFire", UDim2.fromScale(1, 1), nil, 16).Font = Theme.Bold
	fire.InputBegan:Connect(function(input)
		local kind = input.UserInputType
		if not fireInput and (kind == Enum.UserInputType.Touch or kind == Enum.UserInputType.MouseButton1) then
			fireInput = input
			fire.BackgroundColor3 = Theme.Button.red.lip
			Combat.setTrigger(true)
		end
	end)
	local function ended(input: InputObject)
		if input == fireInput then
			fire.BackgroundColor3 = Theme.Button.red.face
			releaseFire()
		end
	end
	fire.InputEnded:Connect(ended)
	-- A finger that slid off the button still ends here.
	UserInputService.InputEnded:Connect(ended)

	reload = Components.button(root, {
		name = "Reload",
		text = "🔄\nReload",
		size = UDim2.fromOffset(RELOAD, RELOAD),
		anchorPoint = Vector2.new(1, 1),
		textSize = 11,
		onClick = Combat.reload,
	})

	safeBadge = Components.box(root, UDim2.fromOffset(96, 24), UDim2.fromOffset(8, 144), Theme.PanelBottom, 8)
	Components.stroke(safeBadge, 2, Theme.Green)
	Components.label(safeBadge, "🛡 No PvP", UDim2.fromScale(1, 1), nil, 13)
	safeBadge.Visible = false

	stunLabel = Components.label(root, "💫 STUNNED", UDim2.fromOffset(150, 28), UDim2.new(0.5, -90, 0.5, 30), 22)
	stunLabel.AnchorPoint = Vector2.new(0.5, 0.5)
	stunLabel.Font = Theme.Title
	stunLabel.TextColor3 = Theme.Yellow
	stunLabel.Visible = false

	-- Unscaled and over the whole screen, so it sits exactly where the aim ray goes.
	local _, screen = Components.screen("HotzoneCrosshair", 40, Enum.ScreenInsets.None)
	crosshair = Components.frame(screen, UDim2.fromOffset(18, 18))
	crosshair.Name = "Crosshair"
	crosshair.AnchorPoint = Vector2.new(0.5, 0.5)
	crosshair.Position = UDim2.fromScale(0.5, 0.5)
	crosshair.Visible = false
	local function tick(x: number, y: number, width: number, height: number)
		local mark = Components.box(crosshair, UDim2.fromOffset(width, height), UDim2.fromOffset(x, y), Theme.Text, 1)
		Components.stroke(mark, 1)
	end
	tick(8, 0, 2, 6)
	tick(8, 12, 2, 6)
	tick(0, 8, 6, 2)
	tick(12, 8, 6, 2)
	tick(8, 8, 2, 2)
end

local function showWeapon()
	local stack, weapon = State.held()
	local run = State.run
	local gun = weapon ~= nil and weapon.magazine ~= nil
	reload.setEnabled(gun)
	fire.BackgroundTransparency = if weapon then 0 else 0.5
	wearTrack.Visible = stack ~= nil
	if not stack or not run then
		weaponIcon.Text = "✋"
		weaponName.Text = "Unarmed"
		ammoLabel.Text = ""
		jamLabel.Visible = false
		return
	end
	local item = Items[stack.id]
	local wear = stack.dur or 100
	weaponIcon.Text = Theme.icon(stack.id, item.category)
	weaponName.Text = item.name
	ammoLabel.Text = if gun then `{run.magazine} / {run.ammo}` else "Melee"
	jamLabel.Visible = wear <= 0
	wearFill.Size = UDim2.fromScale(math.clamp(wear / 100, 0, 1), 1)
	wearFill.BackgroundColor3 = if wear < 25 then Theme.Red else Theme.Green
	-- An empty bar still has to read as broken.
	wearTrack.BackgroundColor3 = if wear < 25 then Theme.Button.red.lip else Theme.Well
end

local function buildControls(toggleInventory: () -> ())
	touchPad = Components.frame(root, UDim2.fromOffset(110, 168), nil)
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
	local function switch(text: string, x: number, y: number, key: string, onClick: () -> ())
		local button = pad(text, x, y, onClick)
		State.changed(key, function(on)
			button.setColor(if on then "yellow" else "olive")
		end)
	end
	switch("🏃\nRun", 0, 0, "wantSprint", Movement.toggleSprint)
	switch("🔻\nDuck", 58, 0, "crouch", Movement.toggleDuck)
	switch("🔭\nAim", 0, 58, "aim", Movement.toggleAim)
	pad("🎒\nBag", 58, 58, toggleInventory)
	pad("📡\nPing", 0, 116, Input.ping)
	pad("🔩\nBolt", 58, 116, Input.throwBolt)

	hint = Components.label(root, "", UDim2.fromOffset(240, 68), UDim2.new(1, -8, 1, -4), 12)
	hint.AnchorPoint = Vector2.new(1, 1)
	hint.TextXAlignment = Enum.TextXAlignment.Right
	hint.TextColor3 = Theme.Muted
end

local function layoutControls()
	local touch = UserInputService:GetLastInputType() == Enum.UserInputType.Touch
		or UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled and not Components.usingGamepad()
	touchPad.Visible = touch
	weaponKey.Text = if touch or Components.usingGamepad() then "" else Components.key("Q")
	hint.Visible = not touch
	hint.Text = if Components.usingGamepad()
		then "R2 Fire · L2 Aim · R1 Reload\nL3 Run · B Duck · Y Weapon\n↑ Ping · ↓ Bolt · ← Bag · → Map"
		else "LMB Fire · RMB Aim · R Reload\nShift Run · C Duck · Q Weapon\nG Ping · B Bolt · Tab Bag\nM Map · V Free mouse"

	-- The minimap takes a share of the screen; the Geiger dial sits left of it.
	local screen = gui.AbsoluteSize
	local hudScale = (root:FindFirstChildOfClass("UIScale") :: UIScale).Scale
	local jumpRoom = if math.min(screen.X, screen.Y) <= 500 then 100 else 220
	local room = screen.Y - jumpRoom - touchPad.Size.Y.Offset * hudScale - 8
	local pixels, compact = Minimap.screenWidth(screen, touch, room)
	minimapWidth = pixels / hudScale
	Minimap.resize(minimapWidth, Minimap.key(), compact, DIAL + 12)
	dial.Position = UDim2.new(1, -minimapWidth - DIAL - 16, 0, 4)

	-- Stay above Roblox's jump button, which is larger on big screens.
	local size = gui.AbsoluteSize
	local jump = if math.min(size.X, size.Y) <= 500 then 100 else 220
	local scale = (root:FindFirstChildOfClass("UIScale") :: UIScale).Scale
	touchPad.Position = UDim2.new(1, -10, 1, -jump / scale)

	-- Fire sits just left of the jump button, Reload above it, the weapon panel beside Reload.
	local small = math.min(size.X, size.Y) <= 500
	local right = (if small then 105 else 180) / scale
	local bottom = (if small then 12 else 90) / scale
	fire.Visible = touch
	reload.root.Visible = touch
	if not touch then
		releaseFire()
	end
	fire.Position = UDim2.new(1, -right, 1, -bottom)
	reload.root.Position = UDim2.new(1, -right - 21, 1, -bottom - FIRE - 8)
	weaponPanel.Position = if touch
		then UDim2.new(1, -right - 79, 1, -bottom - 86)
		else UDim2.new(1, -8, 1, -76) -- above the key hints
end

-- The keys 1 to 4 do the same as the buttons: first person has no mouse pointer.
function Hud.useQuick(slot: number)
	local run = State.run
	local id = quickIds[slot]
	if not run or not id or slot > QUICK_SLOTS or Components.menuOpen() then
		return
	end
	for _, stack in run.items do
		if stack.id == id then
			Components.request("UseConsumable", stack.uid)
			return
		end
	end
end

local function showStamina()
	local worn = State.exhausted
	staminaBar.set(State.stamina, if worn then "OUT OF BREATH" else "STAMINA", if worn then Theme.Red else Theme.Yellow)
end

local function showRun(run: Types.RunView)
	weightLabel.Text = string.format("⚖ %.1f / %d kg   🔩 %d", run.weight, run.capacity, run.bolts)
	warning.Visible = run.weight > run.capacity

	-- One button per usable item kind.
	local totals: { [string]: number } = {}
	local ids: { string } = {}
	for _, stack in run.items do
		if Items[stack.id].use then
			if not totals[stack.id] then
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

	quickIds = ids

	Components.rebuild(quick, function()
		for index, id in ids do
			if index > QUICK_SLOTS then
				break
			end
			local item = Items[id]
			Components.button(quick, {
				name = id,
				text = `{Theme.icon(id, item.category)}\n{if UserInputService.KeyboardEnabled then `{Components.key(tostring(index))} ` else ""}x{totals[id]}`,
				size = UDim2.fromOffset(52, 54),
				layoutOrder = index,
				textSize = 14,
				onClick = function()
					Hud.useQuick(index)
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
	safeBadge.Visible = vitals.safe
	stunLabel.Visible = vitals.stunned
	countdown.Visible = vitals.extract ~= nil
	if vitals.extract then
		countdown.Text = `EXTRACTING {math.ceil(vitals.extract)}`
	end
end

local function showZones(zones: { Types.PingZone }?)
	zonesUntil = if zones then os.clock() + Zones.PingShowSeconds else 0
	Minimap.setPing(zones or {})
end

-- What the minimap marks: ways out, high radiation, lairs, loot and the marker set on the full map.
local function showPoints()
	local match = State.match
	local intel = match and match.intel
	local waypoint = MapScreen.waypoint()
	local exits: { Types.ExtractionView } = if match then match.extractions else {}
	local key = `{intel} {waypoint} {#exits}`
	if key == pointsKey then
		return
	end
	pointsKey = key
	local points: { Minimap.Point } = {}
	local function add(position: Vector3, icon: any, color: Color3, fill: Color3, edge: boolean)
		table.insert(points, { position = position, icon = icon, color = color, fill = fill, edge = edge })
	end
	if intel then
		for _, loot in intel.loot do
			add(loot.position, "loot", Tactical.Text, Tactical.Slot, false)
		end
		for _, area in intel.areas do
			if area.level == "Red" then
				add(area.cframe.Position, "rad", Tactical.Orange, Tactical.Bg, false)
			end
		end
		for _, lair in intel.danger do
			add(lair.position, "danger", Tactical.Red, Tactical.RedBg, false)
		end
	end
	for _, exit in exits do
		add(exit.position, "exit", Tactical.Green, Tactical.GreenBg, true)
	end
	if waypoint then
		add(waypoint, "you", Tactical.Hazard, Tactical.Bg, true)
	end
	Minimap.setPoints(points)
end

function Hud.start(toggleInventory: () -> ())
	root, gui = Components.screen("HotzoneHud", 2)
	gui.Enabled = false
	buildStatus(toggleInventory)
	buildInstruments()
	buildCentre()
	buildWeapon()
	buildControls(toggleInventory)

	layoutControls()
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layoutControls)
	UserInputService.LastInputTypeChanged:Connect(layoutControls)

	showStamina()
	State.changed("stamina", showStamina)
	State.changed("exhausted", showStamina)
	State.changed("magazine", showWeapon)
	State.changed("run", function(run: Types.RunView?)
		gui.Enabled = run ~= nil
		if run then
			showRun(run)
			showWeapon()
		else
			releaseFire()
			safeBadge.Visible = false
			stunLabel.Visible = false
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

-- Always in the middle, where the shots go. Down the sights the weapon shows it itself.
local function showCrosshair()
	local menu = Components.menuOpen() or State.freeMouse
	crosshair.Visible = State.run ~= nil and not menu and not State.aim
	UserInputService.MouseIconEnabled = menu
end

function Hud.update(dt: number)
	showCrosshair()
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

	-- The needle turns with the camera: up is where you look. The map keeps north up.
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

	local block = if match then match.block else nil
	if block ~= shownBlock then
		shownBlock = block
		MapScreen.newBlock()
	end
	showPoints()
	Minimap.update(block, body.Position, body.CFrame.LookVector, if match then match.extractions else {})
	MapScreen.update()

	if zonesUntil > 0 and os.clock() > zonesUntil then
		showZones(nil)
	end
end

return Hud
