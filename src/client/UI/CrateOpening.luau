--!strict
-- Opening a crate, over everything else: a reel of cards runs past a marker, slows down, stops on one, and that one pops up.
-- The server has already decided what is in the crate; the reel only lands on it. A click skips the spin.
local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shop = require(ReplicatedStorage.Shared.Config.Shop)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Rigs = require(ReplicatedStorage.Shared.Config.WeaponRigs)
local Skins = require(ReplicatedStorage.Shared.Config.Skins)
local ShopLogic = require(ReplicatedStorage.Shared.Logic.Shop)
local Cosmetics = require(ReplicatedStorage.Shared.Models.Cosmetics)
local WeaponParts = require(ReplicatedStorage.Shared.Models.WeaponParts)
local Sfx = require("../Controllers/Sfx")
local Colors = require("./Theme")
local Kit = require("./Menu/Kit")
local Theme = require("./TacticalTheme")

export type Result = { crate: string, key: string, rubles: number }

local MIDDLE_X, MIDDLE_Y = Kit.WIDTH / 2, 430
local CARD_W, CARD_H, GAP = 236, 200, 10
local PITCH = CARD_W + GAP
local LENGTH, START, STOP = 55, 4, 50 -- cards on the reel, the one it starts at, the one it stops at
local SPIN_SECONDS, SKIP_SECONDS = 6.5, 0.35
local STOP_SPREAD = 0.45 -- how far from the middle of the card it may stop, in card widths
local TICK_GAP = 0.045 -- seconds; at full speed the cards pass faster than clicks can be told apart
local LEFT_TO_RIGHT = false -- true: the cards themselves move to the right

local SIDE = if LEFT_TO_RIGHT then -1 else 1
local WHITE = Color3.new(1, 1, 1)
local ACCENTS: { [string]: Color3 } = { Supply = Theme.Green, Military = Theme.Orange, BlackSite = Theme.Red }

local CrateOpening = {}

local random = Random.new()
local gui: ScreenGui? -- what is open; an animation whose screen is no longer this one ends
local queue: { Result } = {}
local show: (Result) -> ()

-- Small helpers ---------------------------------------------------------------------------------------------------

local function calm(): boolean
	return GuiService.ReducedMotionEnabled == true
end

local function tween(object: Instance, seconds: number, goal: { [string]: any }, style: Enum.EasingStyle?)
	TweenService:Create(object, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), goal):Play()
end

-- A frame that is placed by its middle, so it can turn and grow.
local function block(parent: Instance, x: number, y: number, w: number, h: number, fill: Color3?, line: Color3?): Frame
	local frame = Kit.rect(parent, x, y, w, h, fill, line)
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	return frame
end

local function round(object: Instance)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = object
end

local function fade(object: GuiObject, from: number, to: number, rotation: number)
	local gradient = Instance.new("UIGradient")
	gradient.Rotation = rotation
	gradient.Transparency = NumberSequence.new(from, to)
	gradient.Parent = object
end

-- Pictures --------------------------------------------------------------------------------------------------------

-- Parts seen from the left side of the gun, as large as they fit. `upright`: a hand weapon, which is laid on its side.
local function model(parent: Instance, w: number, h: number, placed: { any }, upright: boolean?)
	local view = Instance.new("ViewportFrame")
	view.BackgroundTransparency = 1
	view.Size = UDim2.fromOffset(w, h)
	view.Ambient = Color3.fromRGB(150, 150, 150)
	view.LightColor = Color3.fromRGB(255, 240, 220)
	view.LightDirection = Vector3.new(1, -1.2, 0.3)
	local low: Vector3, high: Vector3 = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, piece in placed do
		local part: BasePart, at: CFrame = piece.part, piece.at
		part.Anchored = true
		part.CFrame = at
		part.Parent = view
		local x, y, z = at.RightVector * part.Size.X / 2, at.UpVector * part.Size.Y / 2, at.LookVector * part.Size.Z / 2
		local half = Vector3.new(
			math.abs(x.X) + math.abs(y.X) + math.abs(z.X),
			math.abs(x.Y) + math.abs(y.Y) + math.abs(z.Y),
			math.abs(x.Z) + math.abs(y.Z) + math.abs(z.Z)
		)
		low, high = low:Min(at.Position - half) :: Vector3, high:Max(at.Position + half) :: Vector3
	end
	local middle, size = (low + high) / 2, high - low
	local camera = Instance.new("Camera")
	camera.FieldOfView = 20
	local long, tall = if upright then size.Y else size.Z, if upright then size.Z else size.Y
	local reach = math.max(long * h / w, tall) * 0.56 / math.tan(math.rad(10))
	local from = if upright then Vector3.new(-1, 0.2, 0.12) else Vector3.new(-1, 0.12, -0.2)
	camera.CFrame = CFrame.lookAt(middle + from.Unit * (reach + size.X), middle, if upright then Vector3.zAxis else Vector3.yAxis)
	camera.Parent = view
	view.CurrentCamera = camera
	view.Parent = parent
