--!strict
-- A weapon skin up close: the real model in a 3D view that the player spins. Drag (or the right stick) turns it,
-- the wheel and the - and + buttons move nearer and farther. It turns slowly by itself until it is touched.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Items = require(ReplicatedStorage.Shared.Config.Items)
local Rigs = require(ReplicatedStorage.Shared.Config.WeaponRigs)
local Skins = require(ReplicatedStorage.Shared.Config.Skins)
local WeaponParts = require(ReplicatedStorage.Shared.Models.WeaponParts)
local Components = require("./Components")
local Colors = require("./Theme")
local Kit = require("./Menu/Kit")
local Theme = require("./TacticalTheme")

local VIEW_W, VIEW_H = 1140, 580
local FOV = 24
local DRAG = 0.4 -- degrees for each pixel of dragging
local STICK = 160 -- degrees a second with the stick fully over
local IDLE = 25 -- degrees a second while nobody has touched it
local PITCH_LIMIT = 70
local NEAR, FAR = 0.5, 1.6 -- of the distance at which the whole gun fits
local MARGIN = 1.04 -- air round the gun
local START_YAW, START_PITCH = 12, 8

local Viewer = {}

local gui: ScreenGui? = nil
local connections: { RBXScriptConnection } = {}

function Viewer.isOpen(): boolean
	return gui ~= nil
end

function Viewer.close()
	for _, connection in connections do
		connection:Disconnect()
	end
	table.clear(connections)
	local old = gui
	gui = nil
	if old then
		Components.unfocus(old)
		old:Destroy()
	end
end

