--!strict
-- The inventory tab. In the depot it is the backpack: what comes along on the next run.
-- During a run it is what the player carries.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Progression = require(ReplicatedStorage.Shared.Config.Progression)
local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local MapIntel = require(ReplicatedStorage.Shared.Logic.MapIntel)
local Types = require(ReplicatedStorage.Shared.Types)
local Depot = require("../../Controllers/Depot")
local State = require("../../Controllers/State")
local Components = require("../Components")
local ItemActions = require("../ItemActions")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")
local Parts = require("./Parts")
local Split = require("./Split")

export type Host = { redraw: () -> (), close: () -> (), stash: () -> () }

local Page = {}

local selected: number?

function Page.reset()
	selected = nil
	Split.close()
end

function Page.inRun(): boolean
	return State.place ~= "Lobby" and State.run ~= nil
end

-- The stash stacks that are packed for the next run.
function Page.packed(profile: Types.ProfileView): { Types.Stack }
	local list = {}
	for _, uid in profile.loadout do
		local stack = Stacks.find(profile.stash, uid)
		if stack then
			table.insert(list, stack)
		end
	end
	return list
end

-- Puts what is worn into its slot; the rest goes into the grid.
function Page.sort(items: { Types.Stack }): ({ [string]: Types.Stack }, { Types.Stack })
	local worn: { [string]: Types.Stack } = {}
	local rest = {}
	for _, stack in items do
		local category = Items[stack.id].category
		local slot: string? = nil
		if category == "weapon" then
			local weapon = Weapons.Types[stack.id]
			local pistol = weapon ~= nil and weapon.class == "Pistol"
			if pistol and not worn.holster then
				slot = "holster"
			elseif not worn.primary then
				slot = "primary"
			elseif not worn.holster then
				slot = "holster"
			end
		elseif (category == "headgear" or category == "mask" or category == "armor" or category == "backpack") and not worn[category] then
			slot = category
		end
		if slot then
			worn[slot] = stack
		else
			table.insert(rest, stack)
		end
	end
	return worn, rest
end

local function details(canvas: Instance, stack: Types.Stack?, run: Types.RunView?, host: Host)
	local panel = Kit.panel(canvas, 1243, 91, 395, 658, if run then "ITEM" else "NEXT RUN")
	if not stack then
		local help = if run
			then "Pick something to use, equip, drop or protect it."
			else "Your backpack is what you take into the next run.\n\nWhat stays in the stash stays at home. Only what you carry can be lost, used or sold.\n\nShift+click an item to put it straight back."
		Kit.text(panel, 24, 66, help, 22, Theme.Muted, "Left", 346).Size = UDim2.fromOffset(346, 260)
		if not run and Depot.atStash() then
			Kit.button(panel, "OpenStash", 24, 586, 347, 52, "OPEN STASH", "plain", host.stash)
		end
		return
	end
	local item = Items[stack.id]
	Kit.picture(panel, 60, 54, 275, 184, stack.id, item.name)
	Kit.text(panel, 24, 248, string.upper(item.name), 30, Theme.Text, "Left", 346).Size = UDim2.fromOffset(346, 72)
	local lines = {
		string.upper(item.category),
		string.format("%.1f KG", Stacks.weight({ stack })),
		`WORTH {Stacks.worth(stack) * stack.n} ₽`,
	}
	local condition = Components.condition(stack)
	if condition then
		table.insert(lines, string.upper(condition))
	end
	for index, line in lines do
		Kit.text(panel, 24, 328 + (index - 1) * 30, line, 22, Theme.Muted)
	end

	local splits = stack.n > 1
	if not run then
		local repair = ItemActions.repairOf(stack)
		if repair then
			local mend = repair
			Kit.button(panel, "Repair", 24, 454, if splits then 168 else 347, 52, "REPAIR", "green", function()
				if mend() then
					host.redraw()
				end
			end)
		end
		if splits then
			Kit.button(panel, "Split", if repair then 203 else 24, 454, if repair then 168 else 347, 52, if repair then "SPLIT" else "SPLIT STACK", "plain", function()
				Split.open(stack.uid)
				host.redraw()
			end)
		end
		local put = Kit.button(panel, "PutBack", 24, 520, 347, 52, if Depot.atStash() then "PUT IN STASH" else "GO TO YOUR STASH", "plain", function()
			if Components.request("SetLoadout", stack.uid, false) then
				selected = nil
				host.redraw()
			end
		end)
		put.setEnabled(Depot.atStash())
		if Depot.atStash() then
			Kit.button(panel, "OpenStash", 24, 586, 347, 52, "OPEN STASH", "plain", host.stash)
		end
		return
	end

	local profile = State.profile
	local weapon = item.category == "weapon"
	local inPouch = table.find(run.pouch, stack.uid) ~= nil
	local unlocked = profile ~= nil and profile.pouch
	local fits = Progression.PouchCategories[item.category] == true

	local use = Kit.button(panel, "Use", 24, 454, 347, 56, if weapon then "EQUIP" else "USE", "green", function()
		if Components.request(if weapon then "EquipWeapon" else "UseConsumable", stack.uid) then
			host.close()
		end
	end)
	use.setEnabled(if weapon then run.weapon ~= stack.uid else item.use ~= nil)
	local pouch = Kit.button(
		panel,
		"Pouch",
		24,
		520,
		347,
		52,
		if inPouch then "TAKE OUT OF POUCH" elseif fits and not unlocked then `POUCH: LEVEL {Progression.SecurePouchLevel}` else "TO SECURE POUCH",
		"plain",
		function()
			Components.request("SetPouch", stack.uid) -- puts it in, or takes it out again
		end
	)
	pouch.setEnabled(inPouch or fits and unlocked)
	Kit.button(panel, "Drop", 24, 586, if splits then 168 else 347, 52, "DROP", "red", function()
		Components.request("DropItem", stack.uid)
	end)
	if splits then
		Kit.button(panel, "Split", 203, 586, 168, 52, "SPLIT", "plain", function()
			Split.open(stack.uid)
			host.redraw()
		end)
	end
