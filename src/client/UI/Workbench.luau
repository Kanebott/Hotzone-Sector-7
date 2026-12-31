--!strict
-- The table in the middle of the arsenal: put parts on the guns in the backpack, buy them, craft them. The gun itself lies on
-- the table (Controllers/BenchGun moves it and its parts), and the camera looks down at it. Drawn on a fixed sheet of 1672x941 that is scaled to the screen.
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Parts = require(ReplicatedStorage.Shared.Config.Attachments)
local Shop = require(ReplicatedStorage.Shared.Config.Shop)
local Skins = require(ReplicatedStorage.Shared.Config.Skins)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Attachments = require(ReplicatedStorage.Shared.Logic.Attachments)
local Inventory = require(ReplicatedStorage.Shared.Logic.Inventory)
local WeaponParts = require(ReplicatedStorage.Shared.Models.WeaponParts)
local Types = require(ReplicatedStorage.Shared.Types)
local BenchGun = require("../Controllers/BenchGun")
local State = require("../Controllers/State")
local Components = require("./Components")
local Icons = require(ReplicatedStorage.Shared.Config.Icons)
local Kit = require("./Menu/Kit")
local Look = require("./TacticalTheme")
local Theme = require("./Theme")

type Mods = { [string]: string }
type Row = { name: string, from: string, to: string?, good: boolean? }

local WIDE, HIGH = 1672, 941
local CLASSES: { [string]: { string } } = {
	ALL = { "Rifle", "Pistol", "Heavy" },
	RIFLES = { "Rifle" },
	PISTOLS = { "Pistol" },
	HEAVY = { "Heavy" },
}
local FILTERS = { "ALL", "RIFLES", "PISTOLS", "HEAVY" }
local SHORT: { [string]: string } = { Optic = "OPTIC", Muzzle = "MUZZLE", Foregrip = "GRIP", Tactical = "TAC", Magazine = "MAG", Stock = "STOCK" }

local Workbench = {}

local gui: ScreenGui
local stage: Frame
local shown = false
local onChange: () -> ()

local mode: "Guns" | "Slot" | "Craft" | "Looks" = "Guns"
local looksTab = "CHARMS"
local filter = "ALL"
local craftFilter = "ALL"
local scrolled = Vector2.zero -- of a list of tiles that does not fit
local gunUid: number?
local slot: string = "Optic"
local part: string? -- selected attachment, in the slot list or in the crafting list
local busy = false
local clocks: { () -> () } = {} -- labels that count down
local ticked = 0
local wasReady = 0
local received = 0
local look: CFrame? -- of the camera before the menu opened

local render: () -> ()

-- Drawing -----------------------------------------------------------------------------------------------------

type Style = { stroke: Color3?, thick: number?, clear: number?, name: string? }

local function box(parent: Instance, x: number, y: number, w: number, h: number, color: Color3?, style: Style?): Frame
	local frame = Instance.new("Frame")
	frame.Position = UDim2.fromOffset(x, y)
	frame.Size = UDim2.fromOffset(w, h)
	frame.BorderSizePixel = 0
	frame.BackgroundTransparency = if color then (style and style.clear or 0) else 1
	frame.BackgroundColor3 = color or Look.Bg
	if style and style.name then
		frame.Name = style.name
	end
	if style and style.stroke then
		Components.stroke(frame, style.thick or 2, style.stroke)
	end
	frame.Parent = parent
	return frame
end

local function text(parent: Instance, x: number, y: number, w: number, h: number, value: string, size: number, color: Color3?, align: Enum.TextXAlignment?, bold: boolean?): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Position = UDim2.fromOffset(x, y)
	label.Size = UDim2.fromOffset(w, h)
	label.FontFace = if bold then Look.Bold else Look.Body
	label.Text = value
	label.TextSize = size
	label.TextColor3 = color or Look.Text
	label.TextXAlignment = align or Enum.TextXAlignment.Center
	label.TextWrapped = true
	label.Parent = parent
	return label
end

type ButtonStyle = { size: number?, on: boolean?, off: boolean?, bold: boolean?, color: Color3? }

local function button(parent: Instance, name: string, x: number, y: number, w: number, h: number, label: string, style: ButtonStyle, onClick: () -> ()): TextButton
	local face = Instance.new("TextButton")
	face.Name = name
	face.Position = UDim2.fromOffset(x, y)
	face.Size = UDim2.fromOffset(w, h)
	face.BorderSizePixel = 0
	face.BackgroundColor3 = if style.on then Look.TabActive else Look.Head
	face.AutoButtonColor = not style.off
	face.FontFace = if style.bold or style.on then Look.Bold else Look.Body
	face.Text = label
	face.TextSize = style.size or 16
	face.TextColor3 = if style.off then Look.Muted else style.color or Look.Text
	Components.stroke(face, 2, if style.off then Look.Line elseif style.on then Look.Text else Look.Bright)
	face.Activated:Connect(function()
		if not style.off and not busy then
			onClick()
		end
	end)
	face.Parent = parent
	return face
