--!strict
-- Studio only. A playtest showed copies of the player standing around after some monster attacks, and nothing in the code
-- makes any. For a few seconds after a hit this looks for them and prints what they are. Remove it once the cause is known.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local State = require("./State")

local WATCH = 4 -- seconds after a hit
local EVERY = 0.25

local player = Players.LocalPlayer

local BodyCheck = {}

local watchUntil = 0
local nextLook = 0
local lastHealth = 0
local reported: { [string]: boolean } = {}

local function report(key: string, text: string)
	if not reported[key] then
		reported[key] = true
		warn(`[BodyCheck] {text}`)
	end
end

local function look()
	local owners: { [Instance]: Player } = {}
	for _, other in Players:GetPlayers() do
		if other.Character then
			owners[other.Character] = other
		end
	end
	for _, item in workspace:GetDescendants() do
		if item:IsA("Humanoid") and item.Parent and not owners[item.Parent] then
			local body = item.Parent
			report(body:GetFullName(), `a body that belongs to nobody: {body:GetFullName()}, health {item.Health}`)
		end
	end
	local character = player.Character
	local camera = workspace.CurrentCamera
	local head = character and character:FindFirstChild("Head") :: BasePart?
	if not character or not camera or not head then
		return
	end
	local away = (camera.CFrame.Position - head.Position).Magnitude
	if away > 3 then
		report("camera", `the camera is {math.round(away * 10) / 10} studs from the own head`)
	end
	for _, part in character:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 1 and part.LocalTransparencyModifier < 0.9 then
			report("own " .. part.Name, `the own body is visible: {part:GetFullName()}, camera {math.round(away * 10) / 10} studs away`)
		end
	end
end

function BodyCheck.start()
	State.changed("health", function(health: State.Health)
		if State.run and health.health < lastHealth - 0.5 then
			watchUntil = os.clock() + WATCH
			table.clear(reported)
		end
		lastHealth = health.health
	end)
end

function BodyCheck.update()
	local now = os.clock()
	if RunService:IsStudio() and now < watchUntil and now >= nextLook then
		nextLook = now + EVERY
		look()
	end
end

return BodyCheck
