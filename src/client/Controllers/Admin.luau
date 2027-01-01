--!strict
-- What the developer tools do on this device: flying, noclip, speed in the depot and the x-ray view. The server
-- switches them on with attributes on the player, and only for the accounts it knows.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Game = require(ReplicatedStorage.Shared.Config.Game)
local State = require("./State")

local FLY_SPEED = 40

local player = Players.LocalPlayer

local Admin = {
	up = false, -- the touch buttons
	down = false,
}

local mover: LinearVelocity?
local solid: { [BasePart]: boolean } = setmetatable({}, { __mode = "k" }) :: any -- what noclip took the walls from
local walk: { humanoid: Humanoid, speed: number }?
local marks: { [Instance]: Highlight } = setmetatable({}, { __mode = "k" }) :: any
local scanned = 0

local function held(...: Enum.KeyCode): boolean
	if UserInputService:GetFocusedTextBox() then
		return false
	end
	for _, key in { ... } do
		if UserInputService:IsKeyDown(key) or UserInputService:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, key) then
			return true
		end
	end
	return false
end

local function fly(root: BasePart, humanoid: Humanoid)
	local on = player:GetAttribute("AdminFly") == true and humanoid.Health > 0
	if not on then
		if mover then
			mover:Destroy()
			mover = nil
			humanoid.PlatformStand = false
		end
		return
	end
	local current = mover
	if not current or current.Parent ~= root then
		if current then
			current:Destroy()
		end
		local attachment = root:FindFirstChild("RootAttachment") :: Attachment?
		if not attachment then
			return
		end
		local created = Instance.new("LinearVelocity")
		created.Attachment0 = attachment
		created.MaxForce = math.huge
		created.RelativeTo = Enum.ActuatorRelativeTo.World
		created.Parent = root
		mover, current = created, created
	end
	local move = humanoid.MoveDirection -- keys, stick and thumbstick alike
	local look = workspace.CurrentCamera.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	-- Forwards goes where the camera points, up and down included.
	local climb = if flat.Magnitude > 0.01 then move:Dot(flat.Unit) * look.Y else 0
	local rise = if Admin.up or held(Enum.KeyCode.Space, Enum.KeyCode.ButtonA) then 1 else 0
	local sink = if Admin.down or held(Enum.KeyCode.LeftControl, Enum.KeyCode.ButtonB) then 1 else 0
	local speed = FLY_SPEED * ((player:GetAttribute("AdminSpeed") :: number?) or 1)
	;(current :: LinearVelocity).VectorVelocity = (move + Vector3.new(0, climb + rise - sink, 0)) * speed
end

local function noclip(character: Model)
	if player:GetAttribute("AdminNoclip") then
		for _, part in character:GetDescendants() do
			if part:IsA("BasePart") and part.CanCollide then
				solid[part] = true
				part.CanCollide = false
			end
		end
	elseif next(solid) then
		for part in solid do
			part.CanCollide = true
		end
		table.clear(solid)
	end
end

-- In a raid the server sets the speed; in the depot nobody else does.
local function stride(humanoid: Humanoid)
	local boost = (player:GetAttribute("AdminSpeed") :: number?) or 1
	if State.run == nil and boost > 1 then
		if not walk or walk.humanoid ~= humanoid then
			walk = { humanoid = humanoid, speed = humanoid.WalkSpeed }
		end
		humanoid.WalkSpeed = Game.WalkSpeed * boost
	elseif walk then
		if State.run == nil then
			walk.humanoid.WalkSpeed = walk.speed
		end
		walk = nil
	end
end

local function mark(model: Instance, color: Color3, wanted: { [Instance]: boolean })
	wanted[model] = true
	local found = marks[model]
	if found and found.Parent then
		return
	end
	local highlight = Instance.new("Highlight")
	highlight.Adornee = model
	highlight.FillColor = color
	highlight.FillTransparency = 0.6
	highlight.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
	highlight.Parent = model
	marks[model] = highlight
end

local function xray()
	local wanted: { [Instance]: boolean } = {}
	if player:GetAttribute("AdminEsp") then
		for _, other in Players:GetPlayers() do
			if other ~= player and other.Character then
				mark(other.Character, Color3.fromRGB(90, 170, 255), wanted)
			end
		end
		local folder = workspace:FindFirstChild("Mutants")
		if folder then
			for _, model in folder:GetChildren() do
				mark(model, Color3.fromRGB(230, 70, 60), wanted)
			end
		end
	end
	for model, highlight in marks do
		if not wanted[model] then
			highlight:Destroy()
			marks[model] = nil
		end
	end
end

function Admin.start()
	-- After the other controllers, so that the speed set here is the one that stays.
	RunService.Heartbeat:Connect(function(dt)
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if character and humanoid and root and root:IsA("BasePart") then
			if mover then
				humanoid.PlatformStand = true
			end
			fly(root, humanoid)
			stride(humanoid)
		end
		scanned += dt
		if scanned > 0.5 then
			scanned = 0
			xray()
		end
	end)
	RunService.Stepped:Connect(function()
		local character = player.Character
		if character then
			noclip(character)
		end
	end)
end

return Admin
