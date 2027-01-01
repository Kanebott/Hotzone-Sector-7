--!strict
-- The two traders of the trading post. Magpie buys what the player carries: things go on a tray first, and only holding the button sells
-- them. Anvil sells equipment, which goes into the backpack, or into the stash when the backpack cannot take it. Drawn like the other full-screen menus; the camera looks over the counter.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Attachments = require(ReplicatedStorage.Shared.Logic.Attachments)
local Inventory = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../../Controllers/State")
local Components = require("../Components")
local Look = require("../TacticalTheme")
local Theme = require("../Theme")
local Kit = require("../Menu/Kit")
local Lines = require("./Lines")

export type Counter = "Sell" | "Buy"
type Tab = { name: string, has: (id: string) -> boolean }
-- One line on the tray or on the order. `key` is a stash uid as text, or the id of an item for sale.
type Row = { key: string, id: string, n: number, each: number, step: number }
type Tile = { key: string, id: string, name: string, note: string, on: boolean }

local HOLD_SECONDS = 0.9
local AMMO_PACK = 30 -- rounds per press at Anvil's counter
local MOST = 60 -- of one thing in one order; the server allows no more
local RARE = { Rare = true, Legendary = true }

local function ofCategory(...: string): (id: string) -> boolean
	local set: { [string]: boolean } = {}
	for _, name in { ... } do
		set[name] = true
	end
	return function(id)
		return set[Items[id].category] == true
	end
end
local function melee(id: string): boolean
	return Items[id].category == "weapon" and Weapons.Types[id].class == "Melee"
end
local function all(): boolean
	return true
end

local TABS: { [string]: { Tab } } = {
	Sell = {
		{ name = "ALL", has = all },
		{ name = "LOOT", has = ofCategory("valuable", "artifact", "blueprint", "tool") },
		{ name = "GEAR", has = ofCategory("weapon", "armor", "headgear", "mask", "backpack", "attachment") },
		{ name = "SUPPLIES", has = ofCategory("ammo", "medicine", "radaway", "filter") },
	},
	Buy = {
		{ name = "ALL", has = all },
		{
			name = "GUNS",
			has = function(id)
				return Items[id].category == "ammo" or Items[id].category == "weapon" and not melee(id)
			end,
		},
		{ name = "MELEE", has = melee },
		{ name = "WEAR", has = ofCategory("armor", "headgear", "mask", "backpack", "filter") },
		{ name = "MEDS", has = ofCategory("medicine", "radaway") },
	},
}
local ORDER = { "weapon", "ammo", "armor", "headgear", "mask", "filter", "backpack", "medicine", "radaway" }

local Post = {}
Post.FieldOfView = 44

local gui: ScreenGui
local canvas: Frame
local onChange: () -> ()
local shown: Counter?
local tab = 1
local chosen: { { key: string, n: number } } = {} -- in the order they were put down
local line = ""
local busy = false
local scrolled = Vector2.zero
local look: CFrame? -- of the camera before the menu opened
local fill: Frame? -- in the sell button, grows while it is held
local held: number? -- seconds
local render: () -> ()

local function money(value: number): string
	local grouped = tostring(math.floor(math.abs(value))):reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return if grouped:sub(1, 1) == "," then grouped:sub(2) else grouped
end

-- Everything Anvil has. Weapon parts are bought at the workbench only.
local stock: { string } = {}
for id, item in Items do
	if item.price and item.category ~= "attachment" then
		table.insert(stock, id)
	end
end
table.sort(stock, function(a, b)
	local left, right = table.find(ORDER, Items[a].category) or 99, table.find(ORDER, Items[b].category) or 99
	if left ~= right then
		return left < right
	end
	local first, second = Items[a].price :: number, Items[b].price :: number
	return if first == second then a < b else first > second
end)

-- What the player carries and has not put on the tray yet ---------------------------------------------------------

local function carried(profile: Types.ProfileView): { Types.Stack }
	local list = {}
	for _, uid in profile.loadout do
		local stack = Inventory.find(profile.stash, uid)
		if stack then
			table.insert(list, stack)
		end
	end
	return list
end

local function amount(key: string): number
	for _, entry in chosen do
		if entry.key == key then
			return entry.n
		end
	end
	return 0
end

local function setAmount(key: string, n: number)
	for index, entry in chosen do
		if entry.key == key then
			if n > 0 then
				entry.n = n
			else
				table.remove(chosen, index)
			end
			return
		end
	end
	if n > 0 then
		table.insert(chosen, { key = key, n = n })
	end
end

