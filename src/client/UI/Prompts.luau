--!strict
-- What shows over anything that can be used: a cut-corner panel of the HUD in place of Roblox's black bar.
-- The server gives every prompt the Custom style, so the engine only tells when to show it; keys and holding
-- keep working as before, and a click or a tap on the panel does the same.
local ProximityPromptService = game:GetService("ProximityPromptService")
local TweenService = game:GetService("TweenService")

local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Theme = require("./TacticalTheme")

local WIDTH, HEIGHT = 284, 96
local BARS = { 2, 1, 1, 3, 1, 2, 1, 1, 2, 3, 1, 2, 1 } -- the little barcode of the panels, widths in pixels

local Prompts = {}

local shown: { [ProximityPrompt]: { gui: BillboardGui, fill: Frame } } = {}

local function box(parent: Instance, x: number, y: number, w: number, h: number, color: Color3): Frame
	local frame = Instance.new("Frame")
	frame.Position = UDim2.fromOffset(x, y)
	frame.Size = UDim2.fromOffset(w, h)
	frame.BackgroundColor3 = color
	frame.BorderSizePixel = 0
	frame.ZIndex = 4
	frame.Parent = parent
	return frame
end

local function text(parent: Instance, x: number, y: number, w: number, size: number, color: Color3): TextLabel
	local label = HudPanel.text(parent, "", UDim2.fromOffset(w, size + 4), UDim2.fromOffset(x, y), size)
	label.TextColor3 = color
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.TextTruncate = Enum.TextTruncate.AtEnd
	return label
end

local function keyName(prompt: ProximityPrompt, input: Enum.ProximityPromptInputType): string
	if input == Enum.ProximityPromptInputType.Touch then
		return "TAP"
	elseif input == Enum.ProximityPromptInputType.Gamepad then
		return (prompt.GamepadKeyCode.Name:gsub("Button", ""))
	end
	return prompt.KeyboardKeyCode.Name
end

local function hide(prompt: ProximityPrompt)
	local entry = shown[prompt]
	if entry then
		shown[prompt] = nil
		entry.gui:Destroy()
	end
end

local function show(prompt: ProximityPrompt, input: Enum.ProximityPromptInputType)
	hide(prompt)
	local gui = Instance.new("BillboardGui")
	gui.Name = "HotzonePrompt"
	gui.Adornee = prompt.Parent :: any
	gui.AlwaysOnTop = true
	gui.Active = true
	gui.ResetOnSpawn = false
	gui.Size = UDim2.fromOffset(WIDTH, HEIGHT)
	gui.SizeOffset = Vector2.new(prompt.UIOffset.X / WIDTH, prompt.UIOffset.Y / HEIGHT)

	local face = Instance.new("TextButton")
	face.Name = "PromptFace"
	face.Text = ""
	face.AutoButtonColor = false
	face.BackgroundTransparency = 1
	face.Size = UDim2.fromScale(1, 1)
	face.Parent = gui
	HudPanel.new(face, 14, Theme.Green)

	-- The header line: where this is, and what kind of thing.
	box(face, 14, 11, 5, 5, Theme.Green)
	text(face, 24, 7, 150, 10, Theme.Muted).Text = "SR-07 // SECTOR 7"
	local kind = text(face, WIDTH - 136, 7, 100, 10, Theme.Green)
	kind.TextXAlignment = Enum.TextXAlignment.Right
	box(face, 14, 23, WIDTH - 28, 1, Theme.Line)

	local key = box(face, 14, 31, 42, 42, Theme.GreenBg)
	local edge = Instance.new("UIStroke")
	edge.Color = Theme.Green
	edge.Thickness = 1.5
	edge.Parent = key
	local letter = keyName(prompt, input)
	local mark = HudPanel.text(key, letter, UDim2.fromScale(1, 1), UDim2.new(), if #letter > 1 then 14 else 26)
	mark.TextColor3 = Theme.Green

	local action = text(face, 68, 29, WIDTH - 82, 22, Theme.Text)
	local object = text(face, 68, 53, WIDTH - 82, 17, Theme.Green)
	local function write()
		action.Text = prompt.ActionText:upper()
		object.Text = prompt.ObjectText:upper()
		kind.Text = if prompt.HoldDuration > 0 then "HOLD" else "IN REACH"
	end
	write()
	prompt:GetPropertyChangedSignal("ActionText"):Connect(function()
		if gui.Parent then
			write()
		end
	end)
	prompt:GetPropertyChangedSignal("ObjectText"):Connect(function()
		if gui.Parent then
			write()
		end
	end)

	-- The foot: the barcode, and the bar that fills while the key is held.
	local x = WIDTH - 62
	for _, wide in BARS do
		box(face, x, 79, wide, 7, Theme.Bright)
		x += wide + 2
	end
	box(face, 14, 82, WIDTH - 92, 2, Theme.Line)
	local fill = box(face, 14, 81, 0, 4, Theme.Green)
	fill.Name = "Held"

	face.InputBegan:Connect(function(event: InputObject)
		local kindOf = event.UserInputType
		if prompt.ClickablePrompt and (kindOf == Enum.UserInputType.MouseButton1 or kindOf == Enum.UserInputType.Touch) then
			prompt:InputHoldBegin()
		end
	end)
	face.InputEnded:Connect(function(event: InputObject)
		local kindOf = event.UserInputType
		if kindOf == Enum.UserInputType.MouseButton1 or kindOf == Enum.UserInputType.Touch then
			prompt:InputHoldEnd()
		end
	end)

	gui.Parent = Components.playerGui
	shown[prompt] = { gui = gui, fill = fill }
end

local function held(prompt: ProximityPrompt, down: boolean)
	local entry = shown[prompt]
	if not entry then
		return
	end
	local size = UDim2.fromOffset(if down then WIDTH - 92 else 0, 4)
	local seconds = if down then math.max(prompt.HoldDuration, 0.05) else 0.1
	TweenService:Create(entry.fill, TweenInfo.new(seconds, Enum.EasingStyle.Linear), { Size = size }):Play()
end

function Prompts.start()
	ProximityPromptService.PromptShown:Connect(function(prompt: ProximityPrompt, input: Enum.ProximityPromptInputType)
		if prompt.Style == Enum.ProximityPromptStyle.Custom then
			show(prompt, input)
		end
	end)
	ProximityPromptService.PromptHidden:Connect(hide)
	ProximityPromptService.PromptButtonHoldBegan:Connect(function(prompt: ProximityPrompt)
		held(prompt, true)
	end)
	ProximityPromptService.PromptButtonHoldEnded:Connect(function(prompt: ProximityPrompt)
		held(prompt, false)
	end)
end

return Prompts
