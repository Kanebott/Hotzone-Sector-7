--!strict
-- In-run display: body state, Geiger dial, minimap, timer, extraction, channel bar and quick actions.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Extraction = require(ReplicatedStorage.Shared.Config.Extraction)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local HudArt = require(ReplicatedStorage.Shared.Config.HudArt)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Zones = require(ReplicatedStorage.Shared.Config.Zones)
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Types = require(ReplicatedStorage.Shared.Types)
local Combat = require("../Controllers/Combat")
local Input = require("../Controllers/Input")
local Movement = require("../Controllers/Movement")
local State = require("../Controllers/State")
local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Minimap = require("./Minimap")
local Tactical = require("./TacticalTheme")
local Theme = require("./Theme")

local MAP = 96
local OTHER_LEVEL = 9 -- studs up or down before an exit gets an arrow
local MAP_STUDS = Zones.PingRange * Game.StudsPerMeter -- from the centre to the rim
local DIAL = 72
local QUICK_SLOTS = 4
local FIRE = Vector2.new(104, 74)
local RELOAD = Vector2.new(56, 54)
local WEAPON = Vector2.new(146, 66)
local QUICK_ORDER: { [string]: number } = { radaway = 1, medicine = 2, filter = 3 }

local Hud = {}

local root: Frame
local gui: ScreenGui
local healthBar: Components.Bar
local radBar: Components.Bar
local zoneLabel: TextLabel
local maskLabel: TextLabel
local weightLabel: TextLabel
local boltLabel: TextLabel
local warning: Frame
local needle: Frame
local map: CanvasGroup
local arrow: TextLabel
local timer: TextLabel
local countdown: TextLabel
local countdownHolder: Frame
local exitRows: { { root: Frame, label: TextLabel } } = {}
local channelBar: Components.Bar
local staminaBar: Components.Bar
local quick: Frame
local quickIds: { string } = {}
local touchPad: Frame
local hint: TextLabel
local weaponPanel: TextButton
local weaponIcon: TextLabel
local weaponArt: ImageLabel
local weaponName: TextLabel
local ammoLabel: TextLabel
local weaponKey: TextLabel
local jamLabel: TextLabel
local wearTrack: Frame
local wearFill: Frame
local fire: TextButton
local reload: HudPanel.Button
local firePanel: HudPanel.Panel
local safeBadge: Frame
local stunLabel: Frame
local crosshair: Frame
local fireInput: InputObject? -- the finger or click holding Fire

local dots: { Frame } = {}
local zoneFrames: { { frame: Frame, zone: Types.PingZone } } = {}
local zonesUntil = 0
local channelStarted = 0
local needleAngle = 180

-- A small cut-corner tag with a picture and a line of text. Without the pictures the text takes the whole tag.
local function tag(parent: Instance, icon: string, text: string, size: UDim2, position: UDim2, accent: Color3): (Frame, TextLabel)
	local holder = Components.frame(parent, size, position)
	HudPanel.new(holder, 7, accent)
	local picture = HudPanel.icon(holder, icon, UDim2.new(0, size.Y.Offset, 1, -4), UDim2.fromOffset(4, 2))
	local left = if picture then size.Y.Offset + 6 else 6
	local label = HudPanel.text(holder, text, UDim2.new(1, -left - 6, 1, 0), UDim2.fromOffset(left, 0), 13)
	return holder, label
end

-- A picture beside a value of the status panel, or its short name while the pictures are not uploaded.
local function stat(parent: Instance, icon: string, short: string, x: number, y: number)
	if not HudPanel.icon(parent, icon, UDim2.fromOffset(20, 20), UDim2.fromOffset(x, y)) then
		local label = HudPanel.text(parent, short, UDim2.fromOffset(22, 20), UDim2.fromOffset(x, y), 9)
		label.TextColor3 = Theme.Muted
	end
end

