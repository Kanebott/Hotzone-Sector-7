--!strict
-- The latest of everything the server sent. All server -> client remotes connect here.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Attachments = require(ReplicatedStorage.Shared.Logic.Attachments)
local Stacks = require(ReplicatedStorage.Shared.Logic.Inventory)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)

export type Health = { humanoid: Humanoid, health: number, max: number }

local player = Players.LocalPlayer

local State = {
	profile = nil :: Types.ProfileView?,
	match = nil :: Types.MatchView?,
	run = nil :: Types.RunView?,
	vitals = nil :: Types.Vitals?,
	stealth = nil :: Types.Stealth?,
	mates = nil :: { Types.MateView }?, -- squad mates in the raid
	matesAt = 0,
	channel = nil :: Types.ChannelView?,
	container = nil :: Types.ContainerView?,
	gates = nil :: { Types.GateView }?,
	place = nil :: string?, -- "Lobby", "Sector", nil while loading
	travel = nil :: string?, -- on the way to another server
	crate = nil :: Types.CrateView?,
	eventClaim = nil :: Types.EventClaim?, -- the latest reward anybody took
	clockSkew = 0, -- how far the server's clock is ahead of this one
	invite = nil :: { name: string, seconds: number }?,
	squad = nil :: string?,
	debrief = nil :: Types.Debrief?,
	haul = nil :: { Types.Stack }?, -- what the last extraction brought out
	cutscene = false, -- a cutscene has the camera (Cinematic)
	scenery = nil :: string?, -- the light the cutscene wants instead of the one of the place
	ping = nil :: { Types.PingZone }?,
	guide = nil :: Types.GuideView?, -- the tutorial
	anomaly = nil :: Types.AnomalyView?,
	health = nil :: Health?,
	-- Set by Movement every frame. Events without a value here: "step", "land", "shot", "struck".
	sprint = false,
	wantSprint = false,
	crouch = false,
	bench = false, -- at the workbench or a trader, which have their own camera
	aim = false, -- down the sights
	lean = 0, -- -1 left, 1 right; only while aiming
	freeMouse = false, -- the player let go of the mouse without opening a window
	shake = 0, -- 0..1, set by Effects; the first person camera shakes with it
	voice = "off", -- the microphone: "live", "muted", or "off" without voice chat (Voice)
	stamina = 1,
	exhausted = false,
}

local listeners: { [string]: { (any) -> () } } = {}

-- Subscriptions live as long as the client does.
function State.changed(key: string, fn: (any) -> ())
	local list = listeners[key] or {}
	listeners[key] = list
	table.insert(list, fn)
end

function State.set(key: string, value: any)
	(State :: any)[key] = value
	local list = listeners[key]
	if list then
		for _, fn in list do
			task.spawn(fn, value)
		end
	end
end

-- Unix time as the server has it: what the event goes by, whatever the clock of this device says.
function State.time(): number
	return os.time() + State.clockSkew
end

function State.root(): BasePart?
	local character = player.Character
	return character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

-- Squad mates as last heard of. Old news is dropped: a mate who died or left is not sent again.
function State.squadmates(): { Types.MateView }
	return if State.mates and os.clock() - State.matesAt < 1 then State.mates else {}
end

-- The weapon stack in hand and how it fights.
function State.held(): (Types.Stack?, Weapons.Weapon?)
	local run = State.run
	local uid = run and run.weapon
	local stack = if run and uid then (Stacks.find(run.items, uid)) else nil
	if not stack then
		return nil, nil
	end
	return stack, Attachments.weapon(stack)
end

local healthConnections: { RBXScriptConnection } = {}

local function watchCharacter(character: Model)
	for _, connection in healthConnections do
		connection:Disconnect()
	end
	table.clear(healthConnections)
	local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
	if not humanoid or player.Character ~= character then
		return
	end
	local function update()
		State.set("health", { humanoid = humanoid, health = humanoid.Health, max = humanoid.MaxHealth })
	end
	table.insert(healthConnections, humanoid.HealthChanged:Connect(update))
	table.insert(healthConnections, humanoid:GetPropertyChangedSignal("MaxHealth"):Connect(update))
	update()
end

function State.start()
	local function receive(remote: string, key: string)
		Net.event(remote).OnClientEvent:Connect(function(value)
			State.set(key, value)
		end)
	end
	Net.event("ProfileSync").OnClientEvent:Connect(function(profile: Types.ProfileView)
		State.clockSkew = profile.time - os.time()
		State.set("profile", profile)
	end)
	receive("MatchSync", "match")
	receive("VitalsSync", "vitals")
	receive("StealthSync", "stealth")
	receive("ChannelSync", "channel")
	receive("ContainerSync", "container")
	receive("GateSync", "gates")
	receive("CrateOpened", "crate")
	receive("EventClaimed", "eventClaim")
	receive("SquadInvite", "invite")
	receive("Travel", "travel")
	receive("RunEnded", "debrief")
	receive("HaulSync", "haul")
	receive("GeigerPing", "ping")
	receive("GuideSync", "guide")
	receive("AnomalySync", "anomaly")
	Net.event("MateSync").OnClientEvent:Connect(function(mates: { Types.MateView })
		State.matesAt = os.clock()
		State.set("mates", mates)
	end)

	Net.event("RunSync").OnClientEvent:Connect(function(run: Types.RunView?)
		State.set("run", run)
		if not run then
			for _, key in { "vitals", "channel", "container", "ping", "mates" } do
				State.set(key, nil)
			end
		end
	end)

	-- Merged into the run without a "run" change, so automatic fire does not rebuild the whole bag.
	Net.event("MagazineSync").OnClientEvent:Connect(function(view: Types.MagazineView)
		local run = State.run
		if not run or run.weapon ~= view.weapon then
			return
		end
		run.magazine = view.magazine
		for _, stack in run.items do
			if stack.uid == view.weapon then
				stack.dur = view.dur
			end
		end
		State.set("magazine", view)
	end)

	local function place()
		State.set("place", player:GetAttribute("Place"))
	end
	player:GetAttributeChangedSignal("Place"):Connect(place)
	if player:GetAttribute("Place") then
		place()
	end

	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		task.spawn(watchCharacter, player.Character)
	end
end

return State
