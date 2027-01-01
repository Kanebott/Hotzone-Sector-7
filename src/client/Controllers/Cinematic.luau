--!strict
-- The cutscenes between hub and block (Config/Cutscenes): the camera, black bars, the title and the fades.
-- While one plays, the LocalPlayer attribute "Cutscene" is true; other windows wait for it.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Cutscenes = require(ReplicatedStorage.Shared.Config.Cutscenes)
local Gates = require(ReplicatedStorage.Shared.Config.Gates)
local Travel = require(ReplicatedStorage.Shared.Config.Travel)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local Components = require("../UI/Components")
local Theme = require("../UI/Theme")
local State = require("./State")
local TravelStage = require("./TravelStage")

local FADE = 0.45 -- seconds in and out of black
local BAR = 0.11 -- share of the screen each black bar covers
local WAIT = 20 -- seconds a way home waits for the result screen and the character

local player = Players.LocalPlayer

local Cinematic = {}

type Playing = {
	scene: Cutscenes.Scene,
	origin: CFrame,
	started: number,
	seconds: number,
	eyelids: boolean,
	skippable: boolean, -- alone, at once
	vote: boolean, -- skipped by the server when everybody travelling together has voted
	voted: boolean,
	votes: number,
	needed: number,
	stage: TravelStage.Stage?, -- the ride of a map, built for this scene alone
}

local playing: Playing?
local queued = 0 -- the number of the newest request, an older one that still waits gives up
local busy: () -> boolean = function()
	return false
end

local gui: ScreenGui
local black: Frame
local top: Frame
local bottom: Frame
local title: TextLabel
local line: TextLabel
local skip: TextLabel

function Cinematic.isPlaying(): boolean
	return playing ~= nil
end

local function finish()
	local done = playing
	if not done then
		return
	end
	playing = nil
	if done.stage then
		done.stage.destroy()
	end
	RunService:UnbindFromRenderStep("HotzoneCinematic")
	gui.Enabled = false
	ProximityPromptService.Enabled = true
	State.set("cutscene", false)
	State.set("scenery", nil)
	player:SetAttribute("Cutscene", nil)
	local camera = workspace.CurrentCamera
	local root = State.root()
	if camera then
		camera.CameraType = Enum.CameraType.Custom
		if root then
			local head = root.Position + Vector3.new(0, 1.5, 0)
			local ahead = root.CFrame.LookVector
			camera.CFrame = CFrame.lookAt(head, head + Vector3.new(ahead.X, 0, ahead.Z))
		end
	end
end

local function ease(t: number): number
	return t * t * (3 - 2 * t)
end

-- Eyes opening: shut, a first look, shut again, then open.
local function lids(t: number): number
	if t < 0.5 then
		return 0.5
	elseif t < 1.1 then
		return 0.5 - 0.3 * ease((t - 0.5) / 0.6)
	elseif t < 1.4 then
		return 0.2 + 0.3 * ease((t - 1.1) / 0.3)
	end
	return math.max(BAR, 0.5 - (0.5 - BAR) * ease(math.min(1, (t - 1.4) / 1.2)))
end

