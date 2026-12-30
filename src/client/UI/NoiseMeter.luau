--!strict
-- Shows how far the player can be heard right now, and how close they are to being rushed.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Noise = require(ReplicatedStorage.Shared.Config.Noise)
local Types = require(ReplicatedStorage.Shared.Types)
local State = require("../Controllers/State")
local SquadList = require("./SquadList")
local Components = require("./Components")
local HudPanel = require("./HudPanel")
local Tactical = require("./TacticalTheme")
local Theme = require("./Theme")

local BARS = 10
local FULL = Noise.SearchLoud -- metres at which every bar is lit
local STEP = 12

local NoiseMeter = {}

local bars: { Frame } = {}
local alertFill: Frame
local label: TextLabel

local function word(metres: number): (string, Color3)
	if metres <= Noise.SearchQuiet then
		return "QUIET", Theme.Green
	elseif metres < Noise.Sprint then
		return "HEARD", Theme.Yellow
	end
	return "LOUD", Theme.Red
end

local function show(view: Types.Stealth?)
	local metres = if view then view.noise else 0
	local alert = if view then view.alert else 0
	local text, color = word(metres)
	label.Text = text
	label.TextColor3 = color
	local lit = math.ceil(math.min(1, metres / FULL) * BARS)
	for index, bar in bars do
		bar.BackgroundColor3 = if index <= lit then color else Theme.Well
	end
	alertFill.Size = UDim2.fromScale(alert, 1)
	alertFill.Visible = alert > 0.01
	if view and view.rush then
		Components.toast("They heard you!", Theme.Red)
	end
end

function NoiseMeter.start()
	local root, gui = Components.screen("HotzoneNoise", 2)
	-- Under the status panel, the "No PvP" badge and, in a squad, the list of mates.
	local panel = Components.frame(root, UDim2.fromOffset(196, 32), UDim2.fromOffset(8, SquadList.Top))
	HudPanel.new(panel, 8, Tactical.Bright)
	if not HudPanel.icon(panel, "Noise", UDim2.fromOffset(26, 26), UDim2.fromOffset(4, 3)) then
		Components.label(panel, "EAR", UDim2.fromOffset(22, 18), UDim2.fromOffset(6, 4), 9)
	end
	for index = 1, BARS do
		local height = 5 + index
		local at = UDim2.fromOffset(22 + index * STEP - STEP + 10, 21 - height)
		bars[index] = Components.box(panel, UDim2.fromOffset(STEP - 4, height), at, Theme.Well, 0)
	end
	label = Components.label(panel, "", UDim2.fromOffset(46, 18), UDim2.new(1, -50, 0, 4), 12)
	local track = Components.box(panel, UDim2.new(1, -40, 0, 3), UDim2.new(0, 32, 1, -7), Theme.Well, 0)
	alertFill = Components.box(track, UDim2.fromScale(0, 1), nil, Theme.Red, 2)

	gui.Enabled = false
	show(nil)
	State.changed("run", function(run)
		gui.Enabled = run ~= nil
		if not run then
			show(nil)
		end
	end)
	State.changed("stealth", show)
	State.changed("mates", function()
		panel.Position = UDim2.fromOffset(8, SquadList.Top + SquadList.height(#State.squadmates()))
	end)
end

return NoiseMeter
