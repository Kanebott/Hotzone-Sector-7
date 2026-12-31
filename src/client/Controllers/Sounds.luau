--!strict
-- Decides what is heard and when: footsteps, breath, heartbeat, searching, mutants, the surroundings.
-- Loudness follows Config/Noise, so what sounds loud to the player is loud to the mutants too.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Config = require(ReplicatedStorage.Shared.Config.Sfx)
local Containers = require(ReplicatedStorage.Shared.Config.Containers)
local Extraction = require(ReplicatedStorage.Shared.Config.Extraction)
local Items = require(ReplicatedStorage.Shared.Config.Items)
local Attachments = require(ReplicatedStorage.Shared.Logic.Attachments)
local Net = require(ReplicatedStorage.Shared.Net)
local Noise = require(ReplicatedStorage.Shared.Config.Noise)
local Weapons = require(ReplicatedStorage.Shared.Config.Weapons)
local Types = require(ReplicatedStorage.Shared.Types)
local Floors = require("./Floors")
local Sfx = require("./Sfx")
local State = require("./State")

type Gait = "Crouch" | "Walk" | "Sprint"
type Walker = { last: Vector3, travelled: number }
type Mutant = { id: number, type: string, state: string, position: Vector3, health: number, seen: number }
type Voices = {
	idle: string?,
	alert: string?,
	attack: string,
	abilities: { [string]: string }?, -- by state name
	pitch: number?,
	volume: number?,
	mute: boolean?, -- no sound when hurt or dying either
	far: boolean?, -- its abilities carry as far as a howl
}
type Search = { playing: Sfx.Playing?, loud: boolean, metal: boolean, at: BasePart? } -- at = nil: the player's own
type Voice = { mutant: Mutant, health: number, nextIdle: number, nextHurt: number }

local METAL = { Safe = true, Toolbox = true, MedCabinet = true, AmmoBox = true, Locker = true, Files = true, Car = true, Ambulance = true, ArmyTruck = true, Cargo = true, WeaponCase = true, GunSafe = true, ServerRack = true, DepositBoxes = true, CashCart = true, AirDrop = true, CryoCase = true, ToolChest = true }
-- What a container sounds like when it opens. The rest sounds like a wooden crate.
local OPENS: { [string]: string } = {
	AmmoBox = "OpenAmmo",
	Safe = "OpenSafe",
	Toolbox = "OpenTin",
	MedCabinet = "OpenTin",
	Locker = "OpenTin",
	Fridge = "OpenTin",
	Stove = "OpenTin",
	MedShelf = "OpenTin",
	Toilet = "OpenTin",
	Trash = "OpenTin",
	Corpse = "OpenCloth",
	Bag = "OpenCloth",
	Remains = "OpenCloth",
	Sofa = "OpenCloth",
	Suitcase = "OpenCloth",
	Pram = "OpenCloth",
	Desk = "OpenDrawer",
	Files = "OpenDrawer",
	Cabinet = "OpenDrawer",
	Cupboard = "OpenDrawer",
	Bookcase = "OpenDrawer",
	Counter = "OpenDrawer",
	LabTable = "OpenDrawer",
	Car = "OpenCar",
	Ambulance = "OpenCar",
	ArmyTruck = "OpenCar",
	Cargo = "OpenCar",
	WeaponCase = "OpenAmmo",
	GunSafe = "OpenSafe",
	TraumaCase = "OpenTin",
	ServerRack = "OpenTin",
	DepositBoxes = "OpenSafe",
	CashCart = "OpenTin",
	AirDrop = "OpenAmmo",
	CryoCase = "OpenSafe",
	ToolChest = "OpenDrawer",
}
local INDOORS_EVERY = 0.5
local CEILING = 70 -- studs
local WIND = 0.32
local TELEPORT = 12 -- studs in one frame: not a step
local HURT_FROM = 4 -- radiation takes less than this at a time and is silent
local IDLE_METRES, FIGHT_METRES, HOWL_METRES = 14, 28, 60