local function buildStatus(toggleInventory: () -> ())
	local body = Components.panel(root, UDim2.fromOffset(196, 112), UDim2.fromOffset(8, 4))
	stat(body, "Heart", "HP", 7, 9)
	healthBar = Components.bar(body, UDim2.new(1, -38, 0, 22), UDim2.fromOffset(30, 8), Theme.Red)
	stat(body, "Rad", "RAD", 7, 35)
	radBar = Components.bar(body, UDim2.new(1, -38, 0, 22), UDim2.fromOffset(30, 34), Theme.Green)
	for _, at in { Zones.BlurAt, Zones.SickAt, Zones.LethalAt } do
		local tick = Components.frame(radBar.track, UDim2.new(0, 2, 1, 0), UDim2.new(at / 100, -2, 0, 0))
		tick.BackgroundTransparency = 0.2
		tick.BackgroundColor3 = Theme.Text
		tick.BorderSizePixel = 0
		tick.ZIndex = 2
	end
	zoneLabel = Components.label(body, "", UDim2.fromOffset(100, 18), UDim2.fromOffset(10, 62), 13)
	zoneLabel.TextXAlignment = Enum.TextXAlignment.Left
	stat(body, "Mask", "", 120, 61)
	maskLabel = Components.label(body, "", UDim2.fromOffset(60, 18), UDim2.fromOffset(128, 62), 13)
	maskLabel.TextXAlignment = Enum.TextXAlignment.Right
	stat(body, "Weight", "", 7, 84)
	weightLabel = Components.label(body, "", UDim2.fromOffset(96, 18), UDim2.fromOffset(30, 85), 13)
	weightLabel.TextXAlignment = Enum.TextXAlignment.Left
	stat(body, "Bolt", "BOLTS", 130, 84)
	boltLabel = Components.label(body, "", UDim2.fromOffset(34, 18), UDim2.fromOffset(154, 85), 13)
	boltLabel.TextXAlignment = Enum.TextXAlignment.Left
	local over, overLabel = tag(root, "Warn", "OVERWEIGHT: SLOWED", UDim2.fromOffset(196, 22), UDim2.fromOffset(8, 119), Theme.Yellow)
	overLabel.TextColor3 = Theme.Yellow
	warning = over
	warning.Visible = false

	-- The status panel also opens the bag, for mouse users.
	local open = Instance.new("TextButton")
	open.BackgroundTransparency = 1
	open.Text = ""
	open.Selectable = false
	open.Size = UDim2.fromScale(1, 1)
	open.Parent = body
	open.Activated:Connect(toggleInventory)

	Components.button(root, {
		name = "Backpack",
		text = `BACKPACK {Components.key("Tab")}`,
		size = UDim2.fromOffset(116, 44),
		position = UDim2.fromOffset(212, 4),
		textSize = 13,
		onClick = toggleInventory,
	})
	local backpack = (root:FindFirstChild("Backpack") :: Frame):FindFirstChild("Face") :: TextButton
	if HudPanel.icon(backpack, "Bag", UDim2.fromOffset(30, 36), UDim2.fromOffset(6, 4)) then
		local label = backpack:FindFirstChildOfClass("TextLabel") :: TextLabel
		label.Position = UDim2.fromOffset(34, 0)
		label.Size = UDim2.new(1, -38, 1, 0)
	end
end

