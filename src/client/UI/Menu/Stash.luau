--!strict
-- The stash in the depot. It only holds things: what is taken into a run goes through the backpack.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../../Controllers/State")
local Settings = require("../../Controllers/Settings")
local Components = require("../Components")
local ItemActions = require("../ItemActions")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")
local Parts = require("./Parts")
local Inventory = require("./Inventory")
local Split = require("./Split")

export type Host = { redraw: () -> (), close: () -> (), backpack: () -> () }

local CATEGORIES: { { name: string, has: { [string]: boolean }? } } = {
	{ name = "ALL" },
	{ name = "WEAPONS", has = { weapon = true } },
	{ name = "ARMOR & MASKS", has = { armor = true, headgear = true, mask = true, filter = true } },
	{ name = "BACKPACKS", has = { backpack = true } },
	{ name = "MEDICAL", has = { medicine = true, radaway = true } },
	{ name = "AMMO", has = { ammo = true } },
	{ name = "MATERIALS", has = { tool = true, attachment = true } },
	{ name = "VALUABLES", has = { valuable = true, artifact = true, blueprint = true } },
}

local Page = {}

local category = 1
local selected: number?
local scrolled = Vector2.zero

function Page.reset()
	selected = nil
	Split.close()
	scrolled = Vector2.zero
end

local function list(profile: Types.ProfileView): { Types.Stack }
	local has = CATEGORIES[category].has
	local result = {}
	for _, stack in profile.stash do
		if not table.find(profile.loadout, stack.uid) and (not has or has[Items[stack.id].category]) then
			table.insert(result, stack)
		end
	end
	if Settings.autoSort then
		table.sort(result, function(a, b)
			local left, right = Items[a.id].category, Items[b.id].category
			if left ~= right then
				return left < right
			end
			return if a.id == b.id then a.uid < b.uid else a.id < b.id
		end)
	end
	return result
end

function Page.draw(canvas: Instance, host: Host): () -> ()
	local profile = State.profile
	if not profile then
		Kit.text(canvas, Kit.WIDTH / 2, 440, "Loading...", 34, Theme.Muted, "Center")
		return function() end
	end
	local packed = Inventory.packed(profile)
	local stack = if selected then (Stacks.find(profile.stash, selected)) else nil
	local function pick(uid: number)
		-- Shift+click moves it to the other side: stash to backpack or back.
		if Parts.shiftHeld() then
			if Components.request("SetLoadout", uid, table.find(profile.loadout, uid) == nil) then
				if selected == uid then
					selected = nil
				end
				host.redraw()
			end
			return
		end
		selected = uid
		host.redraw()
	end

	-- Right click: use or drop.
	local function menu(holder: GuiObject, held: Types.Stack?)
		if held and holder:IsA("TextButton") then
			holder.MouseButton2Click:Connect(function()
				ItemActions.stored(held, function()
					selected = nil
					host.redraw()
				end, function()
					Split.open(held.uid)
					host.redraw()
				end)
			end)
		end
	end

	local side = Kit.panel(canvas, 35, 91, 266, 824)
	for index, entry in CATEGORIES do
		Kit.button(side, `Category{index}`, 8, 8 + (index - 1) * 60, 250, 52, entry.name, if index == category then "on" else "plain", function()
			category = index
			scrolled = Vector2.zero
			host.redraw()
		end)
	end

	local items = list(profile)
	local store = Kit.panel(
		canvas,
		316,
		91,
		864,
		824,
		`STASH   {Stacks.stored(profile.stash, profile.loadout)} / {profile.stashSlots} SLOTS   ·   WORTH {Kit.money(Stacks.value(profile.stash))} ₽`
	)
	local columns, cell = 6, 140
	local rows = math.max(5, math.ceil(#items / columns))
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = "Shelves"
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.Position = UDim2.fromOffset(12, 52)
	scroll.Size = UDim2.fromOffset(columns * cell + 8, 5 * cell)
	scroll.CanvasSize = UDim2.fromOffset(0, rows * cell)
	scroll.ScrollBarThickness = 6
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.Selectable = false
	scroll.CanvasPosition = scrolled
	scroll.Parent = store
	scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		scrolled = scroll.CanvasPosition
	end)
	for index = 1, rows * columns do
		local x = (index - 1) % columns * cell
		menu(Parts.slot(scroll, x, (index - 1) // columns * cell, cell, cell, items[index], selected, pick), items[index])
	end

	local inBag = stack ~= nil and table.find(profile.loadout, stack.uid) ~= nil
	local description = if stack
		then `{Items[stack.id].name}{if stack.n > 1 then ` x{stack.n}` else ""}   ·   {string.format("%.1f KG", Stacks.weight({ stack }))}`
		else "Pick something to move it."
	Kit.text(store, 16, 772, description, 24, if stack then Theme.Text else Theme.Muted)
	local move = Kit.button(store, "Pack", 574, 760, 274, 52, if inBag then "PUT BACK IN STASH" else "TAKE INTO BACKPACK", if inBag then "plain" else "green", function()
		if stack and Components.request("SetLoadout", stack.uid, not inBag) then
			selected = nil
			host.redraw()
		end
	end)
	move.setEnabled(stack ~= nil)
	local repair = stack and ItemActions.repairOf(stack)
	if stack and repair then
		local mend = repair
		Kit.button(store, "Repair", if stack.n > 1 then 266 else 414, 760, if stack.n > 1 then 136 else 148, 52, "REPAIR", "green", function()
			if mend() then
				host.redraw()
			end
		end)
	end
	if stack and stack.n > 1 then
		Kit.button(store, "Split", 414, 760, 148, 52, "SPLIT", "plain", function()
			Split.open(stack.uid)
			host.redraw()
		end)
	end

	local bag = Kit.panel(canvas, 1196, 91, 442, 824, "BACKPACK")
	Parts.value(bag, 442, packed)
	local bagRows = math.max(5, math.ceil(#packed / 4))
	local holder = Instance.new("ScrollingFrame")
	holder.Name = "Bag"
	holder.BackgroundTransparency = 1
	holder.BorderSizePixel = 0
	holder.Position = UDim2.fromOffset(12, 52)
	holder.Size = UDim2.fromOffset(4 * 104 + 8, 5 * 104)
	holder.CanvasSize = UDim2.fromOffset(0, bagRows * 104)
	holder.ScrollBarThickness = 6
	holder.ScrollingDirection = Enum.ScrollingDirection.Y
	holder.Selectable = false
	holder.Parent = bag
	for index = 1, bagRows * 4 do
		menu(Parts.slot(holder, (index - 1) % 4 * 104, (index - 1) // 4 * 104, 104, 104, packed[index], selected, pick), packed[index])
	end
	Kit.text(bag, 16, 596, "Only the backpack comes along.\nShift+click moves an item across.", 21, Theme.Muted, "Left", 410)
	Parts.weight(bag, 144, 652, Stacks.loadoutWeight(packed), Stacks.capacity(packed, profile.capacityKg))
	Kit.button(bag, "OpenBackpack", 16, 760, 410, 52, "OPEN BACKPACK", "plain", host.backpack)
	Split.draw(canvas, profile.stash, false, host.redraw)
	return function() end
end

return Page