end

-- The picture of an item, or the thing itself, turned so that the side with the parts shows.
local function picture(parent: Instance, x: number, y: number, w: number, h: number, id: string, mods: Mods?, faded: boolean?)
	if Icons.get(id) then
		Kit.picture(parent, x, y, w, h, id, nil, if faded then Look.Muted else nil)
		return
	end
	-- Until the pictures are uploaded.
	local category = Items[id].category
	if category ~= "weapon" and category ~= "attachment" then
		local label = text(parent, x, y, w, h, Theme.icon(id, category), math.floor(h * 0.62))
		label.TextTransparency = if faded then 0.6 else 0
		return
	end
	local view = Instance.new("ViewportFrame")
	view.Name = id
	view.BackgroundTransparency = 1
	view.Position = UDim2.fromOffset(x, y)
	view.Size = UDim2.fromOffset(w, h)
	view.ImageTransparency = if faded then 0.6 else 0
	view.Ambient = Color3.fromRGB(150, 150, 150)
	view.LightColor = Color3.fromRGB(255, 240, 220)
	view.LightDirection = Vector3.new(1, -1.2, 0.3)
	local placed: { WeaponParts.Placed } = if category == "weapon" then WeaponParts.build(id, mods) else { WeaponParts.attachment(id) }
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, piece in placed do
		piece.part.Anchored = true
		piece.part.CFrame = piece.at
		piece.part.Parent = view
		local at, half = piece.at.Position, piece.part.Size / 2
		if piece.part:IsA("Part") and piece.part.Shape == Enum.PartType.Cylinder then
			half = Vector3.new(half.Y, half.Y, half.X)
		end
		low, high = low:Min(at - half), high:Max(at + half)
	end
	local middle, size = (low + high) / 2, high - low
	local camera = Instance.new("Camera")
	camera.FieldOfView = 20
	-- Far enough for the length and for the height.
	local reach = math.max(size.Z * h / w, size.Y) * 0.56 / math.tan(math.rad(10))
	local from = if category == "weapon" then Vector3.new(-1, 0.08, 0) else Vector3.new(-1, 0.4, -0.5)
	camera.CFrame = CFrame.lookAt(middle + from.Unit * (reach + size.X), middle)
	camera.Parent = view
	view.CurrentCamera = camera
	view.Parent = parent
end

local function money(value: number): string
	local digits = tostring(math.floor(value))
	local grouped = digits:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return if grouped:sub(1, 1) == "," then grouped:sub(2) else grouped
end