end

local function weaponOf(key: string): string
	return Skins[key].weapon or "AssaultRifle"
end

-- The real weapon in its skin. A ViewportFrame shows little of a SurfaceAppearance, so its colours go on as a plain texture.
local function skinned(key: string): { any }
	local list = WeaponParts.build(weaponOf(key), nil, false, key)
	if Skins[key].surface then
		for _, placed in list do
			local part = placed.part
			local look = part:FindFirstChildOfClass("SurfaceAppearance")
			if look and part:IsA("MeshPart") then
				part.TextureID = look.ColorMap
				look:Destroy()
			end
		end
	end
	return list
end

-- Simple icons, drawn in a square of side `s` round (x, y).
type Icon = (parent: Instance, x: number, y: number, s: number, color: Color3) -> ()
local ICONS: { [string]: Icon } = {
	outfit = function(parent, x, y, s, color) -- a jacket with its hood up
		local dark = color:Lerp(Theme.Bg, 0.55)
		for _, way in { -1, 1 } do
			block(parent, x + way * s * 0.27, y + s * 0.13, s * 0.15, s * 0.52, dark).Rotation = -way * 16
		end
		round(block(parent, x, y - s * 0.27, s * 0.36, s * 0.4, color))
		round(block(parent, x, y - s * 0.25, s * 0.22, s * 0.25, Theme.Bg))
		block(parent, x, y + s * 0.18, s * 0.42, s * 0.54, color)
		block(parent, x, y + s * 0.18, s * 0.025, s * 0.54, Theme.Bg)
		for _, way in { -1, 1 } do
			block(parent, x + way * s * 0.115, y + s * 0.3, s * 0.13, s * 0.12, dark)
		end
	end,
	emote = function(parent, x, y, s, color) -- a raised hand
		for finger, high in { 0.36, 0.44, 0.41, 0.31 } do
			round(block(parent, x + (finger - 2.5) * s * 0.125, y + s * (0.06 - high / 2), s * 0.105, s * high, color))
		end
		local thumb = block(parent, x + s * 0.32, y + s * 0.14, s * 0.11, s * 0.34, color)
		thumb.Rotation = 42
		round(thumb)
		block(parent, x, y + s * 0.17, s * 0.48, s * 0.32, color)
		block(parent, x, y + s * 0.41, s * 0.36, s * 0.12, color:Lerp(Theme.Bg, 0.55))
	end,
	effect = function(parent, x, y, s, color) -- a burst
		local dark = color:Lerp(Theme.Bg, 0.5)
		for ray = 0, 11 do
			local angle, long = math.rad(ray * 30), if ray % 2 == 0 then 0.22 else 0.13
			local far = s * (0.22 + long / 2)
			block(parent, x + math.sin(angle) * far, y - math.cos(angle) * far, s * 0.045, s * long, if ray % 2 == 0 then color else dark).Rotation = ray * 30
		end
		block(parent, x, y, s * 0.24, s * 0.24, color).Rotation = 45
		block(parent, x, y, s * 0.11, s * 0.11, WHITE).Rotation = 45
	end,
}

local function rarity(key: string): Color3
	return Colors.Rarity[Shop.Cosmetics[key].rarity]
end

local function picture(parent: Instance, x: number, y: number, w: number, h: number, key: string)
	local kind = Shop.Cosmetics[key].kind
	local box = Kit.rect(parent, x, y, w, h)
	if kind == "charm" then
		model(box, w, h, Cosmetics.charm(key, "AssaultRifle"))
	elseif kind == "skin" then
		model(box, w, h, skinned(key), Rigs[weaponOf(key)].grip == "Fist")
	else
		ICONS[kind](box, w / 2, h / 2, math.min(w, h), rarity(key):Lerp(WHITE, 0.15))
	end
end

