--!strict
-- What the player sees through an optic. Red dot and holographic: the gun stays in view, the reticle sits on its glass. Scope: the eyepiece in front
-- of the eye, the crosshair, and a dark edge that swims with the hand. The gun is hidden then (see Viewmodel).
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Art = require(ReplicatedStorage.Shared.Config.SightArt)
local Scope = require(ReplicatedStorage.Shared.Logic.Scope)
local Components = require("./Components")
local FirstPerson = require("../Controllers/FirstPerson")
local State = require("../Controllers/State")

local INK = Color3.fromRGB(5, 6, 7)
local BODY = Color3.fromRGB(15, 14, 13)
local DOT = Color3.fromRGB(255, 34, 20)
local MIDDLE = Vector2.new(0.5, 0.5)
local GLASS = 0.87 -- of the screen's height
local FIRST = 0.67 -- of its size when the eye reaches the scope
local SHADES = 14 -- rings of the soft dark edge
local RUBBER = { 0.16, 0.12, 0.1, 0.14, 0.2, 0.26, 0.22, 0.12 } -- brightness of the stand-in's rings, from the glass outwards
local CUP = 0.95 -- how far the stand-in reaches out, in glass sizes on every side

local Sights = {}

local gui: ScreenGui
local root: Frame
local dot: Frame
local dotParts: { [Frame]: number } = {} -- and how clear each one is
local holo: Frame
local holoParts: { [Frame]: number } = {}
local holoRings: { [UIStroke]: number } = {}
local scope: Frame
local glass: Frame
local power: TextButton -- the magnification; a tap steps it, for touch screens
local shades: { { frame: Frame, stroke: UIStroke } } = {}
local rubber: { UIStroke } = {}
local sides: { Frame } = {}
local corners: { UIGradient } = {}
local blur: DepthOfFieldEffect?

local function middle(parent: Instance, size: UDim2, position: UDim2?): Frame
	local frame = Components.frame(parent, size, position or UDim2.fromScale(0.5, 0.5))
	frame.AnchorPoint = MIDDLE
	return frame
end

local function round(object: GuiObject)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(1, 0)
	corner.Parent = object
end

local function solid(parent: Instance, size: UDim2, position: UDim2, color: Color3): Frame
	local frame = middle(parent, size, position)
	frame.BackgroundTransparency = 0
	frame.BackgroundColor3 = color
	frame.BorderSizePixel = 0
	return frame
end

local function ring(parent: Instance, color: Color3): (Frame, UIStroke)
	local circle = middle(parent, UDim2.fromScale(1, 1))
	round(circle)
	local stroke = Instance.new("UIStroke")
	stroke.Color = color
	stroke.Parent = circle
	return circle, stroke
end

local function buildDot()
	dot = middle(root, UDim2.fromOffset(40, 40))
	dot.Name = "RedDotView"
	dot.Visible = false
	for _, layer in { { 20, 0.93 }, { 15, 0.87 }, { 10, 0.72 }, { 6, 0 } } do
		local part = solid(dot, UDim2.fromOffset(layer[1], layer[1]), UDim2.fromScale(0.5, 0.5), DOT)
		round(part)
		dotParts[part] = layer[2]
	end
	local heart = solid(dot, UDim2.fromOffset(2, 2), UDim2.fromScale(0.5, 0.5), Color3.fromRGB(255, 170, 140))
	round(heart)
	dotParts[heart] = 0
end

-- A thin ring with a dot in the middle and a tick on each of its four sides.
local function buildHolo()
	holo = middle(root, UDim2.fromOffset(60, 60))
	holo.Name = "HoloSightView"
	holo.Visible = false
	for _, layer in { { 5, 0.75 }, { 2, 0 } } do
		local circle, stroke = ring(holo, DOT)
		circle.Size = UDim2.fromOffset(40, 40)
		stroke.Thickness = layer[1]
		holoRings[stroke] = layer[2]
	end
	for _, layer in { { 8, 0.85 }, { 4, 0 } } do
		local part = solid(holo, UDim2.fromOffset(layer[1], layer[1]), UDim2.fromScale(0.5, 0.5), DOT)
		round(part)
		holoParts[part] = layer[2]
	end
	for _, side in { Vector2.new(1, 0), Vector2.new(-1, 0), Vector2.new(0, 1), Vector2.new(0, -1) } do
		local size = if side.X ~= 0 then UDim2.fromOffset(9, 2) else UDim2.fromOffset(2, 9)
		holoParts[solid(holo, size, UDim2.new(0.5, side.X * 21, 0.5, side.Y * 21), DOT)] = 0
	end
end