local function buildInstruments()
	local holder = Components.frame(root, UDim2.fromOffset(MAP, MAP), UDim2.new(1, -MAP - 8, 0, 4))
	map = Instance.new("CanvasGroup")
	map.Size = UDim2.fromScale(1, 1)
	map.BackgroundColor3 = Theme.Well
	map.BackgroundTransparency = 0.15
	Components.corner(map, MAP / 2)
	map.Parent = holder
	Minimap.start(map)
	local rim = Components.frame(holder, UDim2.fromScale(1, 1))
	Components.corner(rim, MAP / 2)
	Components.stroke(rim, 3, Theme.Trim)
	arrow = Components.label(holder, "▲", UDim2.fromOffset(20, 20), UDim2.fromScale(0.5, 0.5), 16)
	arrow.AnchorPoint = Vector2.new(0.5, 0.5)
	arrow.ZIndex = 3

	local dial = Components.frame(root, UDim2.fromOffset(DIAL, DIAL), UDim2.new(1, -MAP - DIAL - 16, 0, 4))
	HudPanel.new(dial, 12, Tactical.Hazard)
	if not HudPanel.icon(dial, "Rad", UDim2.fromOffset(22, 22), UDim2.new(0.5, -11, 1, -27)) then
		HudPanel.text(dial, "RAD", UDim2.new(1, 0, 0, 16), UDim2.new(0, 0, 1, -22), 10).TextColor3 = Theme.Yellow
	end
	for index = -4, 4 do
		local angle = math.rad(index * 30)
		local mark = Components.box(
			dial,
			UDim2.fromOffset(2, 6),
			UDim2.new(0.5, math.sin(angle) * 29 - 1, 0.5, -math.cos(angle) * 29 - 3),
			Tactical.Muted,
			0
		)
		mark.Rotation = index * 30
		mark.ZIndex = 1
	end
	needle = Components.frame(dial, UDim2.fromScale(1, 1))
	needle.ZIndex = 5
	local tip = Components.box(needle, UDim2.new(0, 3, 0.4, 0), UDim2.new(0.5, -1, 0.1, 0), Theme.Red, 0)
	Components.stroke(tip, 1)
	local hub = Components.box(dial, UDim2.fromOffset(8, 8), UDim2.new(0.5, -4, 0.5, -4), Theme.Text, 4)
	hub.ZIndex = 6
end