local function long(seconds: number): string
	local left = math.max(0, math.ceil(seconds))
	return string.format("%02d:%02d:%02d", left // 3600, left % 3600 // 60, left % 60)
end

local function rarity(id: string): Color3
	return Theme.Rarity[Items[id].rarity]
end

-- What the server knows ---------------------------------------------------------------------------------------

local function guns(): { Types.Stack }
	local list: { Types.Stack } = {}
	local profile = State.profile
	if profile then
		for _, uid in profile.loadout do
			local stack = Inventory.find(profile.stash, uid)
			if stack and Parts.Guns[stack.id] then
				table.insert(list, stack)
			end
		end
	end
	return list
end

local function gun(): Types.Stack?
	local list = guns()
	for _, stack in list do
		if stack.uid == gunUid then
			return stack
		end
	end
	return list[1]
end

local function spare(id: string): (number, number?)
	local profile = State.profile
	if not profile then
		return 0, nil
	end
	for _, stack in profile.stash do
		if stack.id == id then
			return Attachments.owned(profile.stash, id), stack.uid
		end
	end
	return 0, nil
end

local function now(): number
	local profile = State.profile
	return if profile then profile.time + os.clock() - received else 0
end

local function ready(): number
	local profile = State.profile
	local jobs: { Types.CraftJob } = if profile then profile.crafting else {}
	local count = 0
	for _, job in jobs do
		count += if job.doneAt <= now() then 1 else 0
	end
	return count
end

-- Numbers of a gun, each with the change if `with` is given.
local function numbers(id: string, mods: Mods?, with: Mods?, compare: boolean): { Row }
	local a, b = Attachments.compute(id, mods), Attachments.compute(id, with)
	local function weight(on: Mods?): number
		return Inventory.weight({ { uid = 0, id = id, n = 1, mods = on } })
	end
	local rows: { Row } = {}
	local function add(name: string, from: number, to: number, form: string, less: boolean)
		local left, right = string.format(form, from), string.format(form, to)
		if not compare then
			table.insert(rows, { name = name, from = left })
		elseif left ~= right then
			table.insert(rows, { name = name, from = left, to = right, good = (to < from) == less })
		end
	end
	add("DAMAGE", a.damage, b.damage, if a.damage % 1 == 0 and b.damage % 1 == 0 then "%.0f" else "%.1f", false)
	if not compare then
		add("FIRE RATE", 60 / a.interval, 60 / b.interval, "%.0f RPM", false)
	end
	add("NOISE", a.noise, b.noise, "%.0f M", true)
	add("SPREAD", a.spread or 0, b.spread or 0, "%.1f°", true)
	if compare then
		local steady = Weapons.AimSpread
		add("AIMED SPREAD", (a.spread or 0) * steady * (a.aimSpread or 1), (b.spread or 0) * steady * (b.aimSpread or 1), "%.2f°", true)
		add("RECOIL", (a.kick or 1) * 100, (b.kick or 1) * 100, "%.0f %%", true)
		add("RANGE", a.range, b.range, "%.0f M", false)
	end
	add("MAGAZINE", a.magazine or 0, b.magazine or 0, "%.0f", false)
	add("RELOAD", a.reload or 0, b.reload or 0, "%.1f S", true)
	if compare then
		add("WEIGHT", weight(mods), weight(with), "%.1f KG", true)
	end
	return rows
end

-- What a part does to any gun, in percent.
local EFFECTS: { { key: string, name: string, less: boolean } } = {
	{ key = "noise", name = "NOISE", less = true },
	{ key = "damage", name = "DAMAGE", less = false },
	{ key = "spread", name = "SPREAD", less = true },
	{ key = "aimSpread", name = "AIMED SPREAD", less = true },
	{ key = "kick", name = "RECOIL", less = true },
	{ key = "range", name = "RANGE", less = false },
	{ key = "magazine", name = "MAGAZINE", less = false },
	{ key = "reload", name = "RELOAD TIME", less = true },
}

local function effects(id: string): { Row }
	local rows: { Row } = {}
	for _, effect in EFFECTS do
		local factor = (Parts.Types[id].effects :: any)[effect.key]
		if factor then
			table.insert(rows, {
				name = effect.name,
				from = "",
				to = string.format("%+.0f %%", (factor - 1) * 100),
				good = (factor < 1) == effect.less,
			})
		end
	end
	return rows
end

-- The gun on the table -----------------------------------------------------------------------------------------

-- Tells the table what to show; it finds out by itself what has to move.
local function layGun()
	local stack = gun()
	if not shown or not stack then
		BenchGun.clear()
		return
	end
	local inSlot = mode == "Slot"
	BenchGun.show(stack, if inSlot then part else nil, if inSlot then slot else nil, function(id)
		return (spare(id))
	end)
end

-- Every frame after the first person camera.
function Workbench.camera(): CFrame?
	return if shown then BenchGun.camera() else nil
end

-- Actions -----------------------------------------------------------------------------------------------------

local function send(name: string, ...: any): boolean
	busy = true
	local ok = Components.request(name, ...)
	busy = false
	render()
	return ok
end

local function toSlot(name: string)
	local stack = gun()
	if not stack then
		return
	end
	mode, slot = "Slot", name
	part = if stack.mods then stack.mods[name] else nil
	if not part then
		for _, id in Parts.Guns[stack.id] do
			if Parts.Types[id].slot == name then
				-- Something the player has comes first.
				if not part or spare(id) > 0 and spare(part) == 0 then
					part = id
				end
			end
		end
	end
	render()
end

local function toCraft(id: string?)
	mode = "Craft"
	craftFilter = "ALL"
	scrolled = Vector2.zero
	part = id or Parts.Order[1]
	render()
end

local function toGuns()
	mode, part = "Guns", nil
	render()
end

-- Pieces of the sheet -----------------------------------------------------------------------------------------

local function top(profile: Types.ProfileView)
	-- Runs on to both sides on wide screens.
	box(stage, -1500, 0, WIDE + 3000, 62, Look.Bg, { clear = 0.05 })
	text(stage, 48, 8, 160, 28, "HOTZONE", 24, nil, Enum.TextXAlignment.Left, true)
	text(stage, 48, 36, 160, 14, "S E C T O R  7", 11, Look.Orange, Enum.TextXAlignment.Left)
	local function tab(name: string, label: string, x: number, on: boolean, onClick: () -> ())
		local face = button(stage, name, x, 0, 194, 62, label, { size = 20, on = on, color = if on then nil else Look.Muted }, onClick)
		local stroke = face:FindFirstChildOfClass("UIStroke")
		if stroke then
			stroke:Destroy()
		end
		if on then
			box(face, 0, 59, 194, 3, Look.Text)
		else
			face.BackgroundTransparency = 1
		end
	end
	tab("TabCustomise", "CUSTOMISE", 214, mode ~= "Craft", toGuns)
	local finished = ready()
	tab("TabCraft", if finished > 0 then `CRAFT PARTS ({finished})` else "CRAFT PARTS", 412, mode == "Craft", function()
		toCraft(nil)
	end)
	text(stage, 1424, 14, 200, 34, `{money(profile.rubles)} ₽`, 23, nil, Enum.TextXAlignment.Right, true)
end

local function panel(title: string, sub: string, tabs: { string }, on: string, pick: (string) -> ()): Frame
	local body = box(stage, 48, 84, 444, 778, Look.Panel, { stroke = Look.Line, clear = 0.04, name = "Panel" })
	body.Active = true
	box(body, 0, 0, 444, 50, Look.Head)
	text(body, 0, 0, 444, 50, title, 25, nil, nil, true)
	box(body, 2, 52, 440, 40, Color3.fromRGB(27, 22, 16))
	text(body, 0, 52, 444, 40, sub, 18, Look.Orange)
	local width = 440 / #tabs
	for index, name in tabs do
		button(body, `Tab{name}`, 2 + (index - 1) * width, 95, width - 2, 34, name, { size = 15, on = name == on, color = if name == on then nil else Look.Muted }, function()
			pick(name)
		end)
	end
	return body
end

type Tile = { id: string, mods: Mods?, name: string, note: string?, noteColor: Color3?, on: boolean, locked: boolean?, onClick: () -> () }

local function tiles(parent: Frame, list: { Tile })
	local into: Instance, first = parent, 170
	if #list > 12 then
		-- More than four rows: they scroll.
		local scroll = Instance.new("ScrollingFrame")
		scroll.Name = "Tiles"
		scroll.BackgroundTransparency = 1
		scroll.BorderSizePixel = 0
		scroll.Position = UDim2.fromOffset(0, 166)
		scroll.Size = UDim2.fromOffset(444, 608)
		scroll.CanvasSize = UDim2.fromOffset(0, math.ceil(#list / 3) * 151)
		scroll.ScrollBarThickness = 6
		scroll.ScrollingDirection = Enum.ScrollingDirection.Y
		scroll.Selectable = false
		scroll.CanvasPosition = scrolled
		scroll.Parent = parent
		scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
			scrolled = scroll.CanvasPosition
		end)
		into, first = scroll, 4
	end
	for index, tile in list do
		local x, y = 16 + (index - 1) % 3 * 139, first + (index - 1) // 3 * 151
		local face = Instance.new("TextButton")
		face.Name = `Tile{tile.id}`
		face.Text = ""
		face.BorderSizePixel = 0
		face.Position, face.Size = UDim2.fromOffset(x, y), UDim2.fromOffset(132, 143)
		face.BackgroundColor3 = if tile.locked then Look.RedBg else Look.Slot
		Components.stroke(face, if tile.on then 3 else 2, if tile.on then Look.Text elseif tile.locked then Look.Red:Lerp(Look.Bg, 0.5) else rarity(tile.id))
		face.Activated:Connect(tile.onClick)
		face.Parent = into
		if Items[tile.id].category == "weapon" then
			picture(face, 6, 22, 120, 66, tile.id, tile.mods, tile.locked)
		else
			picture(face, 22, 10, 88, 78, tile.id, nil, tile.locked)
		end
		text(face, 4, 86, 124, 32, tile.name:upper(), 14, if tile.locked then Look.Red else nil)
		if tile.note then
			text(face, 4, 119, 124, 20, tile.note, 13, tile.noteColor or Look.Muted)
		end
	end
end

-- Under the tiles, or with a picture beside a panel that is full.
local function card(beside: boolean, id: string, kind: string, words: string, head: string, rows: { Row }, foot: string?, price: string, mods: Mods?)
	local up = if beside then 0 else 126 -- without the picture, which the tile above shows already
	local height = 312 - up + #rows * 25 + (if foot then 34 else 10)
	local body = box(stage, if beside then 508 else 110, if beside then 84 else 412, 320, height, Look.Bg, { stroke = Look.Bright, name = "Card" })
	body.Active = true
	box(body, 0, 0, 320, 34, Look.Head)
	text(body, 12, 0, 160, 34, kind:upper(), 15, Look.Muted, Enum.TextXAlignment.Left)
	text(body, 148, 0, 160, 34, Items[id].rarity:upper(), 15, rarity(id), Enum.TextXAlignment.Right)
	text(body, 12, 40, 296, 28, Items[id].name:upper(), 22, nil, Enum.TextXAlignment.Left, true)
	local note = text(body, 12, 70, 296, 38, words, 14, Look.Muted, Enum.TextXAlignment.Left)
	note.TextYAlignment = Enum.TextYAlignment.Top
	if beside then
		picture(body, 60, 112, 200, 122, id)
	end
	box(body, 0, 240 - up, 320, 34, Look.Head)
	text(body, 0, 240 - up, 160, 34, price, 17)
	text(body, 160, 240 - up, 160, 34, string.format("%.1f KG", Inventory.weight({ { uid = 0, id = id, n = 1, mods = mods } })), 17)
	text(body, 12, 280 - up, 296, 24, head, 16, nil, Enum.TextXAlignment.Left, true)
	for index, row in rows do
		local y = 306 - up + (index - 1) * 25
		text(body, 12, y, 150, 24, row.name, 15, Look.Muted, Enum.TextXAlignment.Left)
		local value = if row.to then (if row.from == "" then row.to else `{row.from}  >  {row.to}`) else row.from
		text(body, 140, y, 168, 24, value, 15, if row.to then (if row.good then Look.Green else Look.Red) else nil, Enum.TextXAlignment.Right)
	end
	if foot then
		text(body, 12, height - 34, 296, 28, foot, 14, Look.Orange, Enum.TextXAlignment.Left)
	end
end

type Cell = { label: string, id: string?, on: boolean?, locked: boolean?, onClick: (() -> ())?, clock: number? }

local function strip(cells: { Cell }, action: string, name: string, usable: boolean, onClick: () -> ())
	local row = box(stage, 684, 752, 590, 130, nil, { name = "Strip" })
	for index, cell in cells do
		local face = Instance.new("TextButton")
		face.Name = `Slot{cell.label}`
		face.Text = ""
		face.BorderSizePixel = 0
		face.AutoButtonColor = cell.onClick ~= nil
		face.Position, face.Size = UDim2.fromOffset((index - 1) * 99, 0), UDim2.fromOffset(92, 92)
		face.BackgroundColor3 = Look.Bg
		face.BackgroundTransparency = 0.06
		Components.stroke(face, if cell.on then 3 else 2, if cell.on then Look.Orange elseif cell.locked then Look.Line else Look.Bright)
		if cell.onClick then
			face.Activated:Connect(cell.onClick)
		end
		face.Parent = row
		if cell.id then
			picture(face, 12, 6, 68, 58, cell.id)
		else
			text(face, 0, 8, 92, 56, if cell.locked then "🔒" else "+", if cell.locked then 24 else 36, Look.Muted)
		end
		local label = text(face, 0, 68, 92, 20, if cell.clock then "" else cell.label, 13, if cell.on then Look.Orange elseif cell.id then Look.Text else Look.Muted)
		local at = cell.clock
		if at then
			local function tick()
				local left = at - now()
				label.Text = if left <= 0 then "READY" else long(left)
				label.TextColor3 = if left <= 0 then Look.Green else Look.Text
			end
			tick()
			table.insert(clocks, tick)
		end
	end
	button(row, name, 0, 100, 587, 32, action, { off = not usable }, onClick)
end

type Chip = { id: string, note: string?, bad: boolean? }

local function summary(title: string, over: string, chips: { Chip }, second: { label: string, name: string, onClick: () -> () }?, under: string, value: string, main: string, usable: boolean, onClick: () -> ())
	local body = box(stage, 1366, 556, 258, 300, Look.Bg, { stroke = Look.Line, clear = 0.08, name = "Summary" })
	body.Active = true
	text(body, 4, 8, 250, 32, title:upper(), 22, nil, nil, true)
	text(body, 0, 44, 258, 20, over, 14, Look.Muted)
	local step = if #chips > 4 then 40 else 56
	local left = (258 - #chips * step + step - (step - 4)) / 2
	for index, chip in chips do
		local cell = box(body, left + (index - 1) * step, 70, step - 6, 58, Look.Slot, { stroke = if chip.bad then Look.Red:Lerp(Look.Bg, 0.5) else Look.Line })
		picture(cell, 2, 3, step - 10, if chip.note then 36 else 52, chip.id)
		if chip.note then
			text(cell, 0, 39, step - 6, 18, chip.note, 12, if chip.bad then Look.Red else nil)
		end
	end
	if second then
		button(body, second.name, 16, 138, 226, 32, second.label, {}, second.onClick)
	end
	text(body, 0, 178, 258, 20, under, 14, Look.Muted)
	text(body, 0, 198, 258, 32, value, 21, nil, nil, true)
	button(body, "MainAction", 16, 240, 226, 46, main, { size = 21, on = usable, off = not usable, bold = true }, onClick)
end

local function fittedCells(stack: Types.Stack, on: string?): { Cell }
	local cells: { Cell } = {}
	for _, name in Attachments.slots(stack.id) do
		local slotName: string = name
		table.insert(cells, {
			label = slotName:upper(),
			id = if stack.mods then stack.mods[slotName] else nil,
			on = slotName == on,
			onClick = function()
				toSlot(slotName)
			end,
		})
	end
	return cells
end

local function removeAll(stack: Types.Stack): () -> ()
	return function()
		send("RemovePart", stack.uid, "All")
	end
end

local function chips(stack: Types.Stack): { Chip }
	local list: { Chip } = {}
	for _, name in Parts.Slots do
		local id = if stack.mods then stack.mods[name] else nil
		if id then
			table.insert(list, { id = id })
		end
	end
	return list
end

local function weightOf(stack: Types.Stack): string
	return string.format("%.1f KG", Inventory.weight({ stack }))
end

-- The three pages ---------------------------------------------------------------------------------------------

local function pageGuns()
	local list, chosen = guns(), gun()
	local count = #list
	local body = panel(
		"WEAPON WORKBENCH",
		if count == 0 then "NO GUNS IN YOUR BACKPACK" elseif count == 1 then "1 GUN IN YOUR BACKPACK" else `{count} GUNS IN YOUR BACKPACK`,
		FILTERS,
		filter,
		function(name)
			filter = name
			render()
		end
	)
	text(body, 0, 134, 444, 32, "IN YOUR BACKPACK", 15)
	local entries: { Tile } = {}
	for _, stack in list do
		if table.find(CLASSES[filter], Weapons.Types[stack.id].class) then
			table.insert(entries, {
				id = stack.id,
				mods = stack.mods,
				name = Items[stack.id].name,
				note = `{Attachments.count(stack.mods)} / {#Attachments.slots(stack.id)} PARTS`,
				on = chosen ~= nil and stack.uid == chosen.uid,
				onClick = function()
					gunUid = stack.uid
					render()
				end,
			})
		end
	end
	tiles(body, entries)
	text(body, 0, 692, 444, 24, "Guns in your stash do not show here.", 15, Look.Muted)
	if not chosen then
		local message = box(stage, 716, 330, 440, 150, Look.Bg, { stroke = Look.Bright, clear = 0.05 })
		text(message, 0, 20, 440, 40, "TAKE A GUN OUT OF YOUR STASH", 24, nil, nil, true)
		text(message, 30, 66, 380, 64, "Put a gun in your backpack at your stash, the lockers next door, then come back to customise it.", 16, Look.Muted)
		return
	end
	card(
		false,
		chosen.id,
		Weapons.Types[chosen.id].class,
		`Takes parts in {#Attachments.slots(chosen.id)} places. Pick one below the gun.`,
		"STATS",
		numbers(chosen.id, chosen.mods, chosen.mods, false),
		nil,
		`{money(Inventory.worth(chosen))} ₽`,
		chosen.mods
	)
	strip(fittedCells(chosen, nil), "REMOVE ALL PARTS", "RemoveAll", chosen.mods ~= nil, removeAll(chosen))
	summary(Items[chosen.id].name, "FITTED PARTS", chips(chosen), nil, "WEIGHT", weightOf(chosen), "CHOOSE A SLOT", false, function() end)
end

local function pageSlot(profile: Types.ProfileView, stack: Types.Stack)
	local slots = Attachments.slots(stack.id)
	local labels: { string } = {}
	for _, name in slots do
		table.insert(labels, SHORT[name])
	end
	local fitted = if stack.mods then stack.mods[slot] else nil
	local body = panel(Items[stack.id].name:upper(), slot:upper(), labels, SHORT[slot], function(label)
		toSlot(slots[table.find(labels, label) :: number])
	end)
	text(body, 0, 134, 444, 32, `{slot:upper()} PARTS THAT FIT`, 15)
	local entries: { Tile } = {}
	for _, id in Parts.Order do
		if Parts.Types[id].slot == slot and Attachments.fits(stack.id, id) then
			local n = spare(id)
			table.insert(entries, {
				id = id,
				name = Items[id].name,
				note = if id == fitted then "FITTED" elseif n > 0 then `{n} IN STASH` else `{money(Items[id].price :: number)} ₽`,
				noteColor = if id == fitted then Look.Green elseif n > 0 then Look.Text else Look.Muted,
				on = id == part,
				onClick = function()
					part = id
					render()
				end,
			})
		end
	end
	tiles(body, entries)
	button(body, "AllGuns", 92, 722, 260, 38, "ALL GUNS", { size = 18 }, toGuns)
	strip(fittedCells(stack, slot), "REMOVE ALL PARTS", "RemoveAll", stack.mods ~= nil, removeAll(stack))
	local id = part
	if not id then
		return
	end
	local price = Items[id].price :: number
	local without: Mods? = table.clone(stack.mods or {})
	if fitted == id then
		(without :: Mods)[slot] = nil
	end
	local with = Attachments.with(stack.id, stack.mods, id)
	card(false, id, slot, Parts.Types[id].text, "WHAT CHANGES", numbers(stack.id, without, with, true), Parts.Types[id].fits, `{money(price)} ₽`)
	local n, uid = spare(id)
	local main, usable, act = "FIT PART", true, nil :: (() -> ())?
	if fitted == id then
		main = "REMOVE PART"
		act = function()
			send("RemovePart", stack.uid, slot)
		end
	elseif n > 0 and uid then
		act = function()
			send("FitPart", stack.uid, uid)
		end
	else
		main, usable = `BUY {money(price)} ₽`, profile.rubles >= price
		act = function()
			if send("BuyItems", { { id = id, n = 1 } }) then
				Components.toast(`{Items[id].name} is in your stash`, Look.Green)
			end
		end
	end
	summary(Items[stack.id].name, "FITTED PARTS", chips(stack), {
		label = "CRAFT IT INSTEAD",
		name = "ToCraft",
		onClick = function()
			toCraft(id)
		end,
	}, "WEIGHT", weightOf(stack), main, usable, act :: () -> ())
end

local function pageCraft(profile: Types.ProfileView)
	local tabs = { "ALL" }
	for _, name in Parts.Slots do
		table.insert(tabs, SHORT[name])
	end
	local body = panel("WEAPON WORKBENCH", "CRAFT PARTS", tabs, craftFilter, function(name)
		craftFilter, scrolled = name, Vector2.zero
		render()
	end)
	text(body, 0, 134, 444, 32, "WEAPON PARTS", 15)
	local function locked(id: string): boolean
		return Parts.Types[id].blueprint == true and not profile.blueprints[id]
	end
	local entries: { Tile } = {}
	for _, id in Parts.Order do
		if craftFilter == "ALL" or SHORT[Parts.Types[id].slot] == craftFilter then
			local n = spare(id)
			table.insert(entries, {
				id = id,
				name = Items[id].name,
				note = if locked(id) then "NEEDS BLUEPRINT" elseif n > 0 then `{n} IN STASH` else nil,
				noteColor = if locked(id) then Look.Red else nil,
				locked = locked(id),
				on = id == part,
				onClick = function()
					part = id
					render()
				end,
			})
		end
	end
	tiles(body, entries)

	local cells: { Cell } = {}
	for index = 1, Parts.QueueSize do
		local job = profile.crafting[index]
		table.insert(cells, {
			label = if index > profile.craftSlots then `LOCKED {index}` else `FREE {index}`,
			id = if job then job.id else nil,
			on = index == 1 and job ~= nil,
			clock = if job then job.doneAt else nil,
			locked = index > profile.craftSlots and not job,
		})
	end
	strip(cells, "CLAIM ALL", "ClaimAll", ready() > 0, function()
		send("ClaimParts")
	end)

	local id = part or Parts.Order[1]
	local config = Parts.Types[id]
	card(true, id, config.slot, config.text, "WHAT CHANGES", effects(id), config.fits, `{money(Items[id].price :: number)} ₽`)
	local needs: { Chip } = {}
	local enough = true
	for _, need in config.needs do
		local have = Attachments.owned(profile.stash, need.id)
		enough = enough and have >= need.n
		table.insert(needs, { id = need.id, note = if need.kept then (if have >= need.n then "HAVE" else "NEED") else `{have} / {need.n}`, bad = have < need.n })
	end
	local full = #profile.crafting >= profile.craftSlots
	local main = if locked(id) then "NO BLUEPRINT" elseif full then "QUEUE FULL" elseif not enough then "NO MATERIALS" else "CRAFT"
	summary(Items[id].name, "REQUIRED MATERIALS", needs, nil, "CRAFT TIME", long(config.seconds), main, main == "CRAFT", function()
		send("CraftPart", id)
	end)
end

-- Skins and charms for the gun on the table. Looks only.
local function pageLooks(profile: Types.ProfileView, stack: Types.Stack)
	local kind = if looksTab == "SKINS" then "skin" else "charm"
	local body = panel("SKINS & CHARMS", string.upper(Items[stack.id].name), { "CHARMS", "SKINS" }, looksTab, function(name)
		looksTab = name
		render()
	end)
	local worn = (if kind == "skin" then profile.shop.skins else profile.shop.charms)[stack.id]
	local owned = {}
	for key, thing in Shop.Cosmetics do
		local skin = Skins[key]
		if thing.kind == kind and profile.shop.owned[key] and not (skin and skin.weapon and skin.weapon ~= stack.id) then
			table.insert(owned, key)
		end
	end
	table.sort(owned)
	local list = Instance.new("ScrollingFrame")
	list.Name = "Owned"
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.Position = UDim2.fromOffset(0, 140)
	list.Size = UDim2.fromOffset(444, 540)
	list.CanvasSize = UDim2.fromOffset(0, #owned * 56)
	list.ScrollBarThickness = 6
	list.Selectable = false
	list.Parent = body
	for index, key in owned do
		local on = worn == key
		local name = Shop.Cosmetics[key].name
		button(list, `Look{key}`, 8, (index - 1) * 56, 424, 48, if on then `{name}  ·  ON ✓` else name, { size = 18, on = on, color = Theme.Rarity[Shop.Cosmetics[key].rarity] }, function()
			send("EquipCosmetic", `{kind}:{stack.id}`, if on then "" else key)
		end)
	end
	if #owned == 0 then
		local words = if kind == "skin" and next(Skins) == nil
			then "Weapon skins are coming soon."
			else `No {kind}s yet. Get them in the SHOP.`
		text(body, 30, 180, 384, 60, words, 18, Look.Muted)
	end
	button(body, "AllGuns", 92, 722, 260, 38, "ALL GUNS", { size = 18 }, toGuns)
end

function render()
	if not shown then
		return
	end
	local profile = State.profile
	if not profile then
		return
	end
	table.clear(clocks)
	wasReady = ready()
	local stack = gun()
	gunUid = if stack then stack.uid else nil
	if mode == "Slot" and (not stack or not table.find(Attachments.slots(stack.id) :: any, slot)) then
		mode, part = "Guns", nil
	end
	Components.rebuild(stage, function()
		top(profile)
		if mode == "Craft" then
			pageCraft(profile)
		elseif mode == "Looks" and stack then
			pageLooks(profile, stack)
		elseif mode == "Slot" and stack then
			pageSlot(profile, stack)
		else
			pageGuns()
		end
		local key = if UserInputService.KeyboardEnabled then "[H]  " else ""
		button(stage, "CloseWorkbench", 48, 881, 210, 42, `{key}BACK TO HUB`, { size = 18 }, Workbench.close)
		if stack and mode ~= "Looks" then
			button(stage, "OpenLooks", 270, 881, 222, 42, "SKINS & CHARMS", { size = 18 }, function()
				mode, part = "Looks", nil
				render()
			end)
		end
	end)
	layGun()
end

local function setShown(on: boolean)
	if on == shown then
		return
	end
	shown = on
	gui.Enabled = on
	State.set("bench", on)
	ProximityPromptService.Enabled = not on
	local camera = workspace.CurrentCamera
	if on then
		look = camera.CFrame
		BenchGun.open(camera.CFrame)
		render()
		local first = stage:FindFirstChildWhichIsA("GuiButton", true)
		if first then
			Components.focus(first)
		end
	else
		BenchGun.close()
		Components.unfocus(stage)
		if look then
			camera.CFrame = look -- the camera script goes on from here
		end
	end
	onChange()
end

function Workbench.isOpen(): boolean
	return shown
end

function Workbench.close()
	setShown(false)
end

function Workbench.open()
	if State.place ~= "Lobby" or State.travel or shown then
		return
	end
	mode, filter, part = "Guns", "ALL", nil
	setShown(true)
end

function Workbench.start(changed: () -> ())
	onChange = changed
	gui = Instance.new("ScreenGui")
	gui.Name = "HotzoneWorkbench"
	gui.DisplayOrder = 6
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ScreenInsets = Enum.ScreenInsets.None
	gui.Enabled = false
	stage = Instance.new("Frame")
	stage.Name = "Stage"
	stage.BackgroundTransparency = 1
	stage.AnchorPoint = Vector2.new(0, 0)
	stage.Size = UDim2.fromOffset(WIDE, HIGH)
	stage.Parent = gui
	local scale = Instance.new("UIScale")
	scale.Parent = stage
	local function fit()
		local size = gui.AbsoluteSize
		local factor = math.max(0.2, math.min(size.X / WIDE, size.Y / HIGH))
		scale.Scale = factor
		stage.Position = UDim2.fromOffset((size.X - WIDE * factor) / 2, (size.Y - HIGH * factor) / 2)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	gui.Parent = (Components.playerGui :: any)
	fit()

	State.changed("profile", function()
		received = os.clock()
		if not busy then
			render()
		end
	end)
	State.changed("place", Workbench.close)
	State.changed("travel", Workbench.close)
	UserInputService.InputBegan:Connect(function(input, processed)
		if shown and not processed and (input.KeyCode == Enum.KeyCode.H or input.KeyCode == Enum.KeyCode.ButtonB) then
			Workbench.close()
		end
	end)
end

function Workbench.update(dt: number)
	if not shown then
		return
	end
	BenchGun.update(dt)
	ticked += dt
	if ticked < 0.5 then
		return
	end
	ticked = 0
	if ready() ~= wasReady then
		render() -- something is finished
	end
	for _, tick in clocks do
		tick()
	end
end

Workbench.FieldOfView = BenchGun.FieldOfView

return Workbench