local function buildCross()
	local cross = middle(glass, UDim2.fromScale(1, 1))
	cross.Name = "Cross"
	cross.ZIndex = 2
	local function line(x: number, y: number, w: number, h: number, thick: number)
		local size = if w > 0 then UDim2.new(w, 0, 0, thick) else UDim2.new(0, thick, h, 0)
		solid(cross, size, UDim2.fromScale(0.5 + x, 0.5 + y), INK)
	end
	-- Thin near the middle, which stays open; thick posts left, right and below.
	line(-0.161, 0, 0.298, 0, 1)
	line(0.161, 0, 0.298, 0, 1)
	line(0, -0.161, 0, 0.298, 1)
	line(0, 0.161, 0, 0.298, 1)
	line(-0.4, 0, 0.2, 0, 5)
	line(0.4, 0, 0.2, 0, 5)
	line(0, 0.4, 0, 0.2, 5)
	for step = 1, 5 do
		local far = step * 0.05
		for _, at in { Vector2.new(far, 0), Vector2.new(-far, 0), Vector2.new(0, far) } do
			round(solid(cross, UDim2.fromOffset(4, 4), UDim2.fromScale(0.5 + at.X, 0.5 + at.Y), INK))
		end
		if step < 5 then
			line(0, far + 0.025, 0.066 - step * 0.01, 0, 1)
		end
	end
	round(solid(cross, UDim2.fromOffset(4, 4), UDim2.fromScale(0.5, 0.5), DOT))
end

local function buildScope()
	scope = Components.frame(root, UDim2.fromScale(1, 1))
	scope.Name = "ScopeView"
	scope.Visible = false
	glass = middle(scope, UDim2.fromScale(GLASS, GLASS))
	glass.Name = "Glass"
	buildCross()
	for index = 1, SHADES do
		local frame, stroke = ring(glass, Color3.new())
		frame.ZIndex = 3
		-- Every ring lies over the ones further in, so together they get darker towards the edge.
		stroke.Transparency = 1 - (index / SHADES) ^ 1.5
		shades[index] = { frame = frame, stroke = stroke }
	end
	if Art.Eyepiece ~= 0 then
		local picture = Instance.new("ImageLabel")
		picture.Name = "Eyepiece"
		picture.BackgroundTransparency = 1
		picture.AnchorPoint = MIDDLE
		picture.Position = UDim2.fromScale(0.5, 0.5)
		picture.Size = UDim2.fromScale(1 / Art.Hole, 1 / Art.Hole)
		picture.Image = `rbxassetid://{Art.Eyepiece}`
		picture.ZIndex = 4
		picture.Parent = glass
	else
		for index, light in RUBBER do
			local wide = 2 * CUP / #RUBBER
			local frame, stroke = ring(glass, Color3.fromHSV(0.08, 0.12, light))
			frame.Size = UDim2.fromScale(1 + (index - 1) * wide, 1 + (index - 1) * wide)
			frame.ZIndex = 4
			-- Light from the upper left, as on the rest of the gun.
			local shine = Instance.new("UIGradient")
			shine.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(90, 92, 100))
			shine.Rotation = 40
			shine.Parent = stroke
			rubber[index] = stroke
		end
	end
	for index = 1, 4 do
		local side = Components.frame(scope, UDim2.new())
		side.BackgroundTransparency = 0
		side.BackgroundColor3 = BODY
		side.BorderSizePixel = 0
		side.ZIndex = 5
		sides[index] = side
	end
	power = Instance.new("TextButton")
	power.Name = "Magnification"
	power.AnchorPoint = MIDDLE
	power.Position = UDim2.fromScale(0.5, 0.86)
	power.Size = UDim2.fromOffset(190, 34)
	power.BackgroundTransparency = 1
	power.Font = Enum.Font.GothamBold
	power.TextSize = 18
	power.TextColor3 = Color3.fromRGB(235, 235, 225)
	power.TextStrokeTransparency = 0.3
	power.ZIndex = 6
	power.Selectable = false
	power.Parent = scope
	power.Activated:Connect(function()
		FirstPerson.zoom(1, true)
	end)
end

-- The corners get darker while the eye concentrates on the sight.
local function buildCorners()
	for _, turn in { 0, 90 } do
		local frame = Components.frame(root, UDim2.fromScale(1, 1))
		frame.BackgroundColor3 = Color3.new()
		frame.ZIndex = 0
		local gradient = Instance.new("UIGradient")
		gradient.Rotation = turn
		gradient.Parent = frame
		table.insert(corners, gradient)
	end
end

