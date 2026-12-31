--!strict
-- Trigger, reloading and weapon switching. Gating here is only for feel: the server checks everything again.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local UserInputService = game:GetService("UserInputService")

local Game = require(ReplicatedStorage.Shared.Config.Game)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Net = require(ReplicatedStorage.Shared.Net)
local Components = require("../UI/Components")
local Theme = require("../UI/Theme")
local Mutants = require("./Mutants")
local Sfx = require("./Sfx")
local State = require("./State")

local ASSIST_DOT = math.cos(math.rad(6))
local ASSIST_SLACK = 4 -- studs: a hit this close to a mutant is the mutant itself, not a wall
local EMPTY_EVERY = 2

local player = Players.LocalPlayer

local Combat = {}

local down = false
local pending = false -- a press that has not attacked yet
local nextAttack = 0
local reloading = false
local reloadAfter = 0
local switching = false
local nextEmpty = 0
local click: Sound

-- The mouse is exact; fingers and thumbsticks get a little help.
local function needsHelp(): boolean
	local last = UserInputService:GetLastInputType()
	if last == Enum.UserInputType.Touch or last.Name:match("^Gamepad") then
		return true
	elseif last == Enum.UserInputType.Keyboard or last.Name:match("^Mouse") then
		return false
	end
	return UserInputService.TouchEnabled and not UserInputService.MouseEnabled
end

local function aimPoint(character: Model, from: Vector3, range: number): Vector3
	local camera = workspace.CurrentCamera
	local eye, direction = camera.CFrame.Position, camera.CFrame.LookVector -- first person: the middle of the screen

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, camera } -- the camera holds the viewmodel

	if needsHelp() then
		params.RespectCanCollide = true
		local best: Vector3?
		local bestDot = ASSIST_DOT
		for _, target in Mutants.targets() do
			local dot = (target.position - eye).Unit:Dot(direction)
			local offset = target.position - from
			if dot >= bestDot and offset.Magnitude <= range then
				local wall = workspace:Raycast(from, offset, params)
				if not wall or wall.Distance >= offset.Magnitude - ASSIST_SLACK then
					best, bestDot = target.position, dot
				end
			end
		end
		if best then
			return best
		end
		params.RespectCanCollide = false
	end

	-- Starts level with the character: the range counts from there, and nothing behind it is aimed at.
	local start = eye + direction * math.max(0, (from - eye):Dot(direction))
	local hit = workspace:Raycast(start, direction * range, params)
	return if hit then hit.Position else start + direction * range
end

local function outOfAmmo()
	if os.clock() < nextEmpty then
		return
	end
	nextEmpty = os.clock() + EMPTY_EVERY
	Components.toast("Out of ammo", Theme.Red)
	if not Sfx.play("Dry") then
		click:Play()
	end
end

-- Where the gun in hand is aimed, as a shot would be sent.
function Combat.aimPoint(range: number): Vector3?
	local character = player.Character
	local root = State.root()
	if not character or not root then
		return nil
	end
	local head = character:FindFirstChild("Head") :: BasePart?
	return aimPoint(character, (head or root).Position, range)
end

function Combat.reload()
	local _, weapon = State.held()
	if not weapon or not weapon.magazine or reloading or State.channel then
		return
	end
	reloading = true
	task.spawn(function()
		Components.request("Reload")
		reloading = false
		reloadAfter = os.clock() + 0.5 -- the channel and magazine updates may still be on the way
	end)
end

local function attack()
	local run = State.run
	local _, weapon = State.held()
	if not run or not weapon or not (weapon.auto or pending) then
		return
	end
	local vitals = State.vitals
	if vitals and vitals.stunned or State.channel or Components.menuOpen() then
		pending = false
		return
	end
	local now = os.clock()
	if now < nextAttack then
		return
	end
	if weapon.magazine and run.magazine <= 0 then
		pending = false
		if run.ammo <= 0 then
			outOfAmmo()
		elseif now >= reloadAfter then
			Combat.reload()
		end
		return
	end

	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = State.root()
	if not character or not humanoid or not root or humanoid.Health <= 0 then
		return
	end
	local head = character:FindFirstChild("Head") :: BasePart?
	local point = aimPoint(character, (head or root).Position, weapon.range * Game.StudsPerMeter)
	Net.event("Attack"):FireServer(point)
	pending = false
	nextAttack = now + weapon.interval
	State.set("shot", weapon) -- the camera kicks, the hands move
end

function Combat.setTrigger(held: boolean)
	if held == down then
		return
	end
	down = held
	pending = held
	if held then
		attack() -- a tap shorter than a frame still counts
	end
end

function Combat.nextWeapon()
	local run = State.run
	if not run or switching then
		return
	end
	local uids: { number } = {}
	for _, stack in run.items do
		if Items[stack.id].category == "weapon" then
			table.insert(uids, stack.uid)
		end
	end
	if #uids == 0 then
		return
	end
	local index = run.weapon and table.find(uids, run.weapon) or 0
	local uid = uids[index % #uids + 1]
	if uid == run.weapon then
		return
	end
	switching = true
	task.spawn(function()
		Components.request("EquipWeapon", uid)
		switching = false
	end)
end

function Combat.update()
	if not State.run then
		Combat.setTrigger(false)
	elseif down then
		attack()
	end
end

function Combat.start()
	click = Instance.new("Sound")
	click.Name = "HotzoneEmptyClick"
	click.SoundId = "rbxasset://sounds/clickfast.wav"
	click.Volume = 0.35
	click.PlaybackSpeed = 0.6
	click.Parent = SoundService

	State.changed("run", function(run)
		if not run then
			Combat.setTrigger(false)
		end
	end)
end

return Combat
