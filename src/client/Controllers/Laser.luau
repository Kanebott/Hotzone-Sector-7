--!strict
-- Laser sights: a red line from the gun to where its shot would end. The own one is worked out here every frame, the
-- others' come from the server (the character's "Laser" attribute).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Hit = require(Shared.Logic.Hit)
local Net = require(Shared.Net)
local Combat = require("./Combat")
local Mutants = require("./Mutants")
local NightVision = require("./NightVision")
local State = require("./State")
local Viewmodel = require("./Viewmodel")

local SEND_EVERY = 0.1
local OFF = Vector3.new(0, -9999, 0) -- far below the map: nothing to show
local PLAYER_RADIUS = 2.2 -- the same as CombatService
local RED = Color3.fromRGB(255, 18, 12)

type Line = { from: Attachment, to: Attachment, beam: Beam, dot: Part }

local me = Players.LocalPlayer

local Laser = {}

local holder: Part? -- carries the ends of the beams
local lines: { [Player]: Line } = {}
local sent = 0
local sending = false

local function line(player: Player): Line
	local old = lines[player]
	if old and old.dot.Parent and old.beam.Parent then
		return old
	end
	local at = holder
	if not at or at.Parent ~= workspace.CurrentCamera then
		local new = Instance.new("Part")
		new.Name = "HotzoneLasers"
		new.Anchored = true
		new.Transparency = 1
		new.Size = Vector3.one * 0.05
		new.CanCollide, new.CanQuery, new.CanTouch = false, false, false
		new.CFrame = CFrame.identity
		new.Parent = workspace.CurrentCamera
		holder, at = new, new
	end
	local from, to = Instance.new("Attachment"), Instance.new("Attachment")
	from.Parent, to.Parent = at, at
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = from, to
	beam.Color = ColorSequence.new(RED)
	beam.FaceCamera = true
	beam.LightEmission = 1
	beam.LightInfluence = 0
	beam.Segments = 1
	beam.Parent = at
	local dot = Instance.new("Part")
	dot.Name = "HotzoneLaserDot"
	dot.Shape = Enum.PartType.Ball
	dot.Material = Enum.Material.Neon
	dot.Color = RED
	dot.Anchored = true
	dot.CastShadow = false
	dot.CanCollide, dot.CanQuery, dot.CanTouch = false, false, false
	dot.Parent = workspace.CurrentCamera
	local new = { from = from, to = to, beam = beam, dot = dot }
	lines[player] = new
	return new
end

local function hide(player: Player)
	local old = lines[player]
	if old then
		old.from:Destroy()
		old.to:Destroy()
		old.beam:Destroy()
		old.dot:Destroy()
		lines[player] = nil
	end
end

local function show(player: Player, from: Vector3, to: Vector3)
	local shown = line(player)
	local seeing = NightVision.on()
	shown.from.WorldPosition = from
	shown.to.WorldPosition = to
	-- Thin at the gun, a little wider far away so it does not vanish; brighter through the goggles.
	shown.beam.Width0 = if seeing then 0.035 else 0.02
	shown.beam.Width1 = if seeing then 0.14 else 0.07
	shown.beam.Brightness = if seeing then 8 else 2
	shown.beam.Transparency = NumberSequence.new(if seeing then 0 else 0.25)
	-- Grows with the distance, so it stays a point that can be seen.
	local distance = (workspace.CurrentCamera.CFrame.Position - to).Magnitude
	shown.dot.Size = Vector3.one * math.clamp(distance * 0.004, 0.06, 0.5) * (if seeing then 1.4 else 1)
	shown.dot.CFrame = CFrame.new(to)
end

local function characters(): { Instance }
	local list: { Instance } = { workspace.CurrentCamera }
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(list, player.Character)
		end
	end
	return list
end

-- The end of the own shot: the first wall, mutant or player on the way to what is aimed at. Squad mates are no target.
local function trace(aim: Vector3, range: number): Vector3
	local from = workspace.CurrentCamera.CFrame.Position
	local direction = (aim - from).Unit
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = characters()
	local result = workspace:Raycast(from, direction * range, params)
	local stop = if result then (result.Position - from).Magnitude else range
	local targets: { Hit.Target } = Mutants.targets()
	local squad = me:GetAttribute("Squad")
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local mate = squad ~= nil and player:GetAttribute("Squad") == squad
		if player ~= me and not mate and root and root:IsA("BasePart") and humanoid and humanoid.Health > 0 then
			table.insert(targets, { position = root.Position, radius = PLAYER_RADIUS })
		end
	end
	local index, distance = Hit.ray(from, direction, stop, targets)
	return from + direction * (if index then distance else stop)
end

local function mine()
	local from = Viewmodel.laser()
	local _, weapon = State.held()
	local aim = if from and weapon and State.run then Combat.aimPoint(weapon.range * Game.StudsPerMeter) else nil
	if from and weapon and aim then
		show(me, from, trace(aim, weapon.range * Game.StudsPerMeter))
	else
		hide(me)
	end
	local now = os.clock()
	if aim and now - sent >= SEND_EVERY then
		sent, sending = now, true
		Net.event("LaserAim"):FireServer(aim)
	elseif not aim and sending then
		sending = false
		Net.event("LaserAim"):FireServer(OFF)
	end
end

local function others()
	for _, player in Players:GetPlayers() do
		if player == me then
			continue
		end
		local character = player.Character
		local to = character and character:GetAttribute("Laser")
		local held = character and character:FindFirstChild("HeldWeapon")
		local muzzle = held and held:FindFirstChild("Muzzle", true)
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if typeof(to) == "Vector3" and muzzle and muzzle:IsA("Attachment") and humanoid and humanoid.Health > 0 then
			show(player, muzzle.WorldPosition, to)
		else
			hide(player)
		end
	end
end

function Laser.start()
	Players.PlayerRemoving:Connect(hide)
	RunService:BindToRenderStep("HotzoneLaser", Enum.RenderPriority.Camera.Value + 4, function()
		mine()
		others()
	end)
end

return Laser