local function rows(profile: Types.ProfileView): { Row }
	local list: { Row } = {}
	for _, entry in chosen do
		if shown == "Sell" then
			local stack = Inventory.find(profile.stash, tonumber(entry.key) :: number)
			if stack then
				table.insert(list, { key = entry.key, id = stack.id, n = entry.n, each = Inventory.worth(stack), step = 1 })
			end
		else
			local step = if Items[entry.key].category == "ammo" then AMMO_PACK else 1
			table.insert(list, { key = entry.key, id = entry.key, n = entry.n, each = Items[entry.key].price :: number, step = step })
		end
	end
	return list
end

local function sum(list: { Row }): number
	local total = 0
	for _, row in list do
		total += row.each * row.n
	end
	return total
end

-- Things that left the backpack also leave the tray.
local function tidy(profile: Types.ProfileView)
	if shown ~= "Sell" then
		return
	end
	for index = #chosen, 1, -1 do
		local uid = tonumber(chosen[index].key) :: number
		local stack = if table.find(profile.loadout, uid) then (Inventory.find(profile.stash, uid)) else nil
		if stack then
			chosen[index].n = math.min(chosen[index].n, stack.n)
		else
			table.remove(chosen, index)
		end
	end
end

-- Actions -------------------------------------------------------------------------------------------------------

local function finish()
	local profile = State.profile
	if busy or not profile or #chosen == 0 then
		return
	end
	local total = sum(rows(profile))
	local list: { any } = {}
	for _, entry in chosen do
		table.insert(list, if shown == "Sell" then { uid = tonumber(entry.key), n = entry.n } else { id = entry.key, n = entry.n })
	end
	busy = true
	local selling = shown == "Sell"
	local done, where = Components.request(if selling then "SellItems" else "BuyItems", list)
	busy = false
	if done then
		table.clear(chosen)
		line = if selling then Lines.sold else Lines.bought
		local bought = if where == "AllStash"
			then "Backpack full. It is in your stash"
			elseif where == "PartStash" then "Backpack full. Some of it is in your stash"
			else "It is in your backpack"
		Components.toast(if selling then `Sold for {money(total)} ₽` else bought, if where then Look.Orange else Theme.Green)
	end
	render()
end

local function press(tile: Tile)
	local profile = State.profile
	if busy or not profile then
		return
	end
	held = nil
	if shown == "Sell" then
		-- The whole stack; the row on the tray gives single ones back.
		local stack = Inventory.find(profile.stash, tonumber(tile.key) :: number)
		if stack then
			setAmount(tile.key, stack.n)
		end
	else
		setAmount(tile.key, math.min(amount(tile.key) + (if Items[tile.id].category == "ammo" then AMMO_PACK else 1), MOST))
	end
	line = Lines.about(shown :: Counter, tile.id)
	render()
end

-- Drawing -------------------------------------------------------------------------------------------------------

local function middle(parent: Instance, x: number, y: number, w: number, h: number, value: string, size: number, color: Color3?, align: Enum.TextXAlignment?): TextLabel
	local label = Kit.text(parent, x, y, value, size, color, "Left", w)
	label.Size = UDim2.fromOffset(w, h)
	label.TextXAlignment = align or Enum.TextXAlignment.Center
	label.TextYAlignment = Enum.TextYAlignment.Center
	return label
end

local function panel(x: number, title: string, band: string): Frame
	local body = Kit.rect(canvas, x, 84, 444, 778, Look.Panel, Look.Line)
	body.BackgroundTransparency = 0.04
	body.Active = true
	Kit.rect(body, 0, 0, 444, 50, Look.Head)
	middle(body, 0, 0, 444, 50, title, 25)
	Kit.rect(body, 2, 52, 440, 40, Color3.fromRGB(27, 22, 16))
	middle(body, 0, 52, 444, 40, band, 19, Look.Orange)
	return body
end