-- Voices per mutant. A type without its own uses the Pack Hunter's.
local VOICES: { [string]: Voices } = {
	BlindOne = { idle = "BlindIdle", alert = "BlindAlert", attack = "BlindAttack", abilities = { Shriek = "BlindShriek" } },
	Burrower = { idle = nil, alert = nil, attack = "BurrowAttack", abilities = { Shriek = "BurrowRumble", Pounce = "BurrowAttack" } },
	Ripper = { idle = "RipperIdle", alert = "RipperAttack", attack = "RipperAttack", abilities = { Shriek = "RipperSprint", Sprint = "RipperAttack", Tired = "RipperTired" } },
	PackHunter = { idle = "PackIdle", alert = "PackAttack", attack = "PackAttack", abilities = { Pounce = "PackPounce" } },
	-- The newer kinds borrow these sounds at another pitch.
	StillOne = { attack = "RipperAttack", mute = true }, -- nothing but its hit
	Moth = { idle = "BlindIdle", alert = "PackAttack", attack = "PackAttack", pitch = 1.6, volume = 0.5 },
	Snatcher = { idle = "PackIdle", alert = "PackAttack", attack = "PackAttack", pitch = 1.45 },
	Crier = { idle = "BlindIdle", attack = "BlindAttack", abilities = { Shriek = "BlindShriek" }, pitch = 1.3, far = true },
	Brute = { idle = "RipperIdle", alert = "RipperAttack", attack = "BurrowAttack", abilities = { Shriek = "RipperSprint" }, pitch = 0.6 },
}

local Sounds = { block = nil :: Instance? }

local random = Random.new()
local localPlayer = Players.LocalPlayer
local walkers: { [Player]: Walker } = {}
local voices: { [number]: Voice } = {}
local ownSteps = false -- the first person camera reports the own footfalls itself
local nextBreath, inhale = 0, true
local nextBeat = 0
local lastHealth: State.Health?
local search: Search?
local others: { [Player]: Search } = {} -- searches of other players
local token = 0
local wind: Sound?
local windTone: EqualizerSoundEffect?
local indoors = false
local nextProbe, nextFar = 0, 0
local lastRun: Types.RunView?

-- With a mask on, breath and hands are heard from behind rubber. Without one they are open and close.
local function bare(): boolean
	local vitals = State.vitals
	return vitals ~= nil and vitals.filter == nil
end

-- Footsteps ----------------------------------------------------------------------------------------------

local function step(character: Model, gait: Gait, own: boolean)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not root or not humanoid or humanoid.Health <= 0 then
		return
	end
	local metres = if gait == "Sprint" then Noise.Sprint elseif gait == "Walk" then Noise.Walk else Noise.Sneak
	Sfx.play("Step" .. Floors.under(root, humanoid), {
		at = if own then nil else root :: Instance,
		metres = metres,
		volume = if own then 0.8 else 1,
		pitch = if gait == "Sprint" then 1.06 elseif gait == "Crouch" then 0.9 else 1,
	})
	if own and gait == "Sprint" and random:NextNumber() < 0.5 then
		Sfx.play("Cloth", { volume = 0.5 })
	end
end

local function walk(player: Player, dt: number)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not character or not root then
		walkers[player] = nil
		return
	end
	local walker = walkers[player]
	if not walker then
		walkers[player] = { last = root.Position, travelled = 0 }
		return
	end
	local moved = root.Position - walker.last
	walker.last = root.Position
	local flat = Vector3.new(moved.X, 0, moved.Z).Magnitude
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local speed = flat / math.max(dt, 1e-3)
	if flat > TELEPORT or speed < 1.5 or not humanoid or humanoid.FloorMaterial == Enum.Material.Air then
		return
	end
	local gait: Gait = if speed > Config.SprintAbove then "Sprint" elseif character:GetAttribute("Crouch") or speed < Config.CrouchBelow then "Crouch" else "Walk"
	walker.travelled += flat
	if walker.travelled >= (Config.Stride :: { [string]: number })[gait] then
		walker.travelled = 0
		step(character, gait, player == localPlayer)
	end
end

-- Breath and heart ---------------------------------------------------------------------------------------

local function breathe(now: number)
	local state = State :: any
	local gone = if state.exhausted then 1 else 1 - (state.stamina or 1)
	local effort = math.clamp((gone - Config.BreathFrom) / (1 - Config.BreathFrom), 0, 1)
	if effort <= 0 then
		inhale = true
		return
	end
	if now < nextBreath then
		return
	end
	-- The breath out is longer and louder than the breath in.
	nextBreath = now + (1.15 - 0.62 * effort) * (if inhale then 0.85 else 1.15) * random:NextNumber(0.93, 1.07)
	Sfx.play(if inhale then "Inhale" else "Exhale", { volume = 0.25 + 0.75 * effort, pitch = 0.92 + 0.14 * effort, fresh = bare() })
	inhale = not inhale
end

local function beat(now: number)
	local health = State.health
	if not health or health.health <= 0 or now < nextBeat then
		return
	end
	local danger = 1 - health.health / math.max(1, health.max) / Config.HeartbeatBelow
	if danger <= 0 then
		return
	end
	nextBeat = now + 1 - 0.45 * danger
	Sfx.play("Heartbeat", { volume = 0.4 + 0.6 * danger })