function Viewer.open(key: string)
	local skin = Skins[key]
	if not skin then
		return
	end
	local back = GuiService.SelectedObject -- the eye button, to go back to with a gamepad
	Viewer.close()
	local weapon = skin.weapon or "AssaultRifle"
	local canvas, screen = Kit.screen("HotzoneSkinViewer", 9)
	gui = screen
	canvas.BackgroundTransparency = 0.25

	local panel = Kit.panel(canvas, (Kit.WIDTH - VIEW_W - 40) / 2, 70, VIEW_W + 40, 800, string.upper(skin.name))
	Kit.text(panel, 20, 54, `{string.upper(skin.rarity)} · {string.upper(Items[weapon].name)}`, 22, Colors.Rarity[skin.rarity])
	Kit.text(panel, 20, 84, skin.text, 20, Theme.Muted, "Left", VIEW_W)

	local function leave()
		Viewer.close()
		if back and back.Parent then
			Components.focus(back :: any)
		end
	end
	-- Made before the model, so there is a way out whatever happens to it.
	local cross = Kit.button(panel, "CrossViewer", VIEW_W - 18, 0, 58, 42, "X", "red", leave)
	cross.face.Modal = true -- frees the mouse in first person

	local box = Kit.rect(panel, 20, 118, VIEW_W, VIEW_H, Theme.Slot, Theme.Line)
	local view = Instance.new("ViewportFrame")
	view.Name = "Model"
	view.BackgroundTransparency = 1
	view.Size = UDim2.fromOffset(VIEW_W, VIEW_H)
	view.Ambient = Color3.fromRGB(160, 160, 160)
	view.LightColor = Color3.fromRGB(255, 240, 220)

	-- Every weapon lies level, its length along Z: hand weapons are built standing up, so they are tipped over.
	local tip = if Rigs[weapon].grip == "Fist" then CFrame.Angles(math.rad(-90), 0, 0) else CFrame.identity
	local placed = WeaponParts.preview(key)
	local low: Vector3, high: Vector3 = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, piece in placed do
		local part: BasePart, at: CFrame = piece.part, tip * piece.at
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
	local middle, half = (low + high) / 2, (high - low) / 2
	local tall = math.tan(math.rad(FOV / 2))
	local wide = tall * VIEW_W / VIEW_H

	local camera = Instance.new("Camera")
	camera.FieldOfView = FOV
	camera.Parent = view
	view.CurrentCamera = camera
	view.Parent = box

	-- How far the camera has to be so that every corner of the gun is in the picture, seen this way round.
	local function distance(facing: CFrame): number
		local need = half.Z -- end on it does not come closer than this
		for _, x in { -1, 1 } do
			for _, y in { -1, 1 } do
				for _, z in { -1, 1 } do
					local corner = facing:VectorToObjectSpace(half * Vector3.new(x, y, z))
					-- In camera space the camera looks along -Z, so a corner with a larger Z is nearer to it.
					need = math.max(need, corner.Z + math.abs(corner.X) / wide, corner.Z + math.abs(corner.Y) / tall)
				end
			end
		end
		return need * MARGIN + half.Z
	end

	local yaw, pitch, zoom = START_YAW, START_PITCH, 1
	local touched = GuiService.ReducedMotionEnabled == true
	local function aim()
		-- From the left side of the gun at yaw 0, like the pictures of it.
		local around = CFrame.Angles(0, math.rad(yaw), 0) * CFrame.Angles(0, 0, math.rad(pitch))
		local from = around:VectorToWorldSpace(Vector3.new(-1, 0, 0))
		local facing = CFrame.lookAt(middle + from, middle)
		camera.CFrame = CFrame.lookAt(middle + from * distance(facing) * zoom, middle)
		view.LightDirection = -from + Vector3.new(0, -0.8, 0) -- lit from where it is seen
	end
	local function turn(right: number, up: number)
		touched = true
		yaw = (yaw - right) % 360
		pitch = math.clamp(pitch + up, -PITCH_LIMIT, PITCH_LIMIT)
		aim()
	end
	local function move(by: number)
		touched = true
		zoom = math.clamp(zoom * by, NEAR, FAR)
		aim()
	end
	aim()

	local surface = Instance.new("TextButton")
	surface.Name = "Spin"
	surface.BackgroundTransparency = 1
	surface.Text = ""
	surface.AutoButtonColor = false
	surface.Selectable = false
	surface.Size = UDim2.fromOffset(VIEW_W, VIEW_H)
	surface.Parent = box
	local held: InputObject? = nil
	local last = Vector3.zero
	table.insert(connections, surface.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			held, last, touched = input, input.Position, true
		end
	end))
	table.insert(connections, surface.InputChanged:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseWheel then
			move(if input.Position.Z > 0 then 0.9 else 1.1)
		end
	end))
	local stick = Vector2.zero
	table.insert(connections, UserInputService.InputChanged:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Thumbstick2 then
			stick = if input.Position.Magnitude > 0.15 then Vector2.new(input.Position.X, input.Position.Y) else Vector2.zero
		elseif held and (input.UserInputType == Enum.UserInputType.MouseMovement or input == held) then
			local by = input.Position - last
			last = input.Position
			turn(by.X * DRAG, by.Y * DRAG)
		end
	end))
	table.insert(connections, UserInputService.InputEnded:Connect(function(input)
		if held and (input == held or input.UserInputType == held.UserInputType) then
			held = nil
		end
	end))
	table.insert(connections, UserInputService.InputBegan:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.ButtonB then
			leave()
		end
	end))
	table.insert(connections, RunService.RenderStepped:Connect(function(dt)
		if stick ~= Vector2.zero then
			turn(stick.X * STICK * dt, -stick.Y * STICK * dt)
		elseif not touched then
			yaw = (yaw + IDLE * dt) % 360
			aim()
		end
	end))

	Kit.text(panel, 20, 728, "DRAG TO SPIN · SCROLL TO ZOOM", 22, Theme.Muted)
	Kit.button(panel, "ZoomOut", 800, 718, 64, 54, "−", "plain", function()
		move(1.15)
	end)
	Kit.button(panel, "ZoomIn", 872, 718, 64, 54, "+", "plain", function()
		move(0.87)
	end)
	local close = Kit.button(panel, "CloseViewer", 948, 718, 212, 54, "BACK", "green", leave)
	close.face.Modal = true -- frees the mouse in first person
	Components.focus(close.face)
end

return Viewer
