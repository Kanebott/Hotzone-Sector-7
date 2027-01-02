--!strict
-- The players who are inside the block right now, and what each of them carries.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Zones = require(Shared.Config.Zones)
local Tutorial = require(Shared.Config.Tutorial)
local Items = require(Shared.Config.Items)
local Weapons = require(Shared.Config.Weapons)
local Attachments = require(Shared.Logic.Attachments)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local Outfit = require(script.Parent.Outfit)
local Goggles = require(Shared.Models.Goggles)
local WeaponModels = require(script.Parent.WeaponModels)

type Stack = Types.Stack

export type Channel = {
	endsAt: number,
	check: () -> boolean,
	done: () -> (),
}
-- Rounds in a magazine. Free rookie rounds are counted apart, so unloading cannot turn them into real ones.
export type Magazine = { own: number, bound: number, ammo: string }
export type Run = {
	player: Player,
	squad: string?,
	party: string?, -- who left through the gate together
	startedAt: number,
	open: boolean, -- false once the run was settled, exactly once, by RunEnd
	spawned: boolean,
	baseKg: number,
	items: { Stack },
	nextUid: () -> number,
	pouch: { number }, -- uids in the secure pouch
	insured: number?, -- uid of the gun gear insurance covers in this run
	charms: { [string]: string }, -- by weapon id
	skins: { [string]: string },
	opened: number, -- containers searched
	bolts: number,
	xp: number,
	rad: number,
	zone: Zones.Level,
	heat: number,
	needle: Vector3?,
	extraRad: number, -- % per second from a chemical anomaly
	pull: Vector3?,
	extract: number, -- seconds stood in an extraction point
	extracting: boolean,
	exit: number?, -- the extraction point it stands in
	ground: Vector3?, -- where it last stood on something
	sprint: boolean,
	crouch: boolean?,
	aim: boolean?, -- down the sights
	lean: number?, -- -1 left, 1 right
	lightOff: boolean?, -- the torch or laser on the gun is switched off
	channel: Channel?,
	viewing: number?, -- container id
	weapon: number?, -- uid of the weapon in hand
	magazines: { [number]: Magazine },
	nextAttack: number,
	stunnedUntil: number,
	slowedUntil: number?, -- after a hit
	nextStep: number, -- when the next footstep can be heard
	kills: number,
	searched: number, -- containers of the block searched first
	found: { [string]: number }, -- items taken out of the block itself, for haul quests
	training: ("Steps" | "Exit")?, -- the tutorial: nobody dies; "Exit" once the exit works
	cooldowns: { [string]: number },
	lastHit: { cause: string, at: number }?,
	-- Developer tools (Systems/AdminService). A test raid brings nothing new home.
	test: boolean?,
	god: boolean?,
	ghost: boolean?, -- monsters do not notice it
	free: boolean?, -- flying, noclip or fast: MovementGuard leaves it alone
	boost: number?, -- walking speed factor
	root: BasePart,
	humanoid: Humanoid,
}

local Runs = {}

local active: { [Player]: Run } = {}

function Runs.all(): { [Player]: Run }
	return active
end

function Runs.count(): number
	local count = 0
	for _ in active do
		count += 1
	end
	return count
end

-- Only runs that are spawned and alive can act.
function Runs.get(player: Player): Run?
	local run = active[player]
	return if run and run.open and run.spawned and run.humanoid.Health > 0 then run else nil
end

function Runs.set(player: Player, run: Run?)
	active[player] = run :: any
end

function Runs.applySpeed(run: Run)
	local overweight = Inventory.weight(run.items) > Inventory.capacity(run.items, run.baseKg)
	local speed = if run.crouch
		then Game.CrouchSpeed
		elseif run.sprint and not overweight then Game.SprintSpeed
		else Game.WalkSpeed
	if run.aim then
		speed *= Game.AimSpeed
	end
	if overweight then
		speed *= Game.OverweightSpeed
	end
	if run.rad >= Zones.SickAt then
		speed *= Zones.SickSpeed
	end
	if os.clock() < (run.slowedUntil or 0) then
		speed *= Game.Hurt.Speed
	end
	if Runs.stunned(run) then
		speed = 0
	end
	if run.boost then
		speed *= run.boost
	end
	if run.humanoid.WalkSpeed ~= speed then
		run.humanoid.WalkSpeed = speed
	end
