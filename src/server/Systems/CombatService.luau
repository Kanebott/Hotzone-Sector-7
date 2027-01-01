--!strict
-- Weapons in players' hands. The client only says where it aims; everything else is decided here.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Attachments = require(Shared.Logic.Attachments)
local Weapons = require(Shared.Config.Weapons)
local Zones = require(Shared.Config.Zones)
local Items = require(Shared.Config.Items)
local Mutants = require(Shared.Config.Mutants)
local Hit = require(Shared.Logic.Hit)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local ExtractionService = require(script.Parent.ExtractionService)
local MutantService = require(script.Parent.MutantService)
local NoiseService = require(script.Parent.NoiseService)
local WeaponModels = require(script.Parent.WeaponModels)
local Runs = require(script.Parent.Runs)

local METRE = Game.StudsPerMeter
local HEAD = Vector3.new(0, 1.5, 0)
local PEEK_STUDS = 1.265 -- the same as the camera of a leaning player
local PLAYER_RADIUS = 2.2
local EARLY = 0.05 -- seconds a shot may arrive too soon because of network jitter

local CombatService = {}

type Victim = { position: Vector3, radius: number, run: Runs.Run?, mutant: number? }

-- No PvP right after spawning and around extraction points, neither dealing nor taking damage.
function CombatService.isSafe(run: Runs.Run): boolean
	return os.clock() - run.startedAt < Weapons.SpawnProtection
		or ExtractionService.isNear(run.root.Position, Weapons.TruceRange * METRE)
end

local function mates(a: Runs.Run, b: Runs.Run): boolean
	return a.squad ~= nil and a.squad == b.squad
end

local function victims(attacker: Runs.Run): { Victim }
	local list: { Victim } = MutantService.targets() :: any
	if not CombatService.isSafe(attacker) then
		for _, run in Runs.all() do
			if run ~= attacker and not mates(run, attacker) and run.spawned and run.humanoid.Health > 0 and not CombatService.isSafe(run) then
				table.insert(list, { position = run.root.Position, radius = PLAYER_RADIUS, run = run })
			end
		end
	end
	return list
end

-- Distance to the first wall in that direction. Characters do not count as walls.
local function wall(from: Vector3, direction: Vector3, range: number): number?
	local characters: { Instance } = {}
	for _, run in Runs.all() do
		if run.spawned and run.root.Parent then
			table.insert(characters, run.root.Parent)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = characters
	local result = workspace:Raycast(from, direction * range, params)
	return if result then (result.Position - from).Magnitude else nil
end

-- Where a shot starts. A leaning head shoots from beside the body, but never from behind a wall.
local function origin(run: Runs.Run): Vector3
	local from = run.root.Position + HEAD
	if run.aim and run.lean then
		local side = run.root.CFrame.RightVector * run.lean
		local stop = wall(from, side, PEEK_STUDS + 0.3)
		from += side * math.max(0, math.min(PEEK_STUDS, (stop or math.huge) - 0.3))
	end
	return from
end

-- Where a shot aimed at `aim` would end up, without the spread. For the laser sight.
function CombatService.trace(run: Runs.Run, aim: Vector3): Vector3?
	local held = Runs.held(run)
	local weapon = if held then Attachments.weapon(held) else nil
	local from = origin(run)
	if not weapon or (aim - from).Magnitude < 0.1 then
		return nil
	end
	local direction = (aim - from).Unit
	local range = weapon.range * METRE
	local stop = wall(from, direction, range)
	local index, distance = Hit.ray(from, direction, stop or range, victims(run) :: any)
	return from + direction * (if index then distance else stop or range)
end

local function attack(run: Runs.Run, aim: Vector3)
	local held = Runs.held(run)
	local now = os.clock()
	if not held or run.channel or Runs.stunned(run) or now < run.nextAttack - EARLY then
		return
	end
	local from = origin(run)
	if (aim - from).Magnitude < 0.1 then
		return
	end
	local direction = (aim - from).Unit
	local weapon = Attachments.weapon(held) :: Weapons.Weapon
	local broken = (held.dur or 0) <= 0
	run.nextAttack = math.max(now, run.nextAttack) + weapon.interval

	local muzzle = held.mods and held.mods.Muzzle
	local shot: Types.Shot = { shooter = run.player.UserId, weapon = held.id, noise = if held.mods then weapon.noise else nil, muzzle = muzzle, to = {}, hits = {} }
	if weapon.magazine then
		local magazine = run.magazines[held.uid]
		if not magazine or magazine.own + magazine.bound == 0 then
			return
		end
		if broken and math.random() < Weapons.JamChance then
			shot.jam = true
			NetService.sendAll("ShotFx", shot)
			return
		end
		if magazine.bound > 0 then
			magazine.bound -= 1
		else
			magazine.own -= 1
		end
	end
	held.dur = math.max(0, (held.dur or 0) - weapon.wear)
	NoiseService.emit(from, weapon.noise)
	if weapon.magazine and not (muzzle and Mutants.Moth.hides[muzzle]) then
		MutantService.flash(run)
	end

	local list = victims(run)
	local damage = weapon.damage * (if broken then Weapons.BrokenDamage else 1)
	local dealt: { [number]: number } = {}
	if weapon.class == "Melee" then
		local reach = weapon.range * METRE
		local index = Hit.swing(from, direction, reach, list :: any)
		local target = if index then list[index] else nil
		if index and target then
			local offset = target.position - from
			local blocked = wall(from, offset.Unit, offset.Magnitude)
			if not blocked then
				dealt[index] = damage
			end
		end
		table.insert(shot.to, if target then target.position else from + direction * reach)
		table.insert(shot.hits, if next(dealt) then "flesh" else "none")
	else
		local range = weapon.range * METRE
		local steady = if run.aim then Weapons.AimSpread * (weapon.aimSpread or 1) else 1
		-- A laser that is switched on shows where a shot from the hip goes, so it goes there.
		local lased = held.mods ~= nil and held.mods.Tactical == "Laser" and not run.lightOff
		local spread = (weapon.spread or 0) * steady + (if run.aim or lased then 0 else weapon.hip or 0) + (if run.rad >= Zones.SickAt then Weapons.SickSpread else 0)
		for _ = 1, weapon.pellets or 1 do
			local path = Hit.spread(direction, spread, math.random)
			local stop = wall(from, path, range)
			local index, distance = Hit.ray(from, path, stop or range, list :: any)
			if index then
				dealt[index] = (dealt[index] or 0) + damage
			end
			table.insert(shot.to, from + path * distance)
			table.insert(shot.hits, if index then "flesh" elseif stop then "wall" else "none")
		end
	end
	for index, amount in dealt do
		local target = list[index]
		if target.run then
			Runs.hurt(target.run, amount, "Stalker", from)
		elseif target.mutant then
			MutantService.hurt(target.mutant, amount, run)
		end
	end
	NetService.sendAll("ShotFx", shot)
	local magazine = run.magazines[held.uid]
	NetService.send(run.player, "MagazineSync", {
		weapon = held.uid,
		magazine = if magazine then magazine.own + magazine.bound else 0,
		dur = held.dur or 0,
	} :: Types.MagazineView)