-- Picture, name, and the colour of its rarity along the bottom.
local function card(parent: Instance, x: number, y: number, key: string): Frame
	local color = rarity(key)
	local slot = block(parent, x, y, CARD_W, CARD_H, Color3.fromRGB(38, 40, 40), Theme.Line)
	slot.ClipsDescendants = true
	local glow = Kit.rect(slot, 0, CARD_H * 0.35, CARD_W, CARD_H * 0.65, color)
	fade(glow, 1, 0.6, 90)
	picture(slot, 18, 12, CARD_W - 36, 132, key)
	if Shop.Cosmetics[key].kind == "skin" then
		Kit.text(slot, CARD_W / 2, 8, Items[weaponOf(key)].name:upper(), 15, Theme.Muted, "Center", CARD_W - 12)
	end
	Kit.text(slot, CARD_W / 2, CARD_H - 42, Shop.Cosmetics[key].name, 22, Theme.Text, "Center", CARD_W - 12)
	Kit.rect(slot, 0, CARD_H - 9, CARD_W, 9, color)
	return slot
end

-- The end: it pops up -----------------------------------------------------------------------------------------------

-- `fromX` is where on the screen the card stopped.
local function reveal(screen: ScreenGui, canvas: Frame, stage: Frame, result: Result, fromX: number)
	Kit.clear(stage)
	local thing, color = Shop.Cosmetics[result.key], rarity(result.key)
	local legendary, rare = thing.rarity == "Legendary", thing.rarity == "Rare"
	local moving = not calm()
	local y = 350

	if legendary then -- rays that turn slowly
		local fan = block(stage, MIDDLE_X, y, 10, 10)
		for index = 1, 9 do
			local ray = block(fan, 5, 5, 1500, 46 + 26 * (index % 3), color)
			ray.Rotation = index * 20
			ray.BackgroundTransparency = 0.86
			local gradient = Instance.new("UIGradient")
			gradient.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(1, 1) })
			gradient.Parent = ray
		end
		if moving then
			tween(fan, 40, { Rotation = 180 }, Enum.EasingStyle.Linear)
		end
	end
	for _, side in { 0, 1 } do -- light behind it, out to both edges
		local beam = Kit.rect(stage, side * MIDDLE_X, y - 130, MIDDLE_X, 260, color)
		beam.BackgroundTransparency = if legendary then 0.6 elseif rare then 0.72 else 0.85
		fade(beam, 1 - side, side, 0)
	end

	local item = block(stage, if moving then fromX else MIDDLE_X, if moving then MIDDLE_Y else y, 620, 400)
	item.ZIndex = 10
	picture(item, 0, 0, 620, 400, result.key)
	if moving then
		local scale = Instance.new("UIScale")
		scale.Scale = 0.33 -- the size it had on its card
		scale.Parent = item
		local seconds = if legendary then 0.6 else 0.4
		tween(scale, seconds, { Scale = 1 }, Enum.EasingStyle.Back)
		tween(item, seconds, { Position = UDim2.fromOffset(MIDDLE_X, y) }, Enum.EasingStyle.Quart)
	end
	if moving and (rare or legendary) then
		for index = 1, if legendary then 36 else 14 do -- sparks
			local angle, far = random:NextNumber(0, 2 * math.pi), random:NextNumber(260, if legendary then 760 else 480)
			local size = random:NextNumber(6, if legendary then 18 else 12)
			local bit = block(stage, MIDDLE_X, y, size, size * 0.4, if index % 3 == 0 then WHITE else color)
			bit.ZIndex = 9
			bit.Rotation = random:NextNumber(0, 360)
			tween(bit, 1, { Position = UDim2.fromOffset(MIDDLE_X + math.cos(angle) * far, y + math.sin(angle) * far + 80), Rotation = bit.Rotation + 300, BackgroundTransparency = 1 }, Enum.EasingStyle.Quart)
		end
	end
	if moving and legendary then
		local flash = Kit.rect(canvas, -Kit.WIDTH, -Kit.HEIGHT, Kit.WIDTH * 3, Kit.HEIGHT * 3, color:Lerp(WHITE, 0.5))
		flash.ZIndex = 50
		flash.BackgroundTransparency = 0.35
		tween(flash, 0.6, { BackgroundTransparency = 1 })
		task.delay(0.65, function()
			flash:Destroy()
		end)
	end

	Kit.text(stage, MIDDLE_X, 60, Shop.Crates[result.crate].name:upper(), 26, Theme.Muted, "Center", 900)
	Kit.text(stage, MIDDLE_X, 574, thing.name:upper(), 54, Theme.Text, "Center", 1200)
	block(stage, MIDDLE_X, 646, 420, 5, color)
	Kit.text(stage, MIDDLE_X, 660, string.upper(if thing.kind == "skin" then `{thing.rarity} {Items[weaponOf(result.key)].name} skin` else `{thing.rarity} {thing.kind}`), 28, color, "Center", 900)
	Kit.text(stage, MIDDLE_X, 704, thing.text, 24, Theme.Muted, "Center", 1000)
	if result.rubles > 0 then
		Kit.text(stage, MIDDLE_X, 746, `ALREADY OWNED: YOU GET {Kit.money(result.rubles)} ₽ INSTEAD`, 28, Theme.Orange, "Center", 1000).Name = "Duplicate"
	end
	Kit.button(stage, "CrateContinue", MIDDLE_X - 150, 806, 300, 58, "CONTINUE", "green", function()
		if gui ~= screen then
			return
		end
		gui = nil
		screen:Destroy()
		local waiting = table.remove(queue, 1)
		if waiting then
			show(waiting)
		end
	end)

	Sfx.play("Take")
	if legendary then
		Sfx.play("DoorSlam", { pitch = 0.6 })
		Sfx.play("Spark", { volume = 0.6 })
	elseif rare then
		Sfx.play("MagIn", { pitch = 0.8 })
	end