end

-- Tips the upper body so that others see the lean. Joints keep their place; only their turn changes.
function Runs.pose(run: Run)
	local character = run.root.Parent
	local torso = character and character:FindFirstChild("UpperTorso")
	local waist = torso and torso:FindFirstChild("Waist")
	if not waist or not waist:IsA("Motor6D") then
		return
	end
	local rest = waist:GetAttribute("Rest") :: CFrame?
	if not rest then
		rest = waist.C0
		waist:SetAttribute("Rest", rest)
	end
	waist.C0 = (rest :: CFrame) * CFrame.Angles(0, 0, math.rad(-16.1 * (run.lean or 0)))
end

function Runs.stunned(run: Run): boolean
	return os.clock() < run.stunnedUntil
end

-- Out of the pouch, because it left the bag.
function Runs.unpouch(run: Run, uid: number)
	local at = table.find(run.pouch, uid)
	if at then
		table.remove(run.pouch, at)
	end
end

function Runs.held(run: Run): Stack?
	return if run.weapon then (Inventory.find(run.items, run.weapon)) else nil
end

function Runs.equip(run: Run, uid: number?)
	run.weapon = uid
	local held = Runs.held(run)
	if run.root.Parent then
		local charm = if held then run.charms[held.id] else nil
		WeaponModels.hold(run.root.Parent, if held then held.id else nil, if held then held.mods else nil, run.lightOff, charm, if held then run.skins[held.id] else nil)
	end
end

-- Moves rounds from the bag into the magazine of a weapon. Free rounds go first. `most` caps how full it gets.
function Runs.load(run: Run, weapon: Stack, most: number?)
	local stats = Attachments.weapon(weapon) :: Weapons.Weapon
	local size, ammo = stats.magazine, stats.ammo
	if size and most then
		size = math.min(size, most)
	end
	if not size or not ammo then
		return
	end
	local magazine = run.magazines[weapon.uid] or { own = 0, bound = 0, ammo = ammo }
	run.magazines[weapon.uid] = magazine
	for _, bound in { true, false } do
		for _, stack in table.clone(run.items) do
			local n = math.min(size - magazine.own - magazine.bound, stack.n)
			if n > 0 and stack.id == ammo and (stack.bound == true) == bound then
				Inventory.take(run.items, stack.uid, n)
				if bound then
					magazine.bound += n
				else
					magazine.own += n
				end
			end
		end
	end
end

-- Rounds in the bag for this gun.
function Runs.rounds(run: Run, gun: Stack?): number
	local weapon = gun and Weapons.Types[gun.id]
	local total = 0
	if weapon and weapon.ammo then
		for _, stack in run.items do
			total += if stack.id == weapon.ammo then stack.n else 0
		end
	end
	return total
end

-- At deployment: rounds that are not enough for two guns of one kind are shared, so neither is empty when switched to.
function Runs.loadAll(run: Run)
	local guns: { Stack } = {}
	for _, stack in run.items do
		if Weapons.Types[stack.id] and Weapons.Types[stack.id].magazine then
			table.insert(guns, stack)
		end
	end
	for index, gun in guns do
		local same = 0
		for other = index, #guns do
			same += if guns[other].id == gun.id then 1 else 0
		end
		Runs.load(run, gun, math.ceil(Runs.rounds(run, gun) / same))
	end
	-- What a small magazine could not take goes to the others.
	for _, gun in guns do
		Runs.load(run, gun)
	end
end

