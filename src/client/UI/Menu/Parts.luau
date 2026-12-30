--!strict
-- Pieces that several pages share: the profile column, item slots and the weight box.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../../Controllers/State")
local Components = require("../Components")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")

local Parts = {}

-- What a trader would pay for all of it, at the right of a panel `width` wide, by default in its title bar.
-- Free rookie gear counts for nothing.
function Parts.value(panel: Instance, width: number, stacks: { Types.Stack }, y: number?)
	local text = `VALUE {Kit.money(Stacks.value(stacks))} ₽`
	local label = Kit.text(panel, width - 16, y or 9, text, 23, Theme.Orange, "Right", 220)
	label.Name = "Value"
	label.TextWrapped = false
end

-- Shift+click moves an item straight across instead of selecting it.
function Parts.shiftHeld(): boolean
	return UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) or UserInputService:IsKeyDown(Enum.KeyCode.RightShift)
end

local function note(stack: Types.Stack, narrow: boolean): string
	if stack.n > 1 then
		return tostring(stack.n)
	end
	local text = Components.condition(stack) or ""
	-- A mask in a small square shows only the time left on its filter.
	return if narrow then (text:gsub("^Filter ", "")) else text
end

-- A square for one item, empty if there is none. Pressing it selects the item.
function Parts.slot(
	parent: Instance,
	x: number,
	y: number,
	w: number,
	h: number,
	stack: Types.Stack?,
	selected: number?,
	onPick: ((uid: number) -> ())?,
	label: string?,
	empty: string?
): Frame | TextButton
	local top = if label then 26 else 0
	local holder: Frame | TextButton
	if stack and onPick then
		local button = Kit.button(parent, `Item{stack.uid}`, x, y, w, h, "", "plain", function()
			onPick(stack.uid)
		end).face
		button.BackgroundColor3 = Theme.Slot
		holder = button
	else
		holder = Kit.rect(parent, x, y, w, h, Theme.Slot, Theme.Line)
	end
	if stack and stack.uid == selected then
		Kit.rect(holder, 3, 3, w - 6, h - 6, nil, Theme.Orange)
	end
	if label then
		Kit.text(holder, 8, 3, label, 19, Theme.Muted)
	end
	if stack then
		local item = Items[stack.id]
		Kit.picture(holder, 6, top + 4, w - 12, h - top - 8, stack.id, item.name)
		local mark = Kit.text(holder, w - 8, h - 24, note(stack, w < 110), if w < 130 then 17 else 20, Theme.Text, "Right", w - 8)
		mark.TextWrapped = false
	elseif empty then
		Kit.text(holder, w / 2, top + (h - top) / 2 - 11, empty, 18, Theme.Line, "Center", w)
	end
	return holder
end

function Parts.bar(parent: Instance, x: number, y: number, w: number, alpha: number, color: Color3): Frame
	local track = Kit.rect(parent, x, y, w, 6, Theme.Head)
	return Kit.rect(track, 0, 0, math.floor(w * math.clamp(alpha, 0, 1)), 6, color)
end

function Parts.weight(parent: Instance, x: number, y: number, weight: number, capacity: number)
	local box = Kit.panel(parent, x, y, 152, 92)
	local over = weight > capacity
	Kit.picture(box, 12, 30, 32, 32, "weight", nil, Theme.Muted)
	Kit.text(box, 52, 10, "WEIGHT", 20, Theme.Muted)
	Kit.text(box, 46, 38, string.format("%.1f / %d KG", weight, capacity), 18, if over then Theme.Red else Theme.Text)
	Parts.bar(box, 12, 74, 128, weight / math.max(capacity, 1), if over then Theme.Red else Theme.Muted)
end

-- Portrait, level, the body's state, conditions and the body figure. Returns a function that updates the numbers.
function Parts.profile(parent: Instance): () -> ()
	local profile = State.profile
	local top = Kit.panel(parent, 35, 91, 322, 389)
	Kit.picture(top, 4, 8, 150, 185, "portrait", nil)
	Kit.text(top, 168, 16, Players.LocalPlayer.DisplayName, 30, Theme.Text, "Left", 148).TextTruncate =
		Enum.TextTruncate.AtEnd
	if profile then
		Kit.text(top, 168, 58, `LVL {profile.level}`, 24)
		Parts.bar(top, 168, 90, 140, profile.xp / math.max(profile.xpNeeded, 1), Theme.Text)
		Kit.text(top, 168, 104, `{profile.xp} / {profile.xpNeeded} XP`, 20, Theme.Muted)
		Kit.text(top, 168, 140, `{profile.rubles} ₽`, 26, Theme.Orange)
	end

	local rows: { [string]: { value: TextLabel, fill: Frame } } = {}
	local function row(index: number, key: string, icon: string, label: string, color: Color3)
		local y = 208 + (index - 1) * 44
		Kit.picture(top, 16, y + 4, 28, 28, icon, nil, color)
		Kit.text(top, 62, y, label, 23, color)
		local value = Kit.text(top, 312, y, "", 22, color, "Right", 150)
		value.TextWrapped = false
		value.Name = key
		rows[key] = { value = value, fill = Parts.bar(top, 62, y + 30, 244, 0, color) }
	end
	row(1, "Health", "heart", "HP", Theme.Red)
	row(2, "Bleeding", "drop", "BLEEDING", Theme.Red)
	row(3, "Radiation", "rad", "RADIATION", Theme.Orange)
	row(4, "Stamina", "bolt", "STAMINA", Theme.Text)

	local conditions = Kit.panel(parent, 35, 492, 322, 138, "CONDITIONS")
	for index, label in { "TEMP", "HYDRATION", "NUTRITION" } do
		Kit.text(conditions, 24, 50 + (index - 1) * 29, label, 21, Theme.Muted)
		Kit.text(conditions, 306, 50 + (index - 1) * 29, "SOON", 19, Theme.Bright, "Right", 100)
	end
	Kit.picture(Kit.panel(parent, 35, 641, 182, 116), 6, 4, 170, 108, "bodyfig", nil)
	local status = Kit.panel(parent, 226, 641, 131, 116)
	Kit.text(status, 65, 14, "STATUS", 19, Theme.Muted, "Center", 120)
	local sick = profile ~= nil and profile.radSickness
	Kit.text(status, 65, 52, if sick then "RAD\nSICKNESS" else "HEALTHY", 22, if sick then Theme.Red else Theme.Green, "Center", 120)

	local function set(key: string, text: string, alpha: number)
		local entry = rows[key]
		entry.value.Text = text
		entry.fill.Size = UDim2.fromOffset(math.floor(244 * math.clamp(alpha, 0, 1)), 6)
	end
	local function update()
		local health = State.health
		local hp, max = if health then health.health else 100, if health then health.max else 100
		set("Health", `{math.ceil(hp)} / {math.ceil(max)}`, hp / math.max(max, 1))
		set("Bleeding", "SOON", 0)
		local rad = if State.vitals then State.vitals.rad else 0
		set("Radiation", `{math.floor(rad)} / 100`, rad / 100)
		set("Stamina", `{math.floor(State.stamina * 100)} / 100`, State.stamina)
	end
	update()
	return update
end

return Parts