end

function CombatService.start()
	-- The others see the laser: its end is worked out here, the same way a shot is.
	NetService.on("LaserAim", function(player, aim: Vector3)
		local run = Runs.get(player)
		local character = run and run.root.Parent
		if not run or not character then
			return
		end
		local held = Runs.held(run)
		local off = aim.Y < -9000 -- the client has nothing to show
		local on = held and held.mods and held.mods.Tactical == "Laser" and not run.lightOff and not off
		character:SetAttribute("Laser", if on then CombatService.trace(run, aim) else nil)
	end)

	NetService.on("Attack", function(player, aim: Vector3)
		local run = Runs.get(player)
		if run then
			attack(run, aim)
		end
	end)

	NetService.on("SetLean", function(player, side: number)
		local run = Runs.get(player)
		if run and side <= 2 then
			run.lean = if side == 1 then -1 elseif side == 2 then 1 else nil
			Runs.pose(run)
		end
	end)

	NetService.on("SetAim", function(player, aim: boolean)
		local run = Runs.get(player)
		if run then
			run.aim = aim
			if not aim then
				run.lean = nil
				Runs.pose(run)
			end
			Runs.applySpeed(run)
		end
	end)

	NetService.on("SetTactical", function(player, on: boolean)
		local run = Runs.get(player)
		if run then
			run.lightOff = not on
			if run.root.Parent then
				WeaponModels.light(run.root.Parent, on)
			end
		end
	end)

	NetService.on("EquipWeapon", function(player, uid: number)
		local run = Runs.get(player)
		if not run then
			return false, "NotReady"
		end
		if run.channel then
			return false, "Busy"
		end
		local stack = Inventory.find(run.items, uid)
		if not stack or not Weapons.Types[stack.id] then
			return false, "NotOwned"
		end
		Runs.equip(run, uid)
		Runs.sync(run)
		return true
	end)

	-- Puts an attachment from the bag straight onto the gun in hand. What it replaces goes back into the bag.
	NetService.on("QuickFit", function(player, uid: number)
		local run = Runs.get(player)
		if not run then
			return false, "NotReady"
		end
		if run.channel then
			return false, "Busy"
		end
		local held = Runs.held(run)
		local part = Inventory.find(run.items, uid)
		if not part then
			return false, "NotOwned"
		end
		-- Free rookie gear never leaves the run, so a part put on it would be lost with it.
		-- Free gear and real gear do not mix, either way.
		if not held or (held.bound == true) ~= (part.bound == true) then
			return false, "NotAllowed"
		end
		local mods = Attachments.with(held.id, held.mods, part.id)
		if not mods then
			return false, "DoesNotFit"
		end
		-- Rounds that no longer fit the magazine go back into the bag.
		local magazine = run.magazines[held.uid]
		local size = Attachments.compute(held.id, mods).magazine
		if magazine and size and magazine.own + magazine.bound > size then
			Runs.unload(run, held.uid)
		end
		local ok, code = Attachments.fit(run.items, held.uid, uid, run.nextUid)
		if not ok then
			return false, code
		end
		if not Inventory.find(run.items, uid) then
			Runs.unpouch(run, uid)
		end
		Runs.equip(run, held.uid)
		Runs.sync(run)
		return true
	end)

	NetService.on("Reload", function(player)
		local found = Runs.get(player)
		if not found then
			return false, "NotReady"
		end
		local run: Runs.Run = found
		local held = Runs.held(run)
		local weapon = if held then Attachments.weapon(held) else nil
		if not held or not weapon or not weapon.magazine or not weapon.reload then
			return false, "NotAllowed"
		end
		if run.channel then
			return false, "Busy"
		end
		local magazine = run.magazines[held.uid]
		if magazine and magazine.own + magazine.bound >= weapon.magazine then
			return false, "Full"
		end
		if Runs.rounds(run, held) == 0 then
			return false, "NoAmmo"
		end
		Runs.startChannel(run, "reload", `Reloading {Items[held.id].name}`, weapon.reload, function()
			return Runs.held(run) == held
		end, function()
			Runs.load(run, held)
			Runs.sync(run)
		end)
		return true
	end)
end

return CombatService