local function frame()
	local now = playing
	local camera = workspace.CurrentCamera
	if not now or not camera then
		return
	end
	local t = os.clock() - now.started
	if t >= now.seconds then
		finish()
		return
	end
	local left, shot = t, now.scene.shots[1]
	for _, part in now.scene.shots do
		shot = part
		if left < part.seconds then
			break
		end
		left -= part.seconds
	end
	local a = ease(math.clamp(left / shot.seconds, 0, 1))
	local eyeFrom, lookFrom = now.origin, now.origin
	local stage = now.stage
	if stage then
		local ok, ride = pcall(stage.update, t)
		if not ok then
			warn(`[Cinematic] the ride failed: {ride}`)
			finish()
			return
		end
		if shot.on == "Ride" then
			eyeFrom, lookFrom = ride, ride
		elseif shot.on == "Track" then
			lookFrom = ride
		end
	end
	local eye = eyeFrom:PointToWorldSpace(shot.eye:Lerp(shot.toEye, a))
	local look = lookFrom:PointToWorldSpace(shot.look:Lerp(shot.toLook, a))
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(eye, look)
	camera.FieldOfView = shot.fov
	camera.Focus = CFrame.new(look)

	-- The own body is part of the picture, although the game is played in first person.
	local character = player.Character
	if character then
		for _, part in character:GetDescendants() do
			if part:IsA("BasePart") then
				part.LocalTransparencyModifier = 0
			end
		end
	end

	local edge = math.min(t, now.seconds - t)
	-- A cut between two shots dips to black for a moment.
	local cut = if #now.scene.shots > 1 and t > FADE then math.min(left, shot.seconds - left) / 0.18 else 1
	black.BackgroundTransparency = math.clamp(math.min(edge / FADE, cut), 0, 1)
	local bar = if now.eyelids then lids(t) else BAR
	top.Size = UDim2.fromScale(1, bar)
	bottom.Size = UDim2.fromScale(1, bar)
	local words = math.clamp(math.min((t - 0.6) / 0.6, (now.seconds - t) / 0.6), 0, 1)
	title.TextTransparency = 1 - words
	line.TextTransparency = 1 - words
	title.TextStrokeTransparency = 1 - words * 0.6
	line.TextStrokeTransparency = 1 - words * 0.6
end

local function prompt(now: Playing)
	local crowd = if now.needed > 1 then `  ({now.votes}/{now.needed})` else ""
	if not now.vote then
		skip.Text = "Click or press Space to skip"
	elseif now.voted then
		skip.Text = `Waiting for the others{crowd}`
	else
		skip.Text = `Click or press Space to {if now.needed > 1 then "vote to skip" else "skip"}{crowd}`
	end
end

type Options = { eyelids: boolean?, skippable: boolean?, vote: boolean?, scenery: string?, stage: TravelStage.Stage? }

local function start(scene: Cutscenes.Scene, origin: CFrame, options: Options)
	finish()
	playing = {
		scene = scene,
		origin = origin,
		started = os.clock(),
		seconds = Cutscenes.seconds(scene),
		eyelids = options.eyelids == true,
		skippable = options.skippable == true,
		vote = options.vote == true,
		voted = false,
		votes = 0,
		needed = 1,
		stage = options.stage,
	}
	title.Text = scene.title
	line.Text = scene.line
	skip.Visible = options.skippable == true or options.vote == true
	prompt(playing :: Playing)
	black.BackgroundTransparency = 0
	gui.Enabled = true
	ProximityPromptService.Enabled = false
	player:SetAttribute("Cutscene", true)
	State.set("scenery", options.scenery) -- before "cutscene", so the light is right when the curtain lifts
	State.set("cutscene", true)
	RunService:BindToRenderStep("HotzoneCinematic", Enum.RenderPriority.Camera.Value + 10, frame)
end

local function lobbyOrigin(): CFrame?
	local lobby = workspace:FindFirstChild("Lobby")
	return lobby and (lobby :: Model):GetPivot()
end

-- The ride of a map on its own stage. False when there is none or it cannot be built.
local function ride(block: string?, mode: "Leave" | "Arrive", party: { Types.TravelMember }?): boolean
	local scene = block and Travel.scene(block, mode)
	if not block or not scene then
		return false
	end
	finish() -- the last ride's stage goes before the next one is built
	local ok, stage = pcall(TravelStage.build, block, mode, party)
	if not ok then
		warn(`[Cinematic] no ride for {block}: {stage}`)
		return false
	end
	start(scene, stage.origin, {
		skippable = mode == "Arrive",
		vote = mode == "Leave", -- the server times the way out
		scenery = if ReplicatedStorage:FindFirstChild("LookBlock") then "LookBlock" else nil,
		stage = stage,
	})
	return true
end

