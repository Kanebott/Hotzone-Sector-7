--!strict
-- Sprinting, ducking and aiming down the sights: what the player wants, what is possible right now, and the breath it costs.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Game = require(ReplicatedStorage.Shared.Config.Game)
local Spring = require(ReplicatedStorage.Shared.Logic.Spring)
local Stamina = require(ReplicatedStorage.Shared.Logic.Stamina)
local Net = require(ReplicatedStorage.Shared.Net)
local Components = require("../UI/Components")
local State = require("./State")

local SEND_EVERY = 0.15 -- seconds, below the limits in Remotes
local CALM_AFTER_SHOT = 0.35 -- no sprinting this long after a shot
local FORWARD = 0.35 -- share of the movement that has to go where the player looks
local DUCK_RATE = 11
local HEADROOM = 3.6 -- studs above the ducked root part that standing up needs

local player = Players.LocalPlayer

local Movement = {}

local wantSprint, wantAim = false, false
local leanLeft, leanRight = false, false -- keys held
local ducked, ducking = false, false -- by toggle, by holding a key
local breath = Stamina.new()
local lastShot = -10
local sent: { [string]: any } = {}
local nextSend: { [string]: number } = {}
local body: Humanoid?
local standing = 0 -- HipHeight on straight legs
local low = 0 -- 0 standing .. 1 ducked

-- The server only hears about changes, and not faster than its limits allow.
local function tell(remote: string, value: any)
	local now = os.clock()
	local rest: any = if type(value) == "number" then 0 else false
	if value ~= (if sent[remote] == nil then rest else sent[remote]) and now >= (nextSend[remote] or 0) then
		sent[remote] = value
		nextSend[remote] = now + SEND_EVERY
		Net.event(remote):FireServer(value)
	end
end

local function set(key: string, value: any)
	if (State :: any)[key] ~= value then
		State.set(key, value)
	end
end

-- The depot: no run, no breath to lose, but the legs work all the same.
local function atHome(): boolean
	return State.run == nil and State.place == "Lobby"
end

function Movement.sprint(on: boolean)
	wantSprint = on and (State.run ~= nil or atHome())
	if wantSprint then
		ducked = false -- running gets you up
	end
	set("wantSprint", wantSprint)
end

function Movement.toggleSprint()
	Movement.sprint(not wantSprint)
end

function Movement.toggleDuck()
	ducked = State.run ~= nil and not State.crouch
	if ducked then
		Movement.sprint(false)
	end
end

function Movement.duck(on: boolean)
	ducking = on and State.run ~= nil
	ducked = false
end

function Movement.aim(on: boolean)
	wantAim = on and State.run ~= nil
end

function Movement.toggleAim()
	Movement.aim(not wantAim)
end

-- side: -1 is left, 1 is right. Only counts while aiming.
function Movement.lean(side: number, held: boolean)
	if side < 0 then
		leanLeft = held
	else
		leanRight = held
	end
end

function Movement.reset()
	Movement.sprint(false)
	Movement.aim(false)
	ducked, ducking = false, false
	leanLeft, leanRight = false, false
end

local function blockedAbove(root: BasePart): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character :: any }
	params.RespectCanCollide = true
	return workspace:Raycast(root.Position, Vector3.new(0, HEADROOM, 0), params) ~= nil
end

-- In a run the server sets the speed; in the depot nobody does, so it is set here.
local strolling: Humanoid?
local strollSpeed = 0 -- what the humanoid walks at when not running

local function stroll(humanoid: Humanoid, root: BasePart)
	local on = atHome() and wantSprint and humanoid.Health > 0 and not Components.menuOpen()
	local velocity = root.AssemblyLinearVelocity
	set("sprint", on and Vector3.new(velocity.X, 0, velocity.Z).Magnitude > 1.5)
	if on and strolling ~= humanoid then
		strolling, strollSpeed = humanoid, humanoid.WalkSpeed
		humanoid.WalkSpeed = math.max(strollSpeed, Game.SprintSpeed)
	elseif not on and strolling then
		strolling.WalkSpeed = strollSpeed
		strolling = nil
	end
end

local function sink(humanoid: Humanoid, dt: number)
	if body ~= humanoid then
		body = humanoid
		low = 0
	end
	local goal = if State.crouch then 1 else 0
	if low == 0 then
		standing = humanoid.HipHeight
	end
	if low == goal then
		return
	end
	low = Spring.ease(low, goal, DUCK_RATE, dt)
	if math.abs(low - goal) < 0.005 then
		low = goal
	end
	humanoid.HipHeight = math.max(0, standing - Game.CrouchDrop * low)
end

function Movement.update(dt: number)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = State.root()
	local run = State.run
	if not humanoid or not root then
		return
	end
	local alive = run ~= nil and humanoid.Health > 0
	local crouch = alive and (ducked or ducking)
	if State.crouch and alive and not crouch then
		crouch = blockedAbove(root)
	end
	set("crouch", crouch)

	if atHome() then
		stroll(humanoid, root)
		sink(humanoid, dt)
		return
	end
	strolling = nil

	local _, weapon = State.held()
	local vitals = State.vitals
	local free = alive and not State.channel and not Components.menuOpen() and not (vitals and vitals.stunned)
	local aim = free and wantAim and weapon ~= nil and weapon.class ~= "Melee"
	set("aim", aim)
	local lean = if aim then (if leanRight then 1 else 0) - (if leanLeft then 1 else 0) else 0
	set("lean", lean)

	local wish = humanoid.MoveDirection
	local look = workspace.CurrentCamera.CFrame.LookVector
	local ahead = Vector3.new(look.X, 0, look.Z)
	local forward = wish.Magnitude > 0.1 and ahead.Magnitude > 0.01 and wish.Unit:Dot(ahead.Unit) > FORWARD
	local sprint = alive
		and wantSprint
		and not (run and run.weight > run.capacity) -- overweight walks, whatever the keys say
		and forward
		and not crouch
		and not aim
		and not breath.exhausted
		and os.clock() - lastShot > CALM_AFTER_SHOT
	local velocity = root.AssemblyLinearVelocity
	local moving = Vector3.new(velocity.X, 0, velocity.Z).Magnitude > 1.5
	Stamina.step(breath, sprint and moving, moving, dt)
	set("sprint", sprint and not breath.exhausted)
	set("stamina", breath.left)
	set("exhausted", breath.exhausted)

	if run then
		tell("SetSprint", State.sprint)
		tell("SetCrouch", crouch)
		tell("SetAim", aim)
		tell("SetLean", if lean < 0 then 1 elseif lean > 0 then 2 else 0)
	end
	sink(humanoid, dt)
end

function Movement.start()
	-- E leans while aiming: the prompts of doors and containers wait until the sights come down.
	State.changed("aim", function(aim: boolean)
		ProximityPromptService.Enabled = not aim
	end)
	-- Keys let go while the screen was changing are not remembered.
	State.changed("place", function()
		Movement.sprint(false)
	end)
	State.changed("shot", function()
		lastShot = os.clock()
	end)
	UserInputService.JumpRequest:Connect(function()
		ducked = false
	end)
	local running = false
	State.changed("run", function(run)
		-- The server forgets all of this when a run ends, and a new run starts rested.
		if (run ~= nil) ~= running then
			running = run ~= nil
			Movement.reset()
			table.clear(sent)
			breath = Stamina.new()
		end
	end)
end

return Movement