end

local function hurt(health: State.Health)
	local before = lastHealth
	lastHealth = health
	if State.run and before and before.humanoid == health.humanoid and health.health <= before.health - HURT_FROM then
		Sfx.play("Hurt")
		if before.health - health.health >= 15 then
			Sfx.play("Gasp", { volume = 0.8, fresh = bare() })
		end
	end
end

-- Hands: searching, reloading, medicine ------------------------------------------------------------------

local function stopSearch()
	token += 1
	if search and search.playing then
		search.playing.stop()
	end
	search = nil
end

-- The lid or door itself, then hands inside for as long as `going` says so.
local function rummage(s: Search, going: () -> boolean)
	if not going() then
		return
	end
	local name = if not s.loud then "SearchQuiet" elseif s.metal then "SearchMetal" else "SearchLoud"
	s.playing = Sfx.play(name, { at = s.at, metres = if s.loud then Noise.SearchLoud else Noise.SearchQuiet, volume = if s.loud then 0.9 else 1.8, fresh = not s.at and bare() })
	task.delay(Sfx.seconds(name) * random:NextNumber(0.95, 1.15), rummage, s, going)
end

local function openUp(s: Search, type: string, going: () -> boolean)
	local name = OPENS[type] or "OpenCrate"
	if not Sfx.ready("Open") then
		name = if s.metal then "OpenMetal" else "OpenWood" -- until the file with the new sounds is uploaded
	end
	-- Crouched it is the same lid, eased open.
	Sfx.play(name, { at = s.at, metres = if s.loud then Noise.SearchLoud else Noise.SearchQuiet, volume = if s.loud then 1 else 1.4, pitch = if s.loud then 1 else 0.88, fresh = not s.at and bare() })
	task.delay(Sfx.seconds(name) * 0.7, rummage, s, going)
end

-- The server writes on a character what it searches: "Safe", or "Safe:quiet" while it stays down.
local function searched(player: Player, character: Model)
	local value = character:GetAttribute("Search") :: string?
	local s = others[player]
	if not value then
		others[player] = nil
		if s and s.playing then
			s.playing.stop()
		end
		return
	end
	local parts = value:split(":")
	local loud = parts[2] ~= "quiet"
	if s then
		s.loud = loud
		return
	end
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		local new: Search = { loud = loud, metal = METAL[parts[1]] == true, at = root }
		others[player] = new
		openUp(new, parts[1], function()
			return others[player] == new and root.Parent ~= nil
		end)
	end
end

local function listenTo(player: Player)
	local function watch(character: Model)
		others[player] = nil
		character:GetAttributeChangedSignal("Search"):Connect(function()
			searched(player, character)
		end)
	end
	player.CharacterAdded:Connect(watch)
	if player.Character then
		watch(player.Character)
	end
end

local function later(current: number, seconds: number, name: string)
	task.delay(seconds, function()
		if current == token and State.channel then
			Sfx.play(name)
		end
	end)
end

local function heldWeapon(): Weapons.Weapon?
	local run = State.run
	local items: { Types.Stack } = if run then run.items else {}
	for _, stack in items do
		if run and stack.uid == run.weapon then
			return Attachments.weapon(stack)
		end
	end
	return nil
end

local function reload(current: number, seconds: number)
	local weapon = heldWeapon()
	if weapon and weapon.magazine and weapon.magazine <= 6 and not weapon.swaps then
		-- Round by round
		local rounds = weapon.magazine
		for index = 1, rounds do
			later(current, seconds * (0.1 + 0.7 * index / rounds), "Shell")
		end
	else
		Sfx.play("MagOut")
		later(current, seconds * 0.6, "MagIn")
	end
	later(current, seconds * 0.86, "Rack")
end

local function medicine(label: string)
	for _, item in Items do
		if item.name == label and item.use then
			local use = item.use :: any
			Sfx.play(if use.refillFilter then "Mask" elseif use.heal then "Bandage" elseif use.repair then "Rack" else "Pills")
			return
		end
	end
end

local function channel(view: Types.ChannelView?)
	stopSearch()
	if not view then
		return
	end
	if view.kind == "open" then
		local kind = "Bag"
		for type, config in Containers.Types do
			kind = if config.name == view.label then type else kind
		end
		local new: Search = { loud = not view.quiet, metal = METAL[kind] == true }
		local current = token
		search = new
		openUp(new, kind, function()
			return current == token
		end)
	elseif view.kind == "reload" then
		reload(token, view.seconds)
	else
		medicine(view.label)
	end