end

local function footer(canvas: Instance, worn: { [string]: Types.Stack }, items: { Types.Stack }, run: Types.RunView?): () -> ()
	-- The weapons and the items on the quick keys.
	local bar = Kit.panel(canvas, 608, 775, 501, 140)
	local quick: { Types.Stack } = {}
	local totals: { [string]: number } = {}
	for _, stack in items do
		if Items[stack.id].use then
			if not totals[stack.id] then
				table.insert(quick, stack)
			end
			totals[stack.id] = (totals[stack.id] or 0) + stack.n
		end
	end
	local shown: { Types.Stack | false } = { worn.primary or false, worn.holster or false }
	for index = 1, 3 do
		local stack = quick[index]
		if stack then
			local copy = table.clone(stack)
			copy.n = totals[stack.id]
			shown[index + 2] = copy
		else
			shown[index + 2] = false
		end
	end
	for index = 1, 5 do
		local stack = shown[index]
		local slot = Parts.slot(bar, 8 + (index - 1) * 98, 8, 94, 124, (stack or nil) :: any)
		Kit.text(slot, 8, 4, tostring(index), 20, Theme.Muted)
	end

	if not run then
		return function() end
	end
	local time = Kit.rect(canvas, 1167, 776, 241, 124, Theme.RedBg, Theme.Red)
	Kit.text(time, 120, 18, "TIME LEFT", 30, Theme.Red, "Center", 230)
	local left = Kit.text(time, 120, 70, "", 34, Theme.Red, "Center", 230)
	local out = Kit.rect(canvas, 1424, 776, 214, 124, Theme.GreenBg, Theme.Green)
	Kit.text(out, 107, 18, "EXTRACTION", 30, Theme.Green, "Center", 204)
	local far = Kit.text(out, 107, 70, "", 34, Theme.Text, "Center", 204)
	local function update()
		local match = State.match
		left.Text = if match and match.endsAt then Components.clock(match.endsAt - workspace:GetServerTimeNow()) else "--:--"
		local root = State.root()
		local nearest: number?
		-- The same door the minimap points to.
		local points: { Types.ExitSign } = if match and root then MapIntel.guide(match.extractions, match.entrances, root.Position) else {}
		for _, point in points do
			local distance = if root then (point.position - root.Position).Magnitude else nil
			if distance and (not nearest or distance < nearest) then
				nearest = distance
			end
		end
		far.Text = if nearest then `{math.floor(nearest * 0.28)} m` else "--"
	end
	update()
	return update
