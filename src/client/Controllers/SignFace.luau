--!strict
-- Writing on a sign in the depot: a surface on the front of a marker part, with lines that scale to it.
local Players = game:GetService("Players")

local SignFace = {}

function SignFace.text(parent: Instance, y: number, height: number, font: Enum.Font, color: Color3): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Position = UDim2.fromScale(0.03, y)
	label.Size = UDim2.fromScale(0.94, height)
	label.Font = font
	label.TextScaled = true
	label.TextColor3 = color
	label.Text = ""
	label.Parent = parent
	return label
end

function SignFace.surface(part: Instance): SurfaceGui
	local gui = Instance.new("SurfaceGui")
	gui.Name = `Sign{part.Name}`
	gui.Adornee = part :: BasePart
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0.25
	gui.MaxDistance = 160
	gui.ResetOnSpawn = false
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return gui
end

return SignFace