local function goods(body: Frame, list: { Tile }, hint: string)
	local tabs = TABS[shown :: Counter]
	local width = 440 / #tabs
	for index, entry in tabs do
		Kit.button(body, `Tab{entry.name}`, 2 + (index - 1) * width, 95, width - 2, 34, entry.name, if index == tab then "on" else "plain", function()
			tab, scrolled = index, Vector2.zero
			render()
		end)
	end
	middle(body, 0, 134, 444, 28, hint, 15)
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = "Goods"
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.Position = UDim2.fromOffset(12, 162)
	scroll.Size = UDim2.fromOffset(426, 608)
	local lines = math.max(4, math.ceil(#list / 3))
	scroll.CanvasSize = UDim2.fromOffset(0, lines * 152)
	scroll.ScrollBarThickness = 6
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.Selectable = false
	scroll.CanvasPosition = scrolled
	scroll.Parent = body
	scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		scrolled = scroll.CanvasPosition
	end)
	for index = 1, lines * 3 do
		local x, y = 4 + (index - 1) % 3 * 139, 4 + (index - 1) // 3 * 152
		local tile = list[index]
		if tile then
			local face = Kit.button(scroll, `Tile{tile.key}`, x, y, 132, 144, "", "plain", function()
				press(tile)
			end).face
			face.BackgroundColor3 = Look.Slot
			local stroke = face:FindFirstChildOfClass("UIStroke") :: UIStroke
			stroke.Color = if tile.on then Look.Text else Theme.Rarity[Items[tile.id].rarity]
			stroke.Thickness = if tile.on then 3 else 2
			Kit.picture(face, 10, 8, 112, 80, tile.id, Items[tile.id].name)
			middle(face, 3, 88, 126, 34, tile.name, 14)
			middle(face, 3, 121, 126, 18, tile.note, 13, Look.Orange)
		else
			Kit.rect(scroll, x, y, 132, 144, Look.Slot, Look.Line)
		end
	end
end

local function rowsOf(body: Frame, list: { Row })
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = "Rows"
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.Position = UDim2.fromOffset(12, 102)
	scroll.Size = UDim2.fromOffset(426, 308)
	scroll.CanvasSize = UDim2.fromOffset(0, #list * 76)
	scroll.ScrollBarThickness = 6
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.Selectable = false
	scroll.Parent = body
	for index, row in list do
		local item = Items[row.id]
		local frame = Kit.rect(scroll, 4, 4 + (index - 1) * 76, 412, 68, Look.Slot, Theme.Rarity[item.rarity])
		frame.Name = `Row{row.key}`
		Kit.picture(frame, 6, 5, 70, 58, row.id, item.name)
		middle(frame, 84, 8, 200, 28, item.name:upper(), 17, nil, Enum.TextXAlignment.Left)
		middle(frame, 84, 36, 160, 20, `{row.n} x {money(row.each)}`, 14, Look.Muted, Enum.TextXAlignment.Left)
		middle(frame, 206, 20, 78, 28, money(row.each * row.n), 20, nil, Enum.TextXAlignment.Right)
		if row.n > row.step then
			Kit.button(frame, `Less{row.key}`, 294, 13, 42, 42, "-", "plain", function()
				setAmount(row.key, row.n - row.step)
				render()
			end)
		end
		Kit.button(frame, `Remove{row.key}`, 344, 13, 42, 42, "×", "plain", function()
			setAmount(row.key, 0)
			render()
		end)
	end
end

local function note(body: Frame, y: number, value: string, color: Color3)
	middle(body, 20, y, 404, 22, value, 15, color, Enum.TextXAlignment.Left)
end

-- The sum and the two buttons under it. `sign` is + for money the player gets.
local function account(body: Frame, profile: Types.ProfileView, label: string, sign: number, total: number, clear: string, main: string)
	Kit.rect(body, 16, 506, 412, 1, Look.Line)
	middle(body, 20, 516, 200, 36, label, 16, Look.Muted, Enum.TextXAlignment.Left)
	middle(body, 200, 516, 224, 36, `{if sign > 0 then "+" else "-"} {money(total)} ₽`, 28, if sign > 0 then Look.Green else Look.Orange, Enum.TextXAlignment.Right)
	local after = profile.rubles + sign * total
	middle(body, 20, 560, 200, 30, "MONEY AFTER", 16, Look.Muted, Enum.TextXAlignment.Left)
	middle(body, 200, 560, 224, 30, `{if after < 0 then "-" else ""}{money(after)} ₽`, 18, if after < 0 then Look.Red else nil, Enum.TextXAlignment.Right)
	local usable = #chosen > 0 and after >= 0
	Kit.button(body, "Clear", 16, 612, 412, 40, clear, "plain", function()
		table.clear(chosen)
		render()
	end).setEnabled(#chosen > 0)
	local button = Kit.button(body, main, 16, 672, 412, 62, "", if sign > 0 then "green" else "on", function()
		if shown == "Buy" then
			finish()
		end
	end)
	button.setEnabled(usable)
	local face = button.face
	fill = nil
	if sign > 0 and usable then
		local bar = Kit.rect(face, 0, 0, 0, 62, Color3.fromRGB(61, 106, 53))
		bar.Name = "Fill"
		fill = bar
		face.AutoButtonColor = false
		local function stop()
			held = nil
		end
		face.MouseButton1Down:Connect(function()
			held = 0
		end)
		face.MouseButton1Up:Connect(stop)
		face.MouseLeave:Connect(stop)
	end
	local words = if sign > 0 then "HOLD TO SELL" elseif after < 0 then "NOT ENOUGH MONEY" else "BUY"
	local key = if UserInputService.KeyboardEnabled and usable then "[E]   " else ""
	middle(face, 0, 0, 412, 62, key .. words, 24, if usable then Look.Text else Look.Muted)
end

local function pageSell(profile: Types.ProfileView)
	local bag = carried(profile)
	local tiles: { Tile } = {}
	for _, stack in bag do
		local key = tostring(stack.uid)
		local left = stack.n - amount(key)
		if left > 0 and TABS.Sell[tab].has(stack.id) then
			local worth = Inventory.worth(stack)
			table.insert(tiles, {
				key = key,
				id = stack.id,
				name = Items[stack.id].name:upper() .. (if left > 1 then ` x{left}` else ""),
				note = if left > 1 then `{money(worth)} EACH` else `{money(worth)} ₽`,
				on = false,
			})
		end
	end
	goods(panel(48, "YOUR BACKPACK", if #bag == 0 then "NOTHING TO SELL" else "STASH ITEMS ARE NOT SHOWN"), tiles, if #tiles > 0 then "CLICK TO PUT ON THE TRAY" else "")
	if #bag == 0 then
		local message = Kit.rect(canvas, 1182, 330, 440, 170, Look.Bg, Look.Bright)
		message.BackgroundTransparency = 0.05
		middle(message, 0, 18, 440, 40, "YOUR BACKPACK IS EMPTY", 24)
		middle(message, 30, 62, 380, 90, "Go to your stash, move what you want to sell from your stash into your backpack, then come back.", 17, Look.Muted)
		return
	end
	local list = rows(profile)
	local body = panel(1180, "ON THE TRAY", if #list == 0 then "EMPTY" elseif #list == 1 then "1 ITEM" else `{#list} ITEMS`)
	rowsOf(body, list)
	local rare, parts = 0, 0
	for _, row in list do
		rare += if RARE[Items[row.id].rarity] then 1 else 0
		local stack = Inventory.find(profile.stash, tonumber(row.key) :: number)
		parts += if stack then Attachments.count(stack.mods) else 0
	end
	if rare > 0 then
		note(body, 424, if rare == 1 then "1 rare item is on the tray" else `{rare} rare items are on the tray`, Look.Orange)
	end
	if parts > 0 then
		note(body, 448, "The parts on the gun are sold with it", Look.Orange)
	end
	note(body, 472, if #list == 0 then "Pick something from your backpack" else "Nothing is sold until you hold the button", Look.Muted)
	account(body, profile, "YOU GET", 1, sum(list), "TAKE EVERYTHING BACK", "HoldToSell")
end

local function pageBuy(profile: Types.ProfileView)
	local tiles: { Tile } = {}
	for _, id in stock do
		if TABS.Buy[tab].has(id) then
			table.insert(tiles, {
				key = id,
				id = id,
				name = Items[id].name:upper(),
				note = `{money(Items[id].price :: number)} {if Items[id].category == "ammo" then "EACH" else "₽"}`,
				on = amount(id) > 0,
			})
		end
	end
	goods(panel(48, "EQUIPMENT", `{#stock} ITEMS IN STOCK`), tiles, "CLICK TO ADD TO YOUR ORDER")
	local list = rows(profile)
	local body = panel(1180, "YOUR ORDER", if #list == 0 then "EMPTY" elseif #list == 1 then "1 ITEM" else `{#list} ITEMS`)
	rowsOf(body, list)
	note(body, 448, "To your backpack. If full, to your stash", Look.Muted)
	note(body, 472, "Weapon parts are at the arsenal workbench", Look.Muted)
	account(body, profile, "YOU PAY", -1, sum(list), "CLEAR THE ORDER", "BuyOrder")
end

function render()
	local profile = State.profile
	if not shown or not profile then
		return
	end
	tidy(profile)
	held = nil
	local selling = shown == "Sell"
	Components.rebuild(canvas, function()
		-- Runs on to both sides on wide screens.
		Kit.rect(canvas, -1500, 0, Kit.WIDTH + 3000, 62, Look.Bg).BackgroundTransparency = 0.05
		Kit.text(canvas, 48, 6, "HOTZONE", 26)
		Kit.text(canvas, 48, 38, "S E C T O R  7", 12, Look.Orange)
		local name = Kit.rect(canvas, 214, 0, 250, 62, Look.TabActive)
		middle(name, 0, 0, 250, 60, if selling then "SELL TO MAGPIE" else "BUY FROM ANVIL", 20)
		Kit.rect(name, 0, 59, 250, 3, Look.Text)
		middle(canvas, 488, 0, 400, 62, if selling then "Buys anything you carry" else "Weapons, armour and supplies", 18, Look.Muted, Enum.TextXAlignment.Left)
		middle(canvas, 1384, 0, 240, 62, `{money(profile.rubles)} ₽`, 24, nil, Enum.TextXAlignment.Right).Name = "Money"
		if selling then
			pageSell(profile)
		else
			pageBuy(profile)
		end
		local speech = Kit.rect(canvas, 544, 782, 584, 76, Look.Bg, Look.Line)
		speech.BackgroundTransparency = 0.08
		Kit.text(speech, 20, 10, if selling then "MAGPIE" else "ANVIL", 16, Look.Orange)
		middle(speech, 20, 30, 544, 40, `"{line}"`, 19, nil, Enum.TextXAlignment.Left)
		local key = if UserInputService.KeyboardEnabled then "[H]  " else ""
		Kit.button(canvas, "ClosePost", 48, 881, 210, 42, `{key}BACK TO HUB`, "plain", Post.close)
	end)
end

-- Camera --------------------------------------------------------------------------------------------------------

-- Where the camera stands and what it looks at.
local function view(counter: Counter): CFrame?
	local lobby = workspace:FindFirstChild("Lobby")
	local markers = lobby and lobby:FindFirstChild("Markers")
	local folder = markers and markers:FindFirstChild(`{counter}View`)
	local eye = folder and folder:FindFirstChild("Eye") :: BasePart?
	local aim = folder and folder:FindFirstChild("Aim") :: BasePart?
	return if eye and aim then CFrame.lookAt(eye.Position, aim.Position) else nil
end

-- Every frame after the first person camera.
function Post.camera(): CFrame?
	local at = if shown then view(shown) else nil
	if not at then
		return nil
	end
	-- The player stands where the camera is.
	local character = Players.LocalPlayer.Character
	local limbs: { Instance } = if character then character:GetDescendants() else {}
	for _, limb in limbs do
		if limb:IsA("BasePart") then
			limb.LocalTransparencyModifier = 1
		end
	end
	return at
end

-- Open and close ------------------------------------------------------------------------------------------------

function Post.isOpen(): boolean
	return shown ~= nil
end

function Post.close()
	if not shown then
		return
	end
	shown, held = nil, nil
	table.clear(chosen)
	gui.Enabled = false
	State.set("bench", false)
	ProximityPromptService.Enabled = true
	Components.unfocus(canvas)
	if look then
		workspace.CurrentCamera.CFrame = look -- the camera script goes on from here
	end
	onChange()
end

function Post.open(counter: Counter)
	local profile = State.profile
	if State.place ~= "Lobby" or State.travel or shown or not profile then
		return
	end
	shown, tab, scrolled = counter, 1, Vector2.zero
	table.clear(chosen)
	line = if counter == "Buy" then Lines.welcomeBuy elseif #carried(profile) == 0 then Lines.empty else Lines.welcomeSell
	look = workspace.CurrentCamera.CFrame
	gui.Enabled = true
	State.set("bench", true)
	ProximityPromptService.Enabled = false
	render()
	local first = canvas:FindFirstChildWhichIsA("GuiButton", true)
	if first then
		Components.focus(first)
	end
	onChange()
end

function Post.start(changed: () -> ())
	onChange = changed
	canvas, gui = Kit.screen("HotzonePost", 6)
	gui.ScreenInsets = Enum.ScreenInsets.None
	canvas.BackgroundTransparency = 1
	gui.Enabled = false
	State.changed("profile", function()
		if shown and not busy then
			render()
		end
	end)
	State.changed("place", Post.close)
	State.changed("travel", Post.close)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not shown or processed then
			return
		end
		local code = input.KeyCode
		if code == Enum.KeyCode.H or code == Enum.KeyCode.ButtonB then
			Post.close()
		elseif code == Enum.KeyCode.E or code == Enum.KeyCode.ButtonX then
			if shown == "Buy" then
				finish()
			elseif fill then
				held = 0
			end
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.E or input.KeyCode == Enum.KeyCode.ButtonX then
			held = nil
		end
	end)
end

function Post.update(dt: number)
	local bar, time = fill, held
	if not shown or not bar then
		return
	end
	if time then
		time += dt
		held = time
	end
	bar.Size = UDim2.fromOffset(math.floor(412 * math.clamp((time or 0) / HOLD_SECONDS, 0, 1)), 62)
	if time and time >= HOLD_SECONDS then
		held = nil
		finish()
	end
end

return Post