end

-- Draws the page and returns what keeps its numbers current.
function Page.draw(canvas: Instance, host: Host): () -> ()
	local profile = State.profile
	if not profile then
		Kit.text(canvas, Kit.WIDTH / 2, 440, "Loading...", 34, Theme.Muted, "Center")
		return function() end
	end
	local run = if Page.inRun() then State.run else nil
	local items = if run then run.items else Page.packed(profile)
	local stack = if selected then (Stacks.find(items, selected)) else nil
	local function pick(uid: number)
		-- In the depot, shift+click puts it straight back into the stash.
		if not run and Parts.shiftHeld() and Depot.atStash() then
			if Components.request("SetLoadout", uid, false) then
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

	local function done()
		selected = nil
		host.redraw()
	end
	-- Right click: use or drop.
	local function menu(holder: GuiObject, held: Types.Stack?)
		if held and holder:IsA("TextButton") then
			holder.MouseButton2Click:Connect(function()
				local function split()
					Split.open(held.uid)
					host.redraw()
				end
				if run then
					ItemActions.carried(held, host.close, split)
				else
					ItemActions.stored(held, done, split)
				end
			end)
		end
	end

	local vitals = Parts.profile(canvas)
	local worn, rest = Page.sort(items)
	local equipment = Kit.panel(canvas, 375, 91, 405, 658, "EQUIPMENT")
	local function wear(x: number, y: number, w: number, h: number, key: string, label: string, empty: string?)
		menu(Parts.slot(equipment, x, y, w, h, worn[key], selected, pick, label, empty or "EMPTY"), worn[key])
	end
	wear(12, 52, 183, 160, "headgear", "HEADPIECE")
	wear(210, 52, 183, 160, "mask", "FACE COVER")
	wear(12, 224, 183, 200, "armor", "BODY ARMOR")
	wear(210, 224, 183, 200, "backpack", "BACKPACK")
	wear(12, 438, 255, 208, "primary", "PRIMARY")
	wear(276, 438, 117, 208, "holster", "HOLSTER")

	local bag = Kit.panel(canvas, 798, 91, 428, 658, if run then "INVENTORY" else "BACKPACK")
	Parts.value(bag, 428, items)
	local columns, cell = 4, 101
	local rows = math.max(4, math.ceil(#rest / columns))
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = "Bag"
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.Position = UDim2.fromOffset(12, 52)
	scroll.Size = UDim2.fromOffset(columns * cell + 8, 4 * cell + 62)
	scroll.CanvasSize = UDim2.fromOffset(0, rows * cell)
	scroll.ScrollBarThickness = 6
	scroll.ScrollingDirection = Enum.ScrollingDirection.Y
	scroll.Selectable = false
	scroll.Parent = bag
	for index = 1, rows * columns do
		local x = (index - 1) % columns * cell
		menu(Parts.slot(scroll, x, (index - 1) // columns * cell, cell, cell, rest[index], selected, pick), rest[index])
	end

	local pockets = Kit.panel(bag, 12, 542, 262, 104)
	Kit.text(pockets, 10, 3, "POCKETS", 18, Theme.Muted)
	local places = (if profile.level >= Progression.SecurePouchLevel then 1 else 0) + (if profile.shop.passes.Pouch then 1 else 0)
	for index = 1, math.max(1, places) do
		local uid = run and run.pouch[index]
		local pouched = if run and uid then (Stacks.find(run.items, uid)) else nil
		menu(Parts.slot(pockets, 8 + (index - 1) * 62, 28, 60, 68, pouched, selected, pick, nil, if places > 0 then "SAFE" else "LOCK"), pouched)
	end
	for index = math.max(1, places) + 1, 4 do
		Parts.slot(pockets, 8 + (index - 1) * 62, 28, 60, 68, nil, nil, nil, nil, "SOON")
	end
	local weight = if run then run.weight else Stacks.weight(items)
	local capacity = if run then run.capacity else Stacks.capacity(items, profile.capacityKg)
	Parts.weight(bag, 266 + 14, 554, weight, capacity)

	details(canvas, stack, run, host)
	local clock = footer(canvas, worn, items, run)
	Split.draw(canvas, if run then run.items else profile.stash, run ~= nil, host.redraw)
	return function()
		vitals()
		clock()
	end
end

return Page
