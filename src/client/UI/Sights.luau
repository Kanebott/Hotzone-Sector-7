--!strict
-- What the player sees through an optic: the dot, or the dark ring and the cross of a scope. The model of the optic is
-- hidden meanwhile (see Viewmodel), so nothing solid is in front of the eye.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Attachments = require(ReplicatedStorage.Shared.Config.Attachments)
local Components = require("./Components")
local FirstPerson = require("../Controllers/FirstPerson")
local State = require("../Controllers/State")

local BLACK = Color3.fromRGB(4, 5, 5)
local GLASS = Color3.fromRGB(16, 17, 18)
local DOT = Color3.fromRGB(255, 46, 32)
local MIDDLE = Vector2.new(0.5, 0.5)

local Sights = {}

local views: { [string]: Frame } = {}

local function middle(parent: Instance, size: UDim2): Frame
	local frame = Components.frame(parent, size, UDim2.fromScale(0.5, 0.5))
	frame.AnchorPoint = MIDDLE
	return frame
end

local function round(object: GuiObject)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(1, 0)
	corner.Parent = object
end

local function square(object: GuiObject)
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.Parent = object
end

local function ring(parent: Instance, share: number, thickness: number, color: Color3): Frame
	local circle = middle(parent, UDim2.fromScale(share, share))
	square(circle)
	round(circle)
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = thickness
	stroke.Color = color
	stroke.Parent = circle
	return circle
end

local function solid(parent: Instance, size: UDim2, position: UDim2, color: Color3): Frame
	local frame = Components.frame(parent, size, position)
	frame.AnchorPoint = MIDDLE
	frame.BackgroundTransparency = 0
	frame.BackgroundColor3 = color
	frame.BorderSizePixel = 0
	return frame
end

local function build(root: Frame)
	local redDot = Components.frame(root, UDim2.fromScale(1, 1))
	redDot.Name = "RedDotView"
	ring(redDot, 0.62, 16, GLASS)
	round(solid(redDot, UDim2.fromOffset(7, 7), UDim2.fromScale(0.5, 0.5), DOT))
	views.RedDot = redDot

	local scope = Components.frame(root, UDim2.fromScale(1, 1))
	scope.Name = "ScopeView"
	-- A ring so thick that it covers everything round the glass, on any screen.
	ring(scope, 0.9, 2000, BLACK)
	local cross = middle(scope, UDim2.fromScale(0.9, 0.9))
	square(cross)
	solid(cross, UDim2.new(1, 0, 0, 1), UDim2.fromScale(0.5, 0.5), BLACK)
	solid(cross, UDim2.new(0, 1, 1, 0), UDim2.fromScale(0.5, 0.5), BLACK)
	for _, at in { 0.13, 0.87 } do
		solid(cross, UDim2.new(0.26, 0, 0, 4), UDim2.fromScale(at, 0.5), BLACK)
		solid(cross, UDim2.new(0, 4, 0.26, 0), UDim2.fromScale(0.5, at), BLACK)
	end
	for step = 1, 4 do
		solid(cross, UDim2.new(0.03, 0, 0, 1), UDim2.fromScale(0.5, 0.5 + step * 0.05), BLACK)
	end
	views.Scope = scope
	for _, view in views do
		view.Visible = false
	end
end

function Sights.start()
	local root = Components.screen("HotzoneSights", 1, Enum.ScreenInsets.None)
	build(root)
end

function Sights.update()
	local stack = State.held()
	local optic = if stack and stack.mods then stack.mods.Optic else nil
	local through = FirstPerson.motion.aim
	through = through * through * (3 - 2 * through)
	for id, view in views do
		view.Visible = State.run ~= nil and id == optic and through > Attachments.LookThrough
	end
end

return Sights