end

local function bag(run: Types.RunView?)
	local before = lastRun
	lastRun = run
	if not run or not before then
		return
	end
	if run.weapon ~= before.weapon and run.weapon then
		Sfx.play("Draw")
	end
	if State.container and run.weight > before.weight + 1e-3 then
		Sfx.play("Take", { fresh = bare() })
	end
	if run.bolts < before.bolts then
		local camera = workspace.CurrentCamera.CFrame
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { localPlayer.Character :: any }
		local reach = camera.LookVector * 60
		local hit = workspace:Raycast(camera.Position, reach, params)
		local at = if hit then hit.Position else camera.Position + reach
		task.delay((at - camera.Position).Magnitude / 90, function()
			Sfx.play("Bolt", { at = at, metres = Noise.Bolt })
		end)
	end
end

-- Mutants ------------------------------------------------------------------------------------------------

local function mutantState(mutant: Mutant, before: string)
	local voice = VOICES[mutant.type] or VOICES.PackHunter
	local at = mutant.position + Vector3.new(0, 2, 0)
	if not voices[mutant.id] or voices[mutant.id].mutant ~= mutant then
		voices[mutant.id] = { mutant = mutant, health = mutant.health, nextIdle = os.clock() + random:NextNumber(1, 6), nextHurt = 0 }
	end
	local state: string = mutant.state
	if before == "" and not table.find({ "Howl", "Emerge" }, state) then
		return -- just came into view
	end
	local function cry(name: string, metres: number)
		Sfx.play(name, { at = at, metres = metres, pitch = voice.pitch, volume = voice.volume })
	end
	local ability = voice.abilities and voice.abilities[state]
	if ability then
		cry(ability, if state == "Tired" then IDLE_METRES elseif voice.far then HOWL_METRES else FIGHT_METRES)
	elseif state == "Attack" then
		cry(voice.attack, FIGHT_METRES)
	elseif state == "Howl" then
		Sfx.play("PackHowl", { at = at, metres = HOWL_METRES })
	elseif state == "Emerge" then
		Sfx.play("BurrowRumble", { at = at, metres = FIGHT_METRES })
	elseif state == "Dead" then
		if not voice.mute then
			cry("MonsterDeath", FIGHT_METRES)
		end
	elseif state == "Run" and before ~= "Attack" and voice.alert then
		cry(voice.alert, FIGHT_METRES)
	end
end

local function speak(now: number)
	for id, entry in voices do
		local mutant = entry.mutant
		if mutant.state == "Dead" or now - mutant.seen > 1 then
			voices[id] = nil
			continue
		end
		local at = mutant.position + Vector3.new(0, 2, 0)
		local voice = VOICES[mutant.type] or VOICES.PackHunter
		if mutant.health < entry.health and now >= entry.nextHurt and not voice.mute then
			entry.nextHurt = now + 0.5
			Sfx.play("MonsterHurt", { at = at, metres = FIGHT_METRES, pitch = voice.pitch, volume = voice.volume })
		end
		entry.health = mutant.health
		if now >= entry.nextIdle then
			entry.nextIdle = now + random:NextNumber(3, 9)
			if voice.idle and (mutant.state == "Idle" or mutant.state == "Walk") then
				Sfx.play(voice.idle, { at = at, metres = IDLE_METRES, pitch = voice.pitch, volume = voice.volume })
			end
		end
	end
end

-- Surroundings -------------------------------------------------------------------------------------------

local function surroundings(now: number, dt: number)
	local inRun = State.run ~= nil
	local sewers = State.match ~= nil and State.match.block == "Sewers"
	if now >= nextProbe then
		nextProbe = now + INDOORS_EVERY
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { localPlayer.Character :: any }
		indoors = sewers or workspace:Raycast(workspace.CurrentCamera.CFrame.Position, Vector3.new(0, CEILING, 0), params) ~= nil
		if Sfx.ready("Steps") then
			SoundService.AmbientReverb = if not inRun
				then Enum.ReverbType.NoReverb
				elseif sewers then Enum.ReverbType.SewerPipe
				elseif indoors then Enum.ReverbType.Room
				else Enum.ReverbType.City
		end
	end
	if wind and windTone then
		local volume = if not inRun or sewers then 0 elseif indoors then WIND * 0.35 else WIND
		local blend = 1 - math.exp(-2 * dt)
		wind.Volume += (volume - wind.Volume) * blend
		windTone.HighGain += ((if indoors then -24 else 0) - windTone.HighGain) * blend
	end
	if inRun and now >= nextFar then
		if nextFar > 0 then
			local angle = random:NextNumber(0, 2 * math.pi)
			local at = workspace.CurrentCamera.CFrame.Position + Vector3.new(math.cos(angle), 0.1, math.sin(angle)) * random:NextNumber(35, 90)
			local name = if sewers then "Drip" elseif not indoors and random:NextNumber() < 0.35 then "Crow" else "Far"
			Sfx.play(name, { at = at, metres = 45 })
		end
		nextFar = now + (if sewers then random:NextNumber(3, 9) else random:NextNumber(18, 45))
	end