local function buildCentre()
	local _, clockText = tag(root, "Clock", "", UDim2.fromOffset(104, 30), UDim2.new(0.5, -52, 0, 4), Tactical.Hazard)
	timer = clockText
	timer.TextSize = 18
	for index = 1, 3 do
		local row, label = tag(root, "Exit", "", UDim2.fromOffset(176, 20), UDim2.new(0.5, -88, 0, 16 + index * 22), Tactical.Green)
		label.TextSize = 12
		row.Visible = false
		exitRows[index] = { root = row, label = label }
	end

	countdownHolder, countdown = tag(root, "Exit", "", UDim2.fromOffset(260, 40), UDim2.new(0.5, -130, 0, 104), Tactical.Green)
	countdown.TextSize = 26
	countdown.TextColor3 = Theme.Green
	countdownHolder.Visible = false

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
	weaponPanel.Size = UDim2.fromOffset(WEAPON.X, WEAPON.Y)
	weaponPanel.BackgroundTransparency = 1
	weaponPanel.Parent = root
	weaponPanel.Activated:Connect(Combat.nextWeapon)
	HudPanel.new(weaponPanel, 10, Tactical.Hazard)

	local code = HudPanel.text(weaponPanel, "WP-00 // WEAPON", UDim2.fromOffset(90, 8), UDim2.fromOffset(14, 3), 7)
	code.TextXAlignment = Enum.TextXAlignment.Left
	code.TextColor3 = Tactical.Hazard
	weaponName = HudPanel.text(weaponPanel, "", UDim2.new(1, -18, 0, 16), UDim2.fromOffset(10, 13), 13)
	weaponName.TextXAlignment = Enum.TextXAlignment.Left
	weaponName.TextTruncate = Enum.TextTruncate.AtEnd
	-- The gun's picture from the menu atlas; until that is uploaded, the symbol of its kind.
	weaponIcon = HudPanel.text(weaponPanel, "", UDim2.fromOffset(62, 24), UDim2.fromOffset(8, 30), 20)
	weaponArt = Instance.new("ImageLabel")
	weaponArt.BackgroundTransparency = 1
	weaponArt.ScaleType = Enum.ScaleType.Fit
	weaponArt.Position = UDim2.fromOffset(8, 30)
	weaponArt.Size = UDim2.fromOffset(68, 24)
	weaponArt.ZIndex = 5
	weaponArt.Parent = weaponPanel
	ammoLabel = HudPanel.text(weaponPanel, "", UDim2.fromOffset(62, 24), UDim2.new(1, -70, 0, 30), 20)
	ammoLabel.TextXAlignment = Enum.TextXAlignment.Right
	weaponKey = HudPanel.text(weaponPanel, "", UDim2.fromOffset(24, 12), UDim2.new(1, -62, 0, 2), 11)
	jamLabel = HudPanel.text(weaponPanel, "JAMMING", UDim2.new(1, 0, 0, 16), UDim2.fromOffset(0, -18), 13)
	jamLabel.TextColor3 = Theme.Red
	wearTrack = Components.box(weaponPanel, UDim2.new(1, -30, 0, 4), UDim2.new(0, 14, 1, -10), Tactical.Line, 0)
	wearTrack.ZIndex = 5
	wearFill = Components.box(wearTrack, UDim2.fromScale(1, 1), nil, Theme.Green, 0)
	for index = 1, 11 do
		local gap = Components.box(wearTrack, UDim2.new(0, 2, 1, 0), UDim2.new(index / 12, -1, 0, 0), Tactical.Bg, 0)
		gap.ZIndex = 2
	end

	fire = Instance.new("TextButton")
	fire.Name = "Fire"
	fire.Text = ""
	fire.AutoButtonColor = false
	fire.Selectable = false
	fire.AnchorPoint = Vector2.new(1, 1)
	fire.Size = UDim2.fromOffset(FIRE.X, FIRE.Y)
	fire.BackgroundTransparency = 1
	fire.Parent = root
	firePanel = HudPanel.new(fire, 15, Tactical.Red)
	local fireCode = HudPanel.text(fire, "WP-03 // TRIGGER", UDim2.fromOffset(70, 8), UDim2.fromOffset(19, 4), 7)
	fireCode.TextXAlignment = Enum.TextXAlignment.Left
	fireCode.TextColor3 = Tactical.Red
	local art = HudArt.icon("Fire")
	if art then
		local picture = Instance.new("ImageLabel")
		picture.BackgroundTransparency = 1
		picture.Image = art.image
		picture.ImageRectOffset = art.offset
		picture.ImageRectSize = art.size
		picture.ScaleType = Enum.ScaleType.Fit
		picture.Position = UDim2.fromOffset(0, 11)
		picture.Size = UDim2.new(1, 0, 1, -30)
		picture.ZIndex = 4
		picture.Parent = fire
	end
	HudPanel.text(fire, "FIRE", UDim2.new(1, 0, 0, 20), if art then UDim2.new(0, 0, 1, -22) else UDim2.new(0, 0, 0.5, -10), 19)
	fire.InputBegan:Connect(function(input)
		local kind = input.UserInputType
		if not fireInput and (kind == Enum.UserInputType.Touch or kind == Enum.UserInputType.MouseButton1) then
			fireInput = input
			firePanel.paint(Tactical.Red, 0.6)
			Combat.setTrigger(true)
		end
	end)
	local function ended(input: InputObject)
		if input == fireInput then
			firePanel.paint(Tactical.Red, 0.14)
			releaseFire()
		end
	end
	fire.InputEnded:Connect(ended)
	-- A finger that slid off the button still ends here.
	UserInputService.InputEnded:Connect(ended)

	reload = HudPanel.button(root, {
		name = "Reload",
		label = "RELOAD",
		icon = "Reload",
		code = "WP-02",
		accent = Tactical.Orange,
		size = UDim2.fromOffset(RELOAD.X, RELOAD.Y),
		anchorPoint = Vector2.new(1, 1),
		onClick = Combat.reload,
	})

	safeBadge = tag(root, "Shield", "NO PVP", UDim2.fromOffset(100, 26), UDim2.fromOffset(8, 144), Tactical.Green)
	safeBadge.Visible = false

	local stun, stunText = tag(root, "Warn", "STUNNED", UDim2.fromOffset(160, 32), UDim2.new(0.5, -90, 0.5, 30), Tactical.Orange)
	stun.AnchorPoint = Vector2.new(0.5, 0.5)
	stunText.TextSize = 20
	stunText.TextColor3 = Theme.Yellow
	stunLabel = stun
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
	firePanel.paint(if weapon then Tactical.Red else Tactical.Bright, if weapon then 0.14 else 0.04)
	wearTrack.Visible = stack ~= nil
	if not stack or not run then
		weaponIcon.Text = ""
		weaponArt.Visible = false
		weaponName.Text = "Unarmed"
		ammoLabel.Text = ""
		jamLabel.Visible = false
		return
	end
	local item = Items[stack.id]
	local wear = stack.dur or 100
	local art = Icons.get(stack.id)
	weaponArt.Visible = art ~= nil
	if art then
		weaponArt.Image = art.image
		weaponArt.ImageRectOffset = art.offset
		weaponArt.ImageRectSize = art.size
	end
	weaponIcon.Text = if art then "" else Theme.icon(stack.id, item.category)
	weaponName.Text = item.name
	ammoLabel.Text = if gun then `{run.magazine} / {run.ammo}` else "Melee"
	jamLabel.Visible = wear <= 0
	wearFill.Size = UDim2.fromScale(math.clamp(wear / 100, 0, 1), 1)
	wearFill.BackgroundColor3 = if wear < 25 then Theme.Red else Theme.Green
	-- An empty bar still has to read as broken.
	wearTrack.BackgroundColor3 = if wear < 25 then Theme.Button.red.lip else Tactical.Line
