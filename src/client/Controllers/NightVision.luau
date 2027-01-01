--!strict
-- The view through night vision goggles: a brighter, green world. Only on this player's screen.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local State = require("./State")

local NightVision = {}

local grade: ColorCorrectionEffect?
local overlay: ScreenGui?
local on = false

function NightVision.worn(): boolean
	local run = State.run
	if run then
		for _, stack in run.items do
			if Items[stack.id].category == "headgear" then
				return true
			end
		end
	end
	return false
end

function NightVision.on(): boolean
	return on
end

-- Over the night's light: what the tubes amplify.
function NightVision.brighten()
	Lighting.Ambient = Color3.fromRGB(125, 135, 125)
	Lighting.OutdoorAmbient = Color3.fromRGB(150, 165, 150)
	Lighting.Brightness = 2.2
end

local function build()
	local effect = Instance.new("ColorCorrectionEffect")
	effect.Name = "HotzoneNightVision"
	effect.Brightness = 0.06
	effect.Contrast = 0.18
	-- Not all the colour goes, so a red laser stays red.
	effect.Saturation = -0.6
	effect.TintColor = Color3.fromRGB(165, 255, 170)
	effect.Parent = Lighting
	grade = effect

	local gui = Instance.new("ScreenGui")
	gui.Name = "HotzoneNightVision"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 0
	-- Dark towards the edges, as through two tubes, and faint scan lines.
	local edges: { { size: UDim2, at: UDim2, turn: number } } = {
		{ size = UDim2.fromScale(0.3, 1), at = UDim2.new(), turn = 0 },
		{ size = UDim2.fromScale(0.3, 1), at = UDim2.fromScale(0.7, 0), turn = 180 },
		{ size = UDim2.fromScale(1, 0.3), at = UDim2.new(), turn = 90 },
		{ size = UDim2.fromScale(1, 0.3), at = UDim2.fromScale(0, 0.7), turn = -90 },
	}
	for _, edge in edges do
		local frame = Instance.new("Frame")
		frame.Size, frame.Position = edge.size, edge.at
		frame.BackgroundColor3 = Color3.new(0, 0, 0)
		frame.BorderSizePixel = 0
		local gradient = Instance.new("UIGradient")
		gradient.Rotation = edge.turn :: number
		gradient.Transparency = NumberSequence.new(0.1, 1)
		gradient.Parent = frame
		frame.Parent = gui
	end
	for line = 0, 89 do
		local frame = Instance.new("Frame")
		frame.Size = UDim2.new(1, 0, 0, 1)
		frame.Position = UDim2.fromScale(0, line / 90)
		frame.BackgroundColor3 = Color3.new(0, 0, 0)
		frame.BackgroundTransparency = 0.86
		frame.BorderSizePixel = 0
		frame.Parent = gui
	end
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	overlay = gui
end

function NightVision.set(wanted: boolean)
	if wanted == on then
		return
	end
	on = wanted
	if on then
		build()
	else
		if grade then
			grade:Destroy()
			grade = nil
		end
		if overlay then
			overlay:Destroy()
			overlay = nil
		end
	end
end

return NightVision
