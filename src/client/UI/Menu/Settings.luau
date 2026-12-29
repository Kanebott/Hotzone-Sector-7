--!strict
-- The settings tab.
local Settings = require("../../Controllers/Settings")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")

local UserInputService = game:GetService("UserInputService")

local CATEGORIES = { "GAMEPLAY", "CONTROLS", "GRAPHICS", "AUDIO", "KEYBINDS" }

local KEYS = {
	{ "Move", "W A S D" },
	{ "Sprint / crouch", "Shift / C" },
	{ "Fire / aim", "Left / right mouse" },
	{ "Reload / next weapon", "R / Q" },
	{ "Quick items", "1 - 4" },
	{ "Inventory", "Tab or I" },
	{ "Map", "M" },
	{ "Ping / throw bolt", "G / B" },
	{ "Free mouse", "V" },
}

local Page = {}

local category = 1

local function check(parent: Instance, y: number, key: string, label: string, redraw: () -> ())
	local on = (Settings :: any)[key] == true
	local box = Kit.button(parent, key, 32, y, 36, 36, if on then "✓" else "", if on then "on" else "plain", function()
		Settings.set(key, not on)
		redraw()
	end)
	box.face.TextSize = 26
	Kit.text(parent, 88, y + 4, label, 26)
end

local function slider(parent: Instance, y: number, key: string, label: string, min: number, max: number, step: number, format: string)
	Kit.text(parent, 32, y, label, 26)
	local track = Instance.new("TextButton")
	track.Name = `{key}Track`
	track.Text = ""
	track.AutoButtonColor = false
	track.Selectable = false
	track.BackgroundTransparency = 1
	track.Position = UDim2.fromOffset(92, y + 42)
	track.Size = UDim2.fromOffset(520, 40)
	track.Parent = parent
	Kit.rect(track, 0, 17, 520, 6, Theme.Line)
	local fill = Kit.rect(track, 0, 17, 0, 6, Theme.Muted)
	local knob = Kit.rect(track, 0, 6, 14, 28, Theme.Text)
	local value = Kit.text(parent, 760, y + 48, "", 26)
	value.Name = `{key}Value`

	local function show()
		local current = (Settings :: any)[key] :: number
		local alpha = (current - min) / (max - min)
		fill.Size = UDim2.fromOffset(math.floor(520 * alpha), 6)
		knob.Position = UDim2.fromOffset(math.floor(520 * alpha) - 7, 6)
		value.Text = string.format(format, current)
	end
	local function set(number: number)
		local snapped = math.clamp(min + math.floor((number - min) / step + 0.5) * step, min, max)
		Settings.set(key, snapped)
		show()
	end
	local function at(x: number)
		set(min + (max - min) * (x - track.AbsolutePosition.X) / math.max(track.AbsoluteSize.X, 1))
	end
	local dragging = false
	local function pointer(input: InputObject): boolean
		return input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
	end
	track.InputBegan:Connect(function(input)
		if pointer(input) then
			dragging = true
			at(input.Position.X)
		end
	end)
	track.InputChanged:Connect(function(input)
		if dragging and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
			at(input.Position.X)
		end
	end)
	track.InputEnded:Connect(function(input)
		if pointer(input) then
			dragging = false
		end
	end)
	-- Buttons for gamepads and small screens.
	for index, direction in { -1, 1 } do
		Kit.button(parent, `{key}{if direction < 0 then "Less" else "More"}`, if index == 1 then 32 else 640, y + 40, 44, 44, if direction < 0 then "−" else "+", "plain", function()
			set((Settings :: any)[key] + direction * step)
		end)
	end
	show()
end

function Page.draw(canvas: Instance, host: { redraw: () -> () }): () -> ()
	local side = Kit.panel(canvas, 35, 91, 322, 824)
	for index, name in CATEGORIES do
		Kit.button(side, name, 8, 8 + (index - 1) * 60, 306, 52, name, if index == category then "on" else "plain", function()
			category = index
			host.redraw()
		end)
	end

	local name = CATEGORIES[category]
	local panel = Kit.panel(canvas, 375, 91, 1263, 824, `{name} SETTINGS`)
	if name == "GAMEPLAY" then
		check(panel, 76, "autoSort", "Auto-sort the stash", host.redraw)
		slider(panel, 150, "fov", "FIELD OF VIEW", 60, 90, 1, "%d")
	elseif name == "CONTROLS" then
		slider(panel, 76, "sensitivity", "MOUSE SENSITIVITY", 0.2, 3, 0.1, "%.1f")
	elseif name == "GRAPHICS" then
		slider(panel, 76, "brightness", "BRIGHTNESS", 0.5, 1.5, 0.05, "%.2f")
		check(panel, 200, "shadows", "Shadows", host.redraw)
	elseif name == "AUDIO" then
		slider(panel, 76, "volume", "MASTER VOLUME", 0, 1, 0.05, "%.2f")
		slider(panel, 200, "geiger", "GEIGER COUNTER", 0, 1, 0.05, "%.2f")
	else
		for index, entry in KEYS do
			local y = 70 + (index - 1) * 52
			Kit.text(panel, 32, y, entry[1], 26)
			Kit.text(panel, 620, y, entry[2], 26, Theme.Muted)
		end
		if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then
			Kit.text(panel, 32, 560, "On touch screens the same actions are the buttons on screen.", 24, Theme.Muted)
		end
	end
	Kit.text(panel, 32, 768, "Kept until you leave the game.", 21, Theme.Muted)
	Kit.button(panel, "Reset", 960, 756, 280, 52, "RESET TO DEFAULT", "plain", function()
		Settings.reset()
		host.redraw()
	end)
	return function() end
end

return Page