end

-- Roblox's own footsteps, jumps and landings would play on top.
local function silenceDefaults(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not root then
		return
	end
	local function mute(object: Instance)
		if object:IsA("Sound") and object.Name ~= "Steps" and object.Name ~= "Body" then
			object.Volume = 0
		end
	end
	for _, object in root:GetChildren() do
		mute(object)
	end
	root.ChildAdded:Connect(mute)
end

function Sounds.update(dt: number)
	local now = os.clock()
	for _, player in Players:GetPlayers() do
		if player ~= localPlayer or not ownSteps then
			walk(player, dt)
		end
	end
	if State.run then
		breathe(now)
		beat(now)
	end
	speak(now)
	surroundings(now, dt)
end

function Sounds.start()
	Sfx.start()
	State.changed("step", function(footfall: { gait: Gait })
		ownSteps = true
		if localPlayer.Character then
			step(localPlayer.Character, footfall.gait, true)
		end
	end)
	State.changed("land", function(speed: number)
		Sfx.play("Land", { volume = math.clamp(math.abs(speed) / 60, 0.25, 1) })
	end)
	State.changed("crouch", function()
		if State.run then
			Sfx.play("Cloth", { volume = 0.8 })
		end
	end)
	State.changed("health", hurt)
	State.changed("channel", channel)
	State.changed("run", bag)
	State.changed("mutantState", function(change: { mutant: Mutant, before: string })
		mutantState(change.mutant, change.before)
	end)
	State.changed("anomaly", function(view: Types.AnomalyView)
		if view.triggered then
			Sfx.play(if view.type == "Electric" then "Spark" else "Far", { at = view.position, metres = 30 })
		end
	end)
	-- From the stealth system: standing up halfway makes a search loud, and a sting when mutants have heard the player.
	State.changed("stealth", function(view: Types.Stealth?)
		if view and view.rush then
			Sfx.play("Rush")
		end
		if view and search and not search.loud and view.noise >= Noise.SearchLoud then
			search.loud = true
		end
	end)
	State.changed("match", function(match: Types.MatchView?)
		local block = match and match.status ~= "Resetting" and workspace:FindFirstChild(match.block)
		if block ~= Sounds.block then
			Sounds.block = block or nil
			Floors.watch(Sounds.block)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		walkers[player] = nil
		others[player] = nil
	end)
	Net.event("StashOpened").OnClientEvent:Connect(function(stash: BasePart?)
		if stash then -- otherwise it is not streamed in
			local name = if Sfx.ready("Open") then "OpenStash" else "OpenMetal"
			Sfx.play(name, { at = stash, metres = Noise.Stash, volume = 1.3 })
		end
	end)
	Net.event("ExtractionAlarm").OnClientEvent:Connect(function(id: number)
		local match = State.match
		local exits: { Types.ExtractionView } = if match then match.extractions else {}
		for _, exit in exits do
			if exit.id == id then
				Sfx.play("Alarm", { at = exit.position, metres = Extraction.AlarmMetres, near = Extraction.AlarmNear })
			end
		end
	end)
	Players.PlayerAdded:Connect(listenTo)
	for _, player in Players:GetPlayers() do
		if player ~= localPlayer then
			listenTo(player)
		end
	end

	if Sfx.ready("Steps") then
		local function watch(player: Player)
			player.CharacterAdded:Connect(silenceDefaults)
			if player.Character then
				task.spawn(silenceDefaults, player.Character)
			end
		end
		Players.PlayerAdded:Connect(watch)
		for _, player in Players:GetPlayers() do
			watch(player)
		end
	end
	if Sfx.ready("Wind") then
		local sound = Instance.new("Sound")
		sound.Name = "HotzoneWind"
		sound.SoundId = Sfx.id("Wind")
		sound.Looped = true
		sound.Volume = 0
		local tone = Instance.new("EqualizerSoundEffect")
		tone.LowGain, tone.MidGain, tone.HighGain = 0, 0, 0
		tone.Parent = sound
		sound.Parent = SoundService
		sound:Play()
		wind, windTone = sound, tone
	end
end

return Sounds