-- Puts the rounds of one weapon, or of all, back into the bag. Needed before a weapon leaves the player.
function Runs.unload(run: Run, uid: number?)
	for weapon, magazine in table.clone(run.magazines) do
		if not uid or uid == weapon then
			Inventory.add(run.items, run.nextUid, magazine.ammo, magazine.own)
			Inventory.add(run.items, run.nextUid, magazine.ammo, magazine.bound, nil, true)
			run.magazines[weapon] = nil
		end
	end
end

-- After items were removed: never keep a weapon in hand that is gone.
function Runs.checkHeld(run: Run)
	if not Runs.held(run) then
		local other = Inventory.ofCategory(run.items, "weapon")
		Runs.equip(run, if other then other.uid else nil)
	end
end

function Runs.sync(run: Run)
	local magazine = if run.weapon then run.magazines[run.weapon] else nil
	local ammo = Runs.rounds(run, Runs.held(run))
	local view: Types.RunView = {
		items = run.items,
		weight = Inventory.weight(run.items),
		capacity = Inventory.capacity(run.items, run.baseKg),
		pouch = run.pouch,
		bolts = run.bolts,
		weapon = run.weapon,
		magazine = if magazine then magazine.own + magazine.bound else 0,
		ammo = ammo,
	}
	NetService.send(run.player, "RunSync", view)
	local character = run.player.Character
	if run.spawned and character then
		local mask = Inventory.ofCategory(run.items, "mask")
		Outfit.face(character, if mask then mask.id else nil)
		Goggles.wear(character, Inventory.ofCategory(run.items, "headgear") ~= nil)
	end
end

function Runs.damage(run: Run, amount: number, cause: string)
	if run.god then
		return
	end
	if run.training then
		amount = math.min(amount, run.humanoid.Health - Tutorial.LowestHealth)
		if amount <= 0 then
			return
		end
	end
	run.lastHit = { cause = cause, at = os.clock() }
	run.humanoid:TakeDamage(amount)
end

function Runs.protection(run: Run, category: string): number
	local worn = Inventory.ofCategory(run.items, category)
	return if worn then Items[worn.id].protection or 0 else 0
end

-- A hit by a player or a monster from `from`: damage that armor protects against, a limp, and blood for all to see.
function Runs.hurt(run: Run, amount: number, cause: string, from: Vector3?)
	local dealt = amount * (1 - Runs.protection(run, "armor"))
	local before = run.humanoid.Health
	Runs.damage(run, dealt, cause)
	if run.humanoid.Health >= before then
		return
	end
	local hurt = Game.Hurt
	local seconds = math.clamp(dealt / hurt.DamagePerSecond, hurt.Least, hurt.Most)
	run.slowedUntil = math.max(run.slowedUntil or 0, os.clock() + seconds)
	Runs.applySpeed(run)
	local at = run.root.Position
	local out = if from then at - from else Vector3.zero
	local direction = if out.Magnitude > 0.1 then out.Unit else run.root.CFrame.LookVector
	-- The point is on the side of the body that was hit.
	NetService.sendAll("HitFx", { userId = run.player.UserId, point = at - direction * 0.8, direction = direction, damage = dealt } :: Types.HitView)
end

-- One timed action at a time: opening a container or using an item. It stops when `check` fails.
function Runs.startChannel(run: Run, kind: "open" | "use" | "reload", label: string, seconds: number, check: () -> boolean, done: () -> (), quiet: boolean?)
	run.channel = { endsAt = os.clock() + seconds, check = check, done = done }
	NetService.send(run.player, "ChannelSync", { kind = kind, label = label, seconds = seconds, quiet = quiet } :: Types.ChannelView)
end

function Runs.stepChannel(run: Run)
	local channel = run.channel
	if not channel then
		return
	end
	local ok = channel.check()
	if ok and os.clock() < channel.endsAt then
		return
	end
	run.channel = nil
	local character = run.root.Parent
	if character then
		character:SetAttribute("Search", nil)
	end
	NetService.send(run.player, "ChannelSync", nil)
	if ok then
		channel.done()
	end
end

return Runs
