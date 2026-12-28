--!strict
-- The bag during a run: use, drop, or move into the secure pouch.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Progression = require(ReplicatedStorage.Shared.Config.Progression)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local Components = require("./Components")
local Theme = require("./Theme")

local Inventory = {}

local window: Frame
local title: TextLabel
local grid: ScrollingFrame
local detail: TextLabel
local use: Components.Button
local drop: Components.Button
local pouch: Components.Button
local close: Components.Button
local selected: number?

local function current(): Types.Stack?
	local run = State.run
	return if run and selected then (Stacks.find(run.items, selected)) else nil
end

local function showActions()
	local stack = current()
	local run = State.run
	local item = stack and Items[stack.id]
	local inPouch = stack ~= nil and run ~= nil and run.pouchUid == stack.uid
	local unlocked = State.profile ~= nil and State.profile.pouch
	local fits = item ~= nil and Progression.PouchCategories[item.category] == true

	local weapon = item ~= nil and item.category == "weapon"
	local inHand = stack ~= nil and run ~= nil and run.weapon == stack.uid

	detail.Text = if item then item.name else "Select an item"
	use.setText(if weapon then "Equip" else "Use")
	use.setEnabled(item ~= nil and (weapon and not inHand or item.use ~= nil))
	drop.setEnabled(stack ~= nil)
	pouch.setEnabled(inPouch or fits and unlocked)
	pouch.setText(
		if inPouch
			then "Unpouch"
			elseif fits and not unlocked then `Pouch: Lv {Progression.SecurePouchLevel}`
			else "To pouch"
	)
end

local function refresh()
	local run = State.run
	if not window.Visible or not run then
		return
	end
	title.Text = string.format("🎒 Bag  %.1f / %d kg", run.weight, run.capacity)
	title.TextColor3 = if run.weight > run.capacity then Theme.Yellow else Theme.Text
	Components.rebuild(grid, function()
		for index, stack in run.items do
			local note = if run.pouchUid == stack.uid
				then "🔒 In pouch"
				else Components.condition(stack) or string.format("%.1f kg", Items[stack.id].weight * stack.n)
			if run.weapon == stack.uid then
				note = `In hand · {note}`
			end
			local card = Components.card(grid, stack, note, function()
				selected = stack.uid
				showActions()
				local usable = Items[stack.id].use ~= nil or Items[stack.id].category == "weapon"
				Components.focus(if usable then use.face else drop.face)
			end)
			card.LayoutOrder = index
		end
	end)
	showActions()
end

function Inventory.close()
	window.Visible = false
	Components.unfocus(window)
end

function Inventory.toggle()
	if window.Visible then
		Inventory.close()
	elseif State.run then
		selected = nil
		window.Visible = true
		refresh()
		local first = grid:FindFirstChildWhichIsA("GuiButton")
		Components.focus(first or close.face)
	end
end

function Inventory.isOpen(): boolean
	return window.Visible
end

function Inventory.start()
	local root = Components.screen("HotzoneInventory", 6)
	local body, holder = Components.panel(root, UDim2.fromOffset(470, 290), UDim2.fromScale(0.5, 0.5), Vector2.new(0.5, 0.5))
	window = holder
	window.Visible = false
	title = Components.label(body, "", UDim2.new(1, -70, 0, 34), UDim2.fromOffset(12, 8), 18)
	title.TextXAlignment = Enum.TextXAlignment.Left
	close = Components.button(body, {
		text = "✖",
		color = "red",
		size = UDim2.fromOffset(48, 48),
		position = UDim2.new(1, -56, 0, 6),
		onClick = Inventory.close,
	})
	close.face.Modal = true
	grid = Components.grid(body, UDim2.new(1, -16, 1, -134), UDim2.fromOffset(8, 56), Vector2.new(102, 92))
	detail = Components.label(body, "", UDim2.new(1, -16, 0, 20), UDim2.new(0, 8, 1, -76), 13)

	local function action(text: string, color: string, column: number, onClick: (stack: Types.Stack) -> ()): Components.Button
		return Components.button(body, {
			text = text,
			color = color,
			size = UDim2.new(1 / 3, -10, 0, 48),
			position = UDim2.new((column - 1) / 3, 9 - column, 1, -54),
			onClick = function()
				local stack = current()
				if stack then
					onClick(stack)
				end
			end,
		})
	end
	use = action("Use", "green", 1, function(stack)
		local remote = if Items[stack.id].category == "weapon" then "EquipWeapon" else "UseConsumable"
		if Components.request(remote, stack.uid) then
			Inventory.close()
		end
	end)
	drop = action("Drop", "red", 2, function(stack)
		Components.request("DropItem", stack.uid)
	end)
	pouch = action("To pouch", "yellow", 3, function(stack)
		local run = State.run
		if run then
			Components.request("SetPouch", if run.pouchUid == stack.uid then 0 else stack.uid)
		end
	end)

	State.changed("run", function(run)
		if run then
			refresh()
		else
			Inventory.close()
		end
	end)
	State.changed("container", function(container)
		if container then
			Inventory.close()
		end
	end)
end

return Inventory