-- Home again: not before the result screen is gone and the character stands in the hall.
local function home(gate: number?, died: boolean, block: string?)
	queued += 1
	local mine = queued
	local since = os.clock()
	while busy() or State.place ~= "Lobby" or not State.root() or not lobbyOrigin() do
		if not busy() then
			if os.clock() - since > WAIT then
				return
			end
		else
			since = os.clock()
		end
		task.wait(0.1)
		if mine ~= queued then
			return
		end
	end
	local root = State.root() :: BasePart
	if died then
		start(Cutscenes.Died, root.CFrame, { eyelids = true, skippable = true })
	elseif gate and Gates.List[gate] then
		if ride(block, "Arrive", nil) then
			return
		end
		local lobby = lobbyOrigin() :: CFrame
		-- The gate the character came out of, in the lobby's own coordinates.
		local at = lobby:PointToObjectSpace(root.Position)
		local column = math.round((at.X - 20) / 40) * 40 + 20
		start(Cutscenes.Extracted, lobby * CFrame.new(column, 0, 0), { skippable = true })
	end
end

local function receive(order: Types.CutsceneOrder)
	if order.kind == "Return" then
		home(order.gate, order.died == true, order.block)
		return
	end
	if order.kind == "Skip" or order.kind == "Votes" then
		local now = playing
		if now and now.vote then
			if order.kind == "Skip" then
				finish()
			else
				now.votes, now.needed = order.votes or 0, order.needed or 1
				prompt(now)
			end
		end
		return
	end
	queued += 1
	if order.kind == "Leave" then
		ride(order.block, "Leave", order.party)
	elseif order.kind == "Map" then
		local scene = order.block and Cutscenes.Maps[order.block]
		if scene then
			start(scene, CFrame.identity, { scenery = "LookBlock", vote = true })
		end
	end
end

local function label(parent: Instance, y: number, size: number, font: Enum.Font, color: Color3): TextLabel
	local made = Instance.new("TextLabel")
	made.BackgroundTransparency = 1
	made.Position = UDim2.new(0.06, 0, y, 0)
	made.Size = UDim2.new(0.88, 0, 0, size + 8)
	made.Font = font
	made.TextSize = size
	made.TextColor3 = color
	made.TextXAlignment = Enum.TextXAlignment.Left
	made.ZIndex = 3
	made.Parent = parent
	return made
end

-- `resultOpen`: the result screen of the last run is still up.
function Cinematic.start(resultOpen: () -> boolean)
	busy = resultOpen
	gui = Instance.new("ScreenGui")
	gui.Name = "HotzoneCinematic"
	gui.DisplayOrder = 20
	gui.IgnoreGuiInset = true
	gui.ScreenInsets = Enum.ScreenInsets.None
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Enabled = false
	gui.Parent = player:WaitForChild("PlayerGui")
	local function bar(name: string, anchor: number): Frame
		local made = Instance.new("Frame")
		made.Name = name
		made.BorderSizePixel = 0
		made.BackgroundColor3 = Color3.new()
		made.AnchorPoint = Vector2.new(0, anchor)
		made.Position = UDim2.fromScale(0, anchor)
		made.Size = UDim2.fromScale(1, BAR)
		made.ZIndex = 2
		made.Parent = gui
		return made
	end
	black = bar("Black", 0)
	black.Size = UDim2.fromScale(1, 1)
	black.ZIndex = 1
	top, bottom = bar("Top", 0), bar("Bottom", 1)
	title = label(gui, 0.73, 36, Theme.Title, Theme.Yellow)
	line = label(gui, 0.81, 18, Theme.Body, Theme.Text)
	skip = label(gui, 0.93, 14, Theme.Body, Theme.Muted)
	skip.Text = "Click or press Space to skip"
	skip.TextXAlignment = Enum.TextXAlignment.Right

	UserInputService.InputBegan:Connect(function(input)
		local now = playing
		if
			now
			and (now.skippable or now.vote and not now.voted)
			and os.clock() - now.started > 0.8
			and (
				input.KeyCode == Enum.KeyCode.Space
				or input.KeyCode == Enum.KeyCode.ButtonA
				or input.UserInputType == Enum.UserInputType.MouseButton1
				or input.UserInputType == Enum.UserInputType.Touch
			)
		then
			if now.skippable then
				finish()
			else
				now.voted = true
				prompt(now)
				Net.event("SkipCutscene"):FireServer()
			end
		end
	end)
	Components.menu(Cinematic.isPlaying) -- nobody walks, shoots or opens things meanwhile
	Net.event("Cutscene").OnClientEvent:Connect(receive)
end

return Cinematic
