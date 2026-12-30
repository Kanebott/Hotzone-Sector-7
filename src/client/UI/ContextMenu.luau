--!strict
-- The small menu that a right click opens on an item.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local Theme = require("./TacticalTheme")

export type Option = { name: string, text: string, color: Color3?, pick: () -> () }

local WIDTH, ROW = 210, 40

local ContextMenu = {}

local gui: ScreenGui?

function ContextMenu.close()
	if gui then
		gui:Destroy()
		gui = nil
	end
end

function ContextMenu.open(options: { Option })
	ContextMenu.close()
	if #options == 0 then
		return
	end
	local screen = Instance.new("ScreenGui")
	screen.Name = "HotzoneContext"
	screen.DisplayOrder = 30
	screen.ResetOnSpawn = false
	screen.ScreenInsets = Enum.ScreenInsets.None -- so the mouse position is a position on this screen
	gui = screen

	-- A click anywhere else closes the menu.
	local away = Instance.new("TextButton")
	away.Name = "Away"
	away.Text = ""
	away.BackgroundTransparency = 1
	away.Size = UDim2.fromScale(1, 1)
	away.Selectable = false
	away.Parent = screen
	away.Activated:Connect(ContextMenu.close)
	away.MouseButton2Click:Connect(ContextMenu.close)

	local height = #options * ROW
	local mouse = UserInputService:GetMouseLocation()
	local panel = Instance.new("Frame")
	panel.BackgroundColor3 = Theme.Panel
	panel.BorderSizePixel = 0
	panel.Size = UDim2.fromOffset(WIDTH, height)
	panel.ZIndex = 2
	panel.Parent = screen
	local stroke = Instance.new("UIStroke")
	stroke.Color = Theme.Bright
	stroke.Thickness = 1.5
	stroke.Parent = panel

	for index, option in options do
		local button = Instance.new("TextButton")
		button.Name = `Context{option.name}`
		button.BackgroundColor3 = Theme.Slot
		button.BorderSizePixel = 0
		button.Position = UDim2.fromOffset(0, (index - 1) * ROW)
		button.Size = UDim2.fromOffset(WIDTH, ROW - 1)
		button.FontFace = Theme.Bold
		button.TextSize = 19
		button.TextColor3 = option.color or Theme.Text
		button.Text = option.text
		button.ZIndex = 3
		button.Parent = panel
		button.Activated:Connect(function()
			ContextMenu.close()
			option.pick()
		end)
	end

	screen.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local size = screen.AbsoluteSize
	panel.Position = UDim2.fromOffset(
		math.max(0, math.min(mouse.X, size.X - WIDTH)),
		math.max(0, math.min(mouse.Y, size.Y - height))
	)
end

return ContextMenu