end

local function buildControls(toggleInventory: () -> ())
	touchPad = Components.frame(root, UDim2.fromOffset(110, 168), nil)
	touchPad.AnchorPoint = Vector2.new(1, 1)
	local function pad(
		name: string,
		code: string,
		accent: Color3,
		x: number,
		y: number,
		onClick: () -> ()
	): HudPanel.Button
		return HudPanel.button(touchPad, {
			name = name,
			label = name:upper(),
			icon = name,
			code = code,
			accent = accent,
			size = UDim2.fromOffset(52, 52),
			position = UDim2.fromOffset(x, y),
			onClick = onClick,
		})
	end
	local function switch(
		name: string,
		code: string,
		accent: Color3,
		x: number,
		y: number,
		key: string,
		onClick: () -> ()
	)
		local button = pad(name, code, accent, x, y, onClick)
		State.changed(key, button.setOn)
	end
	switch("Run", "MV-01", Tactical.Green, 0, 0, "wantSprint", Movement.toggleSprint)
	switch("Duck", "MV-02", Tactical.Green, 58, 0, "crouch", Movement.toggleDuck)
	switch("Aim", "WP-01", Tactical.Orange, 0, 58, "aim", Movement.toggleAim)
	pad("Bag", "KT-01", Tactical.Hazard, 58, 58, toggleInventory)
	pad("Ping", "KT-02", Tactical.Green, 0, 116, Input.ping)
	pad("Bolt", "KT-03", Tactical.Muted, 58, 116, Input.throwBolt)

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
		then "R2 Fire · L2 Aim · R1 Reload\nL3 Run · B Duck · Y Weapon\n↑ Ping · ↓ Bolt · ← Bag"
		else "LMB Fire · RMB Aim · R Reload\nShift Run · C Duck · Q Weapon\nG Ping · B Bolt · Tab Backpack\nV Free mouse"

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
	reload.root.Position = UDim2.new(1, -right - 24, 1, -bottom - FIRE.Y - 8)
	weaponPanel.Position = if touch
		then UDim2.new(1, -right - 24 - RELOAD.X - 6, 1, -bottom - FIRE.Y - 4)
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
	weightLabel.Text = string.format("%.1f / %d kg", run.weight, run.capacity)
	boltLabel.Text = tostring(run.bolts)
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
			local accent = if item.category == "medicine"
				then Tactical.Red
				elseif item.category == "radaway" then Tactical.Hazard
				else Tactical.Muted
			local slot = HudPanel.button(quick, {
				name = id,
				accent = accent,
				size = UDim2.fromOffset(52, 54),
				layoutOrder = index,
				onClick = function()
					Hud.useQuick(index)
				end,
			})
			local art = Icons.get(id)
			if art then
				local picture = Instance.new("ImageLabel")
				picture.BackgroundTransparency = 1
				picture.Image = art.image
				picture.ImageRectOffset = art.offset
				picture.ImageRectSize = art.size
				picture.ScaleType = Enum.ScaleType.Fit
				picture.Position = UDim2.fromOffset(8, 10)
				picture.Size = UDim2.fromOffset(36, 36)
				picture.ZIndex = 4
				picture.Parent = slot.face
			else
				HudPanel.text(slot.face, Theme.icon(id, item.category), UDim2.fromScale(1, 1), UDim2.new(), 20)
			end
			if UserInputService.KeyboardEnabled then
				local key = HudPanel.text(slot.face, Components.key(tostring(index)), UDim2.fromOffset(20, 10), UDim2.fromOffset(9, 3), 9)
				key.TextXAlignment = Enum.TextXAlignment.Left
				key.TextColor3 = accent
			end
			local count = HudPanel.text(slot.face, `x{totals[id]}`, UDim2.fromOffset(30, 14), UDim2.new(1, -36, 1, -18), 13)
			count.TextXAlignment = Enum.TextXAlignment.Right
		end
	end)