end

-- The reel -----------------------------------------------------------------------------------------------------------

-- One of the crate's own looks, as likely as the server makes it.
local function draw(odds: { { key: string, percent: number } }): string
	local left = random:NextNumber(0, 100)
	for _, outcome in odds do
		left -= outcome.percent
		if left < 0 then
			return outcome.key
		end
	end
	return odds[#odds].key
end

-- Returns where on the screen the middle of the winning card stopped; nil when the screen was closed.
local function spin(screen: ScreenGui, stage: Frame, result: Result, skipped: () -> boolean): number?
	local accent = ACCENTS[result.crate] or Theme.Orange
	local high = CARD_H + 32
	local top = MIDDLE_Y - high / 2
	Kit.text(stage, MIDDLE_X, 128, Shop.Crates[result.crate].name:upper(), 50, Theme.Text, "Center", 1200)
	block(stage, MIDDLE_X, 200, 220, 5, accent)

	local window = Kit.rect(stage, 0, top, Kit.WIDTH, high, Theme.Panel)
	window.ClipsDescendants = true
	local strip = Kit.rect(window, 0, 0, 0, high)
	local made: { [string]: Frame } = {} -- each look is built once and copied
	local cards: { Frame } = {}
	local odds = ShopLogic.odds(result.crate)
	for index = 1, LENGTH do
		local key = if index == STOP then result.key else draw(odds)
		local first = made[key]
		local slot = if first then first:Clone() else card(strip, 0, 0, key)
		made[key] = first or slot
		slot.Position = UDim2.fromOffset(SIDE * (index - 0.5) * PITCH, high / 2)
		slot.Parent = strip
		cards[index] = slot
	end
	task.spawn(function() -- the skins are there before their cards come past
		local views = {}
		for _, first in made do
			table.insert(views, first)
		end
		ContentProvider:PreloadAsync(views)
	end)
	for _, side in { 0, 1 } do -- both ends run into the dark
		local shade = Kit.rect(window, side * (Kit.WIDTH - 420), 0, 420, high, Theme.Bg)
		shade.ZIndex = 5
		fade(shade, side, 1 - side, 0)
	end
	for _, y in { top, top + high } do
		block(stage, MIDDLE_X, y, Kit.WIDTH, 3, accent).BackgroundTransparency = 0.3
	end
	local mark = block(stage, MIDDLE_X, MIDDLE_Y, 4, high + 28, Theme.Hazard)
	mark.ZIndex = 12

	-- `at` is the point of the strip that is under the marker.
	local function place(at: number)
		strip.Position = UDim2.fromOffset(MIDDLE_X - SIDE * at, 0)
		for index, slot in cards do
			slot.Visible = math.abs((index - 0.5) * PITCH - at) < MIDDLE_X + PITCH
		end
	end
	local first = (START - 0.5) * PITCH
	local last = (STOP - 0.5) * PITCH + random:NextNumber(-STOP_SPREAD, STOP_SPREAD) * CARD_W
	place(first)

	-- Two shutters in front of the reel slide apart.
	local shutters: { Frame } = {}
	for index, way in { -1, 1 } do
		local shutter = Kit.rect(window, 0, if way < 0 then 0 else high / 2, Kit.WIDTH, high / 2, Theme.Head, Theme.Line)
		shutter.ZIndex = 8
		Kit.rect(shutter, 0, if way < 0 then high / 2 - 8 else 0, Kit.WIDTH, 8, accent)
		shutters[index] = shutter
	end
	local function pause(seconds: number)
		local from = os.clock()
		while os.clock() - from < seconds and gui == screen and not skipped() do
			task.wait()
		end
	end
	Sfx.play("OpenCrate")
	pause(0.35)
	for index, shutter in shutters do
		tween(shutter, 0.4, { Position = UDim2.fromOffset(0, if index == 1 then -high / 2 else high) }, Enum.EasingStyle.Quart)
	end
	pause(0.3)

	local at, from, seconds, begun = first, first, SPIN_SECONDS, os.clock()
	local passed, lastTick, hurried = START - 1, 0, false
	while gui == screen do
		if skipped() and not hurried then -- the reel rushes to its end
			hurried, from, seconds, begun = true, at, SKIP_SECONDS, os.clock()
		end
		local left = 1 - math.min(1, (os.clock() - begun) / seconds)
		at = last - (last - from) * left ^ 4
		place(at)
		-- One click for each card that comes under the marker, lower as the reel slows down.
		local now = math.floor(at / PITCH)
		if now ~= passed and os.clock() - lastTick >= TICK_GAP then
			passed, lastTick = now, os.clock()
			Sfx.play("Shell", { volume = 0.7, pitch = 0.95 + 0.45 * left ^ 3 })
		end
		if left <= 0 then
			break
		end
		task.wait()
	end
	if gui ~= screen then
		return nil
	end

	local edge = cards[STOP]:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Color, edge.Thickness = rarity(result.key), 4
	end
	Sfx.play("Rack", { pitch = 0.9 })
	if not hurried then
		pause(0.8)
	end
	return if gui == screen then MIDDLE_X + SIDE * ((STOP - 0.5) * PITCH - last) else nil
end

-- Open and close ----------------------------------------------------------------------------------------------------

function show(result: Result)
	local canvas, screen = Kit.screen("HotzoneCrateOpening", 30)
	gui = screen
	canvas.BackgroundTransparency = 1
	local back = block(screen, 0, 0, 0, 0, Theme.Bg)
	back.Name = "Back"
	back.Position = UDim2.fromScale(0.5, 0.5)
	back.Size = UDim2.fromScale(1.5, 1.5) -- also behind the bar at the top of the screen
	back.Active = true
	back.ZIndex = 0
	local stage = Kit.rect(canvas, 0, 0, Kit.WIDTH, Kit.HEIGHT)
	stage.Name = "Stage"
	if calm() then
		reveal(screen, canvas, stage, result, MIDDLE_X)
		return
	end

	local hurry = false
	local skip = Instance.new("TextButton")
	skip.Name = "Skip"
	skip.BackgroundTransparency = 1
	skip.Text = ""
	skip.AutoButtonColor = false
	skip.Size = UDim2.fromOffset(Kit.WIDTH, Kit.HEIGHT)
	skip.ZIndex = 40
	skip.Parent = canvas
	Kit.text(skip, Kit.WIDTH - 40, Kit.HEIGHT - 76, "CLICK TO SKIP", 22, Theme.Muted, "Right")
	skip.Activated:Connect(function()
		hurry = true
	end)
	task.spawn(function()
		local stoppedAt = spin(screen, stage, result, function()
			return hurry
		end)
		if stoppedAt then
			skip:Destroy()
			reveal(screen, canvas, stage, result, stoppedAt)
		end
	end)
end

function CrateOpening.isOpen(): boolean
	return gui ~= nil
end

function CrateOpening.close()
	table.clear(queue)
	local old = gui
	gui = nil
	if old then
		old:Destroy()
	end
end

function CrateOpening.play(result: Result)
	if not Shop.Crates[result.crate] or not Shop.Cosmetics[result.key] then
		return
	end
	if gui then
		table.insert(queue, result) -- shown after CONTINUE
	else
		show(result)
	end
end

return CrateOpening
