--!strict
-- Loot window of an opened container, laid out like the inventory: the container, the backpack and the picked item.
-- Click to look at an item, shift+click or drag it into the backpack, or take everything at once.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Containers = require(ReplicatedStorage.Shared.Config.Containers)
local Game = require(ReplicatedStorage.Shared.Config.Game)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Components = require("./Components")
local ContextMenu = require("./ContextMenu")
local ItemActions = require("./ItemActions")
local Theme = require("./TacticalTheme")
local Kit = require("./Menu/Kit")
local Parts = require("./Menu/Parts")
local Split = require("./Menu/Split")
local Inventory = require("./Menu/Inventory")

local CELL = 101
local DRAG_FROM = 8 -- screen pixels before a press becomes a drag

local Loot = {}

-- An item of the container or of the backpack; both number their stacks on their own.
type Pick = { uid: number, bag: boolean }
type Press = { uid: number, input: InputObject, start: Vector2 }

local canvas: Frame
local gui: ScreenGui
local takeAll: Components.Button?
local bagPanel: Frame?
local scrolls: { ScrollingFrame } = {}
local scrolled: { [string]: Vector2 } = {}

local view: Types.ContainerView?
local dismissed: number?
local openedAt: Vector3?
local selected: Pick?
local press: Press?
local ghost: Frame?

local function drop()
	press = nil
	if ghost then
		ghost:Destroy()
		ghost = nil
	end
	for _, scroll in scrolls do
		scroll.ScrollingEnabled = true
	end
end

local function hide()
	drop()
	ContextMenu.close()
	gui.Enabled = false
	openedAt = nil
	Components.unfocus(canvas)
end

function Loot.close()
	Split.close()
	if view then
		dismissed = view.id
	end
	hide()
end

function Loot.isOpen(): boolean
	return gui.Enabled
end

local function take(uid: number)
	if view then
		Components.request("TakeLoot", view.id, uid)
	end
end

local draw: () -> ()

local function grid(panel: Frame, name: string, y: number, columns: number, visible: number, count: number): (ScrollingFrame, number)
	local rows = math.max(visible, math.ceil(count / columns))
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = name
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.Position = UDim2.fromOffset(12, y)
	scroll.Size = UDim2.fromOffset(columns * CELL + 8, visible * CELL)
	scroll.CanvasSize = UDim2.fromOffset(0, rows * CELL)
	scroll.ScrollBarThickness = 6
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.Selectable = false
	scroll.CanvasPosition = scrolled[name] or Vector2.zero
	scroll.Parent = panel
	scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		scrolled[name] = scroll.CanvasPosition
	end)
	table.insert(scrolls, scroll)
	return scroll, rows * columns
end

local function pickLoot(uid: number)
	if Parts.shiftHeld() then
		take(uid)
		return
	end
	selected = { uid = uid, bag = false }
	draw()
end

local function pickBag(uid: number)
	selected = { uid = uid, bag = true }
	draw()
end

local function details(stack: Types.Stack?)
	local panel = Kit.panel(canvas, 1132, 91, 395, 724, "ITEM")
	local close = Kit.button(panel, "CloseLoot", 341, 3, 50, 36, "X", "red", Loot.close)
	close.face.Modal = true -- frees a locked mouse while the window is open
	local chosen = selected
	if not stack or not chosen then
		local help = "Click an item to look at it.\n\nShift+click it, or drag it onto your backpack, to take it."
		Kit.text(panel, 24, 66, help, 22, Theme.Muted, "Left", 346).Size = UDim2.fromOffset(346, 260)
		return
	end
	local item = Items[stack.id]
	Kit.picture(panel, 60, 54, 275, 184, stack.id, item.name)
	Kit.text(panel, 24, 248, string.upper(item.name), 30, Theme.Text, "Left", 346).Size = UDim2.fromOffset(346, 72)
	local lines = {
		string.upper(item.category),
		string.format("%.1f KG", Stacks.weight({ stack })),
		`WORTH {Kit.money(Stacks.worth(stack) * stack.n)} ₽`,
	}
	local condition = Components.condition(stack)
	if condition then
		table.insert(lines, string.upper(condition))
	end
	for index, line in lines do
		Kit.text(panel, 24, 328 + (index - 1) * 30, line, 22, Theme.Muted)
	end
	if not chosen.bag then
		local uid = stack.uid
		Kit.button(panel, "Take", 24, 652, 347, 56, "TAKE", "green", function()
			take(uid)
		end)
	end
