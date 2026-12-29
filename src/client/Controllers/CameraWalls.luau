--!strict
-- Keeps the camera on the player's side of walls. Roblox does this only for visible parts, but the solid shapes
-- of the maps are invisible boxes behind meshes that nothing can hit.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local RADIUS = 0.6 -- keeps the edges of the picture out of the wall too
local HIDE_BELOW = 2 -- studs: closer than this the own character would fill the screen

local CameraWalls = {}

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true

local hidden = false

local function hide(character: Instance, on: boolean)
	if not on and not hidden then
		return
	end
	hidden = on
	for _, part in character:GetDescendants() do
		if part:IsA("BasePart") then
			part.LocalTransparencyModifier = if on then 1 else 0
		end
	end
end

local function step()
	local character = Players.LocalPlayer.Character
	local camera = workspace.CurrentCamera
	if not character or not camera then
		return
	end
	local focus = camera.Focus.Position
	local offset = camera.CFrame.Position - focus
	local distance = offset.Magnitude
	if distance < 1 then
		hidden = false -- first person: Roblox hides the character itself
		return
	end

	local ignore: { Instance } = {}
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(ignore, player.Character)
		end
	end
	params.FilterDescendantsInstances = ignore

	-- The sphere misses walls it already touches at the start, the ray finds those.
	local sphere = workspace:Spherecast(focus, RADIUS, offset, params)
	local ray = workspace:Raycast(focus, offset, params)
	local free = math.min(
		if sphere then sphere.Distance else distance,
		if ray then math.max(0, ray.Distance - RADIUS) else distance
	)
	if free < distance then
		camera.CFrame = camera.CFrame.Rotation + focus + offset.Unit * free
	end
	hide(character, free < HIDE_BELOW)
end

function CameraWalls.start()
	-- After the camera script and the recoil.
	RunService:BindToRenderStep("HotzoneCameraWalls", Enum.RenderPriority.Camera.Value + 2, step)
end

return CameraWalls