local lastDark = -1
local function darken(share: number)
	if math.abs(share - lastDark) < 0.01 and (share > 0 or lastDark == 0) then
		return
	end
	lastDark = share
	for _, gradient in corners do
		local frame = gradient.Parent :: Frame
		frame.BackgroundTransparency = if share > 0 then 0 else 1
		gradient.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1 - 0.38 * share),
			NumberSequenceKeypoint.new(0.28, 1),
			NumberSequenceKeypoint.new(0.72, 1),
			NumberSequenceKeypoint.new(1, 1 - 0.38 * share),
		})
	end
end

-- The gun is too close to be sharp when the eye looks far ahead.
local function soften(share: number)
	local effect = blur
	if not effect then
		local new = Instance.new("DepthOfFieldEffect")
		new.Name = "HotzoneAim"
		new.FarIntensity = 0
		new.FocusDistance = 60
		new.InFocusRadius = 54
		new.Parent = Lighting
		blur, effect = new, new
	end
	local shown = effect :: DepthOfFieldEffect
	shown.Enabled = share > 0.05
	shown.NearIntensity = 0.3 * share
end

local function lookIn(through: number)
	local height = gui.AbsoluteSize.Y / (root:FindFirstChildOfClass("UIScale") :: UIScale).Scale
	local width = gui.AbsoluteSize.X / (root:FindFirstChildOfClass("UIScale") :: UIScale).Scale
	local share = GLASS * (FIRST + (1 - FIRST) * through)
	glass.Size = UDim2.fromScale(share * height / math.max(width, 1), share)
	local side = share * height

	-- The dark edge: wide while the eye comes in, and never quite centred.
	local turn = FirstPerson.motion.turn
	local now = os.clock()
	local x = math.clamp(turn.X * 0.02, -0.07, 0.07) + 0.012 * math.sin(now * 0.9) + 0.1 * (1 - through)
	local y = math.clamp(-turn.Y * 0.02, -0.07, 0.07) + 0.012 * math.sin(now * 1.3 + 1) - 0.08 * (1 - through)
	local clear = 0.3 + 0.5 * through
	local wide = 0.2 / SHADES -- of the glass, on each side
	for index, shade in shades do
		local size = clear + 2 * wide * (index - 1)
		shade.frame.Size = UDim2.fromScale(size, size)
		shade.frame.Position = UDim2.fromScale(0.5 + x, 0.5 + y)
		-- The last one reaches past the edge of the glass, under the eyepiece.
		shade.stroke.Thickness = if index == SHADES then side * 0.45 else side * wide + 0.5
	end
	for _, stroke in rubber do
		stroke.Thickness = side * CUP / #RUBBER + 1
	end
	-- Whatever is outside the eyepiece on wide screens.
	local reach = side * (if #rubber > 0 then 0.5 + CUP * 0.7 else 0.5 / Art.Hole) - 2
	local left, top = math.max(0, width / 2 - reach), math.max(0, height / 2 - reach)
	sides[1].Size = UDim2.fromOffset(left, height)
	sides[2].Position, sides[2].Size = UDim2.fromOffset(width - left, 0), UDim2.fromOffset(left, height)
	sides[3].Size = UDim2.fromOffset(width, top)
	sides[4].Position, sides[4].Size = UDim2.fromOffset(0, height - top), UDim2.fromOffset(width, top)
end

function Sights.start()
	root, gui = Components.screen("HotzoneSights", 1, Enum.ScreenInsets.None)
	buildCorners()
	buildDot()
	buildHolo()
	buildScope()
end

function Sights.update()
	local stack = State.held()
	local optic = if stack and stack.mods then stack.mods.Optic else nil
	local motion = FirstPerson.motion
	local inRun = State.run ~= nil
	local up = if inRun then motion.aim else 0

	local lit = if inRun and optic == "RedDot" then math.clamp((up - 0.75) / 0.2, 0, 1) else 0
	dot.Visible = lit > 0
	if lit > 0 then
		for part, clear in dotParts do
			part.BackgroundTransparency = 1 - (1 - clear) * lit
		end
	end

	local ringed = if inRun and optic == "HoloSight" then math.clamp((up - 0.75) / 0.2, 0, 1) else 0
	holo.Visible = ringed > 0
	if ringed > 0 then
		for part, clear in holoParts do
			part.BackgroundTransparency = 1 - (1 - clear) * ringed
		end
		for stroke, clear in holoRings do
			stroke.Transparency = 1 - (1 - clear) * ringed
		end
	end

	local inside = inRun and Scope.is(optic) and motion.through > 0
	scope.Visible = inside
	if inside then
		lookIn(motion.through)
		local magnification = FirstPerson.magnification()
		power.Visible = magnification ~= nil
		power.Text = if magnification then `{magnification}x   [wheel / Z]` else ""
	end
	darken(if inside then 0 else up)
	soften(if inside then 0 else up)
end

return Sights