end

local function contents(container: Types.ContainerView, run: Types.RunView?)
	-- Blocks clicks into the world around the panels too.
	local shade = Kit.rect(canvas, -1500, -900, Kit.WIDTH + 3000, Kit.HEIGHT + 1800, Theme.Bg)
	shade.Name = "Shade"
	shade.BackgroundTransparency = 0.4
	shade.Active = true

	local kind = Containers.Types[container.type] or (Containers.Special :: any)[container.type]
	local box = Kit.panel(canvas, 144, 91, 428, 724, string.upper(if kind then kind.name else "Container"))
	-- Under the shelves: container names can be too long to share the title bar with it.
	Parts.value(box, 428, container.items, 620)
	local shelves, places = grid(box, "Loot", 52, 4, 5, #container.items)
	for index = 1, places do
		local stack = container.items[index]
		local x = (index - 1) % 4 * CELL
		local slot = Parts.slot(shelves, x, (index - 1) // 4 * CELL, CELL, CELL, stack, nil, pickLoot) :: GuiObject
		if stack then
			local uid = stack.uid
			slot.Name = `Loot{uid}`
			-- Right click: use or drop.
			;(slot :: TextButton).MouseButton2Click:Connect(function()
				ItemActions.loot(container.id, stack)
			end)
			local marked = selected
			if marked and not marked.bag and marked.uid == uid then
				Kit.rect(slot, 3, 3, CELL - 6, CELL - 6, nil, Theme.Orange)
			end
			slot.InputBegan:Connect(function(input)
				local type = input.UserInputType
				if type == Enum.UserInputType.MouseButton1 or type == Enum.UserInputType.Touch then
					press = { uid = uid, input = input, start = Vector2.new(input.Position.X, input.Position.Y) }
				end
			end)
		end
	end
	if #container.items == 0 then
		Kit.text(box, 214, 290, "EMPTY", 34, Theme.Muted, "Center", 300)
	end
	local all = Kit.button(box, "TakeAll", 12, 660, 404, 52, "LOOT ALL", "green", function()
		take(0)
	end)
	all.setEnabled(#container.items > 0)
	takeAll = { face = all.face } :: any

	local items = if run then run.items else {}
	local worn, rest = Inventory.sort(items)
	local bag = Kit.panel(canvas, 588, 91, 528, 724, "BACKPACK")
	bag.Name = "BackpackPanel"
	bagPanel = bag
	Parts.value(bag, 528, items)
	local chosen = if selected and selected.bag then selected.uid else nil
	local function menu(holder: GuiObject, held: Types.Stack?)
		if held and holder:IsA("TextButton") then
			holder.MouseButton2Click:Connect(function()
				ItemActions.carried(held, Loot.close, function()
					Split.open(held.uid)
					draw()
				end)
			end)
		end
	end
	local NARROW = CELL * 5 // 6 -- six places in the width of five cells
	for index, entry in { { "headgear", "HEAD" }, { "mask", "MASK" }, { "armor", "ARMOR" }, { "backpack", "PACK" }, { "primary", "PRIMARY" }, { "holster", "HOLSTER" } } do
		menu(Parts.slot(bag, 12 + (index - 1) * NARROW, 52, NARROW, 132, worn[entry[1]], chosen, pickBag, entry[2], "EMPTY"), worn[entry[1]])
	end
	local scroll, cells = grid(bag, "Bag", 196, 5, 4, #rest)
	for index = 1, cells do
		local x = (index - 1) % 5 * CELL
		menu(Parts.slot(scroll, x, (index - 1) // 5 * CELL, CELL, CELL, rest[index], chosen, pickBag), rest[index])
	end
	if run then
		Parts.weight(bag, 360, 620, run.weight, run.capacity)
	end
	Kit.text(bag, 16, 628, "Shift+click or drag loot here to take it.", 21, Theme.Muted, "Left", 320)

	local stack: Types.Stack? = nil
	if selected then
		stack = (Stacks.find(if selected.bag then items else container.items, selected.uid))
	end
	details(stack)
	Split.draw(canvas, items, true, draw)
end

function draw()
	local container = view
	if not gui.Enabled or not container then
		return
	end
	drop()
	table.clear(scrolls)
	Components.rebuild(canvas, function()
		contents(container, State.run)
	end)
end

local function show(container: Types.ContainerView?)
	if container and (not view or view.id ~= container.id) then
		selected = nil
		table.clear(scrolled)
	end
	view = container
	if not container or container.id == dismissed then
		hide()
		return
	end
	local opening = not gui.Enabled
	gui.Enabled = true
	draw()
	if opening then
		local body = State.root()
		openedAt = body and body.Position
		if takeAll then
			Components.focus(takeAll.face)
		end
	end
end

local function over(object: GuiObject, point: Vector2): boolean
	local from, size = object.AbsolutePosition, object.AbsoluteSize
	return point.X >= from.X and point.Y >= from.Y and point.X <= from.X + size.X and point.Y <= from.Y + size.Y
end

-- The picture that follows the finger or the mouse.
local function lift(uid: number): Frame?
	local stack = if view then (Stacks.find(view.items, uid)) else nil
	if not stack then
		return nil
	end
	local card = Kit.rect(canvas, 0, 0, CELL, CELL, Theme.Slot, Theme.Orange)
	card.Name = "Dragged"
	card.ZIndex = 20
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	Kit.picture(card, 6, 6, CELL - 12, CELL - 12, stack.id, Items[stack.id].name)
	for _, scroll in scrolls do
		scroll.ScrollingEnabled = false
	end
	return card
end

local function moved(input: InputObject)
	local held = press
	if not held then
		return
	end
	local mouse = held.input.UserInputType == Enum.UserInputType.MouseButton1
	if not (input == held.input or mouse and input.UserInputType == Enum.UserInputType.MouseMovement) then
		return
	end
	local point = Vector2.new(input.Position.X, input.Position.Y)
	if not ghost and (point - held.start).Magnitude >= DRAG_FROM then
		ghost = lift(held.uid)
	end
	if ghost then
		local scale = (canvas:FindFirstChildOfClass("UIScale") :: UIScale).Scale
		local at = (point - canvas.AbsolutePosition) / scale
		ghost.Position = UDim2.fromOffset(at.X, at.Y)
	end
end

local function released(input: InputObject)
	local held = press
	if not held then
		return
	end
	local mouse = held.input.UserInputType == Enum.UserInputType.MouseButton1
	if not (input == held.input or mouse and input.UserInputType == Enum.UserInputType.MouseButton1) then
		return
	end
	local point = Vector2.new(input.Position.X, input.Position.Y)
	local taken = ghost ~= nil and bagPanel ~= nil and over(bagPanel, point)
	drop()
	if taken then
		take(held.uid)
	end
end

function Loot.start()
	canvas, gui = Kit.screen("HotzoneLoot", 5)
	canvas.BackgroundTransparency = 1
	gui.Enabled = false

	UserInputService.InputChanged:Connect(moved)
	UserInputService.InputEnded:Connect(released)
	State.changed("container", show)
	State.changed("run", function(run)
		if run then
			draw()
		end
	end)
	State.changed("channel", function(channel: Types.ChannelView?)
		-- Opening something again brings a closed window back.
		if channel and channel.kind == "open" then
			dismissed = nil
		end
	end)
end

function Loot.update()
	local body = State.root()
	if openedAt and body and (body.Position - openedAt).Magnitude > Game.InteractDistance then
		Loot.close()
	end
end

return Loot