end

local function showVitals(vitals: Types.Vitals)
	local color = if vitals.rad >= Zones.SickAt
		then Theme.Red
		elseif vitals.rad >= Zones.BlurAt then Theme.Yellow
		else Theme.Green
	local state = if vitals.rad >= Zones.SickAt then " SICK" else ""
	radBar.set(vitals.rad / 100, `{math.floor(vitals.rad)}%{state}`, color)
	zoneLabel.Text = `{vitals.zone:upper()} ZONE`
	zoneLabel.TextColor3 = Theme.Zone[vitals.zone]
	maskLabel.Text = if vitals.filter then Components.clock(vitals.filter) else "No mask"
	maskLabel.TextColor3 = if vitals.filter and vitals.filter <= 0 then Theme.Red else Theme.Text
	safeBadge.Visible = vitals.safe
	stunLabel.Visible = vitals.stunned
	countdownHolder.Visible = vitals.extract ~= nil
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
			countdownHolder.Visible = false
			radBar.set(0, "0%")
		end
	end)
	State.changed("vitals", function(vitals: Types.Vitals?)
		if vitals then
			showVitals(vitals)
		end
	end)
	State.changed("health", function(health: State.Health)
		healthBar.set(health.health / math.max(health.max, 1), tostring(math.ceil(health.health)))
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

	Minimap.update(if match then match.block else nil, body.Position, MAP / 2 / MAP_STUDS, toScreen)

	local points: { Types.ExtractionView } = if match then match.extractions else {}
	for index, point in points do
		local offset = point.position - body.Position
		local kind = (Extraction.Kinds :: any)[point.kind] or point.kind
		-- Exits can be on another level, for example a tunnel under the street.
		local level = if offset.Y > OTHER_LEVEL then " ▲" elseif offset.Y < -OTHER_LEVEL then " ▼" else ""
		local row = exitRows[index]
		if row then
			row.root.Visible = true
			row.label.Text = `{kind}  {math.floor(offset.Magnitude / Game.StudsPerMeter)} m{level}`
		end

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
	for index = #points + 1, #exitRows do
		exitRows[index].root.Visible = false
	end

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
