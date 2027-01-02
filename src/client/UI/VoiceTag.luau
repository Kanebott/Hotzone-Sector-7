--!strict
-- The microphone under the health panel (under the money in the depot): its key, and whether the others can hear.
local UserInputService = game:GetService("UserInputService")

local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Tactical = require("./TacticalTheme")
local Theme = require("./Theme")
local State = require("../Controllers/State")
local Voice = require("../Controllers/Voice")

local RUN_TOP = 119 -- under the status panel
local LOBBY_TOP = 62 -- under the money panel

local LOOKS: { [string]: { text: string, color: Color3 } } = {
	live = { text = "MIC ON", color = Theme.Green },
	muted = { text = "MUTED", color = Theme.Red },
	off = { text = "NO VOICE CHAT", color = Theme.Muted },
}

local VoiceTag = {}

local function part(parent: Instance, size: UDim2, position: UDim2, round: number): Frame
	local frame = Components.frame(parent, size, position)
	frame.BackgroundTransparency = 0
	frame.BorderSizePixel = 0
	frame.ZIndex = 5
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, round)
	corner.Parent = frame
	return frame
end

-- `isOpen` says whether a window covers the depot.
function VoiceTag.start(isOpen: () -> boolean)
	local root, gui = Components.screen("HotzoneVoice", 2)
	local holder = Components.frame(root, UDim2.fromOffset(196, 24), UDim2.fromOffset(8, RUN_TOP))
	holder.Name = "VoiceTag"
	local panel = HudPanel.new(holder, 7, Theme.Muted)

	-- A microphone from four bars, struck through while nobody can hear.
	local capsule = part(holder, UDim2.fromOffset(6, 10), UDim2.fromOffset(12, 4), 3)
	local cradle = part(holder, UDim2.fromOffset(12, 2), UDim2.fromOffset(9, 15), 1)
	local stem = part(holder, UDim2.fromOffset(2, 3), UDim2.fromOffset(14, 17), 0)
	local foot = part(holder, UDim2.fromOffset(8, 2), UDim2.fromOffset(11, 19), 1)
	local slash = part(holder, UDim2.fromOffset(22, 2), UDim2.fromOffset(4, 11), 1)
	slash.Rotation = 45
	slash.BackgroundColor3 = Theme.Red

	local label = HudPanel.text(holder, "", UDim2.new(1, -70, 1, 0), UDim2.fromOffset(32, 0), 13)
	label.TextXAlignment = Enum.TextXAlignment.Left
	local key = HudPanel.text(holder, "", UDim2.fromOffset(30, 24), UDim2.new(1, -36, 0, 0), 13)
	key.TextXAlignment = Enum.TextXAlignment.Right
	key.TextColor3 = Tactical.Hazard

	-- Also the button for touch screens and the free mouse.
	local button = Instance.new("TextButton")
	button.BackgroundTransparency = 1
	button.Text = ""
	button.Selectable = false
	button.Size = UDim2.fromScale(1, 1)
	button.ZIndex = 6
	button.Parent = holder
	button.Activated:Connect(Voice.toggle)

	local function show()
		local state: string = State.voice
		local look = LOOKS[state]
		label.Text = look.text
		label.TextColor3 = look.color
		for _, piece in { capsule, cradle, stem, foot } do
			piece.BackgroundColor3 = look.color
		end
		slash.Visible = state ~= "live"
		slash.BackgroundColor3 = look.color
		panel.paint(look.color, if state == "off" then 0.4 else 1)
	end
	local function showKey()
		key.Text = Components.key("T")
	end
	local function place()
		gui.Enabled = not State.cutscene and (State.run ~= nil or State.place == "Lobby" and not isOpen())
		holder.Position = UDim2.fromOffset(8, if State.run then RUN_TOP else LOBBY_TOP)
	end

	State.changed("voice", show)
	UserInputService.LastInputTypeChanged:Connect(showKey)
	game:GetService("RunService").RenderStepped:Connect(place)
	show()
	showKey()
	place()
end

return VoiceTag
