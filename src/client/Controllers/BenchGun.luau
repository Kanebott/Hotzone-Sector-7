--!strict
-- The gun on the arsenal table and the parts beside it. `show` says what should lie where; whatever is somewhere else travels
-- there: a part is picked up, held in front of its place, and pushed, screwed or clicked onto the gun, and the same backwards.
-- Everything here is only on this player's screen, so several players can use the table at once.
--
-- The marker ArsenalGun is the middle of the table top: -Z is the left of the screen, +X the far edge. A gun lies on its right
-- side with the muzzle to the left, so in the frame of the gun -X is up from the table and -Y is towards the player.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AttachmentRigs = require(ReplicatedStorage.Shared.Config.AttachmentRigs)
local Parts = require(ReplicatedStorage.Shared.Config.Attachments)
local State = require("./State")
local Cosmetics = require(ReplicatedStorage.Shared.Models.Cosmetics)
local WeaponParts = require(ReplicatedStorage.Shared.Models.WeaponParts)
local Types = require(ReplicatedStorage.Shared.Types)
local Look = require("../UI/TacticalTheme")
local Sfx = require("./Sfx")

local v = Vector3.new
local LIE = CFrame.Angles(0, 0, -math.pi / 2)
local UP = v(-1, 0, 0) -- away from the table, in the frame of the gun
local GUN_X = -0.45 -- the gun lies on the near half of the table, loose parts in two rows on the far one
local ROWS = { 0.62, 1.2 }
local GAP = 0.14
local FACTORY = "Factory" -- the magazine that belongs to the gun
local GHOST = 0.55 -- a part the player does not have
local DROP, DROP_SECONDS = 0.7, 0.38
local FLASH_SECONDS = 0.45

-- Camera
local FOV = 36
local PITCH = math.rad(56)
local GLIDE_SECONDS = 0.6
-- The part of the 1672x941 sheet that no panel covers, and its middle, as shares of the sheet.
local FREE, MIDDLE_X, MIDDLE_Y, SHEET = 0.53, 0.06, 0.07, 1672 / 941

type Placed = WeaponParts.Placed
type Where = "Lay" | "Hover" | "Seat"
type Step = {
	offset: Vector3,
	turn: CFrame,
	seconds: number,
	lift: number?, -- how high the way arches over the table
	spin: number?, -- whole turns round the barrel
	sound: string?, -- when the step starts
	lands: string?, -- when it is over
	seats: boolean?,
}
-- How a part comes to its place. `hover`: held in front of it. `near`: touching. From the seat, in the frame of the gun.
type Way = {
	hover: Vector3,
	near: Vector3,
	tilt: number?,
	spin: number?,
	seconds: number,
	on: string,
	off: string,
}
type Unit = {
	id: string,
	slot: string,
	model: Model,
	pieces: { Placed },
	pivot: CFrame, -- where it is fastened
	where: Where,
	ghost: boolean,
	lay: Vector3, -- offset at which it lies in its row
	layTurn: CFrame,
	offset: Vector3,
	turn: CFrame, -- round the pivot
	steps: { Step },
	wait: number,
	begun: boolean,
	spent: number,
	fromOffset: Vector3,
	fromTurn: CFrame,
	flash: Highlight?,
	flashed: number,
}

local WAYS: { [string]: Way } = {
	Optic = { hover = v(-0.2, 0.5, 0.22), near = v(0, 0.02, 0.22), seconds = 0.24, on = "Dry", off = "Take" },
	Muzzle = {
		hover = v(-0.05, 0, -0.65),
		near = v(0, 0, -0.16),
		spin = 2,
		seconds = 0.55,
		on = "Dry",
		off = "Take",
	},
	Foregrip = { hover = v(-0.15, -0.5, 0), near = v(0, -0.07, 0), seconds = 0.16, on = "Dry", off = "Take" },
	Tactical = { hover = v(-0.6, 0, 0), near = v(-0.08, 0, 0), seconds = 0.16, on = "Dry", off = "Take" },
	Magazine = {
		hover = v(-0.4, -0.62, 0.72),
		near = v(0, -0.2, -0.05),
		tilt = 12,
		seconds = 0.2,
		on = "MagIn",
		off = "MagOut",
	},
	Stock = { hover = v(-0.1, 0, 0.6), near = v(0, 0, 0.08), seconds = 0.18, on = "Dry", off = "Take" },
	-- `hover` and `near` begin in front of the muzzle, because the cord goes over the barrel.
	Wrap = { hover = v(-0.05, 0, -0.6), near = v(0, 0, -0.3), seconds = 0.6, on = "Cloth", off = "Cloth" },
}

local BenchGun = { FieldOfView = FOV }

local root: Model?
local gunId = ""
local gunUid: number?
local body: { Placed } = {}
local worn = "" -- skin and charm on the gun on the table

local function looks(id: string): (string?, string?, string)
	local profile = State.profile
	local skin = if profile then profile.shop.skins[id] else nil
	local charm = if profile then profile.shop.charms[id] else nil
	return skin, charm, `{skin}/{charm}`
end
local units: { [string]: Unit } = {}
local lying = CFrame.identity -- the gun on the table
local span = 4 -- length of what the camera has to see
local dropped = 0 -- seconds since the gun was laid down
local kick = 0 -- what a part that clicks in does to the gun
local clock = 0

local opened: CFrame? -- where the camera was before
local glide = 1
local focus: Vector3? -- in the frame of the marker
local near = 1
local goal, goalNear = v(0, 0, 0), 1

local function table_(): CFrame?
	local lobby = workspace:FindFirstChild("Lobby")
	local markers = lobby and lobby:FindFirstChild("Markers")
	local folder = markers and markers:FindFirstChild("ArsenalGun")
	local part = folder and folder:FindFirstChildWhichIsA("BasePart")
	return if part then (part :: BasePart).CFrame else nil
end

-- The box round pieces that are turned by `turn`.
local function bounds(pieces: { Placed }, turn: CFrame): (Vector3, Vector3)
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, piece in pieces do
		local at, half = turn * piece.at, piece.part.Size / 2
		local x, y, z = at.RightVector * half.X, at.UpVector * half.Y, at.LookVector * half.Z
		local reach = v(
			math.abs(x.X) + math.abs(y.X) + math.abs(z.X),
			math.abs(x.Y) + math.abs(y.Y) + math.abs(z.Y),
			math.abs(x.Z) + math.abs(y.Z) + math.abs(z.Z)
		)
		low, high = low:Min(at.Position - reach), high:Max(at.Position + reach)
	end
	return low, high
end

local function round(pivot: CFrame, turn: CFrame): CFrame
	return pivot * turn * pivot:Inverse()
end

local function smooth(t: number): number
	return t * t * (3 - 2 * t)
end

local function way(unit: Unit): Way
	return WAYS[unit.id] or WAYS[unit.slot]
end

-- The held and the touching offset of a part on this gun.
local function stops(unit: Unit): (Vector3, Vector3)
	local on = way(unit)
	local shift = Vector3.zero
	if unit.id == "Wrap" then
		local low = bounds(body, CFrame.identity)
		shift = v(0, 0, low.Z - unit.pivot.Position.Z)
	end
	return on.hover + shift, on.near + shift
end

local function draw(unit: Unit, gun: CFrame)
	local at = gun * CFrame.new(unit.offset) * round(unit.pivot, unit.turn)
	for _, piece in unit.pieces do
		piece.part.CFrame = at * piece.at
	end
end

local function dress(unit: Unit, ghost: boolean)
	unit.ghost = ghost
	for _, piece in unit.pieces do
		piece.part.Transparency = if ghost then GHOST else 0
		piece.part.CastShadow = not ghost
	end
end

local function make(key: string, id: string, pieces: { Placed }, pivot: CFrame): Unit
	local model = Instance.new("Model")
	model.Name = key
	for _, piece in pieces do
		piece.part.Anchored = true
		piece.part.CastShadow = true
		piece.part.Parent = model
	end
	model.Parent = root
	return {
		id = id,
		slot = if id == FACTORY then "Magazine" else Parts.Types[id].slot,
		model = model,
		pieces = pieces,
		pivot = pivot,
		where = "Lay" :: Where,
		ghost = false,
		lay = Vector3.zero,
		layTurn = CFrame.identity,
		offset = Vector3.zero,
		turn = CFrame.identity,
		steps = {},
		wait = 0,
		begun = false,
		spent = 0,
		fromOffset = Vector3.zero,
		fromTurn = CFrame.identity,
		flash = nil,
		flashed = 0,
	}
end

local function destroy(key: string)
	units[key].model:Destroy()
	units[key] = nil
end

-- A magazine is longer than the row is deep.
local function layTurn(slot: string): CFrame
	return if slot == "Magazine" then CFrame.Angles(math.pi / 2, 0, 0) else CFrame.identity
end

local function factory(): { Placed }
	local list: { Placed } = {}
	for _, placed in WeaponParts.bare(gunId) do
		if placed.group == "Magazine" then
			table.insert(list, placed)
		else
			placed.part:Destroy()
		end
	end
	return list
end

-- Where each loose part of this gun lies: always the same place, whether the others are there or not.
local places: { [string]: Vector3 } = {} -- middle of the place, `Y` on the table top, in the frame of the marker

local function arrange(ids: { string })
	table.clear(places)
	local rows: { { { id: string, wide: number } } } = { {}, {} }
	local wides = { 0, 0 }
	for _, id in ids do
		local pieces: { Placed }, pivot = nil :: any, CFrame.identity
		if id == FACTORY then
			pieces = factory()
		else
			pieces, pivot = WeaponParts.fitted(gunId, id)
		end
		local slot = if id == FACTORY then "Magazine" else Parts.Types[id].slot
		local low, high = bounds(pieces, round(pivot, layTurn(slot)))
		for _, piece in pieces do
			piece.part:Destroy()
		end
		-- Into the row that is shorter so far.
		local row = if wides[1] <= wides[2] then 1 else 2
		local wide = high.Z - low.Z + GAP
		table.insert(rows[row], { id = id, wide = wide })
		wides[row] += wide
	end
	for index, row in rows do
		local z = -wides[index] / 2
		for _, entry in row do
			places[entry.id] = v(ROWS[index], 0, z + entry.wide / 2)
			z += entry.wide
		end
	end
end

local function settle(unit: Unit, copy: boolean)
	unit.layTurn = layTurn(unit.slot)
	local low, high = bounds(unit.pieces, round(unit.pivot, unit.layTurn))
	local place = places[unit.id]
	if copy then
		place += v(0.07, 0, 0.09)
	end
	-- From the marker to the frame of the gun: the lowest point touches the table, the middle is over the place.
	local at = (table_() or CFrame.identity) * place
	local there = lying:PointToObjectSpace(at)
	unit.lay = there - v(high.X, (low.Y + high.Y) / 2, (low.Z + high.Z) / 2)
end

local function put(unit: Unit, where: Where)
	unit.where = where
	table.clear(unit.steps)
	unit.wait = 0
	unit.begun = false
	unit.turn = if where == "Lay" then unit.layTurn else CFrame.identity
	unit.offset = if where == "Lay" then unit.lay elseif where == "Hover" then (stops(unit)) else Vector3.zero
end

local function send(unit: Unit, where: Where, wait: number)
	local was = unit.where
	unit.where = where
	unit.wait = wait
	unit.begun = false
	table.clear(unit.steps)
	local on = way(unit)
	local hover, touch = stops(unit)
	local tilt = CFrame.Angles(math.rad(on.tilt or 0), 0, 0)
	local function step(new: Step)
		table.insert(unit.steps, new)
	end
	if was == "Seat" then
		step({ offset = touch, turn = tilt, seconds = on.seconds * 0.8, spin = on.spin, sound = on.off })
	end
	if where == "Lay" then
		step({ offset = unit.lay, turn = unit.layTurn, seconds = 0.45, lift = 0.45, lands = "Take" })
		return
	end
	step({
		offset = hover,
		turn = tilt,
		seconds = if was == "Lay" then 0.42 else 0.24,
		lift = if was == "Lay" then 0.3 else 0,
		sound = if was == "Lay" then "Take" else nil,
	})
	if where == "Seat" then
		step({ offset = touch, turn = tilt, seconds = 0.2 })
		step({
			offset = Vector3.zero,
			turn = CFrame.identity,
			seconds = on.seconds,
			spin = on.spin,
			lands = on.on,
			seats = true,
		})
	end
end

local function sound(name: string, unit: Unit)
	local first = unit.pieces[1]
	Sfx.play(name, { at = if first then first.part.Position else nil, volume = 0.5 })
end

local function click(unit: Unit)
	kick = 1
	local flash = unit.flash or Instance.new("Highlight")
	flash.FillColor = Look.Orange
	flash.OutlineColor = Look.Orange
	flash.DepthMode = Enum.HighlightDepthMode.Occluded
	flash.Parent = unit.model
	unit.flash = flash
	unit.flashed = 0
end

local function move(unit: Unit, dt: number)
	if unit.wait > 0 then
		unit.wait -= dt
		return
	end
	local step = unit.steps[1]
	if not step then
		return
	end
	if not unit.begun then
		unit.begun = true
		unit.spent = 0
		unit.fromOffset, unit.fromTurn = unit.offset, unit.turn
		if step.sound then
			sound(step.sound, unit)
		end
	end
	unit.spent += dt
	local t = math.min(1, unit.spent / step.seconds)
	local eased = smooth(t)
	unit.offset = unit.fromOffset:Lerp(step.offset, eased) + UP * (step.lift or 0) * math.sin(math.pi * eased)
	unit.turn = unit.fromTurn:Lerp(step.turn, eased)
		* CFrame.Angles(0, 0, (step.spin or 0) * 2 * math.pi * eased)
	if t >= 1 then
		unit.offset, unit.turn = step.offset, step.turn
		unit.begun = false
		table.remove(unit.steps, 1)
		if step.lands then
			sound(step.lands, unit)
		end
		if step.seats then
			click(unit)
		end
	end
end

-- The gun with the little movement it still has.
local function now(): CFrame
	local t = math.min(1, dropped / DROP_SECONDS)
	return lying
		* CFrame.new(UP * (DROP * (1 - t * t) - kick * 0.03))
		* CFrame.Angles(0, 0, math.rad(kick * 0.8))
end

local function redraw()
	local gun = now()
	for _, piece in body do
		piece.part.CFrame = gun * piece.at
	end
	for _, unit in units do
		-- What does not touch the gun does not shake with it.
		local seated = unit.where == "Seat" and #unit.steps == 0
		local at = if seated then gun else lying
		if unit.where == "Hover" and #unit.steps == 0 then
			at *= CFrame.new(UP * 0.025 * math.sin(clock * 2.4))
		end
		draw(unit, at)
	end
end

local function lift(stack: Types.Stack, at: CFrame)
	BenchGun.clear()
	gunId, gunUid = stack.id, stack.uid
	local skin, charm, key = looks(stack.id)
	worn = key
	dropped = 0
	local new = Instance.new("Model")
	new.Name = "HotzoneBenchGun"
	root = new
	local ids = table.clone(Parts.Guns[gunId])
	local swaps = table.find(ids, "LongMagazine") ~= nil
	local own = false
	local bare = WeaponParts.bare(gunId)
	WeaponParts.paint(gunId, bare, skin)
	for _, placed in if charm then Cosmetics.charm(charm, gunId) else {} do
		table.insert(bare, { part = placed.part, at = placed.at, group = "Body" })
	end
	for _, piece in bare do
		if swaps and piece.group == "Magazine" then
			own = true
			piece.part:Destroy()
		else
			piece.part.Anchored = true
			piece.part.CastShadow = true
			piece.part.Parent = new
			table.insert(body, piece)
		end
	end
	if own then
		units[FACTORY] = make(FACTORY, FACTORY, factory(), CFrame.identity)
		table.insert(ids, FACTORY)
	end
	local all = table.clone(body)
	if own then
		table.move(units[FACTORY].pieces, 1, #units[FACTORY].pieces, #all + 1, all)
	end
	local low, high = bounds(all, CFrame.identity)
	span = high.Z - low.Z + (if Parts.Guns[gunId][1] == "StockPad" then 0.2 else 0.8)
	lying = at * CFrame.new(GUN_X - (low.Y + high.Y) / 2, high.X, -(low.Z + high.Z) / 2) * LIE
	arrange(ids)
	if own then
		settle(units[FACTORY], false)
	end
	new.Parent = workspace
end

-- `picked` is held in front of its place on the gun, `slot` is what the camera looks at. `count`: how many the stash has.
function BenchGun.show(stack: Types.Stack, picked: string?, slot: string?, count: (id: string) -> number)
	local at = table_()
	if not at then
		return
	end
	local fresh = not root or stack.uid ~= gunUid or stack.id ~= gunId or select(3, looks(stack.id)) ~= worn
	if fresh then
		lift(stack, at)
	end
	local mods: { [string]: string } = stack.mods or {}
	local wants: { [string]: { id: string, where: Where, ghost: boolean, copy: boolean } } = {}
	for _, id in Parts.Guns[gunId] do
		local on = mods[Parts.Types[id].slot] == id
		local spare = count(id)
		if on or id == picked or spare > 0 then
			wants[id] = {
				id = id,
				where = if on then "Seat" elseif id == picked then "Hover" else "Lay",
				ghost = not on and spare == 0,
				copy = false,
			}
		end
		if spare > (if on then 0 else 1) then
			wants[`{id}#2`] = { id = id, where = "Lay", ghost = false, copy = on == false }
		end
	end
	if units[FACTORY] then
		wants[FACTORY] =
			{ id = FACTORY, where = if mods.Magazine then "Lay" else "Seat", ghost = false, copy = false }
	end
	-- What leaves goes first.
	local leaving: { [string]: boolean } = {}
	local wait = 0
	for key, unit in table.clone(units) do
		local want = wants[key]
		if not want then
			destroy(key)
		elseif unit.where == "Seat" and want.where ~= "Seat" and not fresh then
			send(unit, want.where, wait)
			leaving[unit.slot] = true
			wait += 0.08
		end
	end
	for key, want in wants do
		local unit: Unit = units[key]
		if not unit then
			local pieces, pivot = WeaponParts.fitted(gunId, want.id)
			if #pieces == 0 then
				continue
			end
			local new = make(key, want.id, pieces, pivot)
			units[key] = new
			settle(new, want.copy)
			put(new, want.where)
			dress(new, want.ghost)
			continue
		end
		if fresh then
			put(unit, want.where)
		elseif unit.where ~= want.where then
			send(unit, want.where, if leaving[unit.slot] and want.where == "Seat" then 0.35 else 0)
		end
		if unit.ghost ~= want.ghost then
			dress(unit, want.ghost)
		end
	end

	goal, goalNear = v(0.1, 0, 0), 1
	if slot then
		local mount = AttachmentRigs.Mounts[gunId][slot]
		if mount then
			local spot = at:PointToObjectSpace(lying * mount.at)
			goal, goalNear = goal:Lerp(v(spot.X, 0, spot.Z), 0.5), 0.82
		end
		-- What is held in front of the gun must not be behind a panel.
		local held = if picked then units[picked] else nil
		if held then
			local low, high = bounds(held.pieces, CFrame.new((stops(held))))
			local middle, half = at:PointToObjectSpace(lying.Position).Z, span * goalNear * 0.46
			local first, last = middle + high.Z - half, middle + low.Z + half
			if first <= last then
				goal = v(goal.X, 0, math.clamp(goal.Z, first, last))
			end
		end
	end
	redraw()
end

function BenchGun.clear()
	if root then
		root:Destroy()
	end
	root, gunUid, gunId = nil, nil, ""
	table.clear(body)
	table.clear(units)
	kick = 0
	goal, goalNear, span = v(0.1, 0, 0), 1, 4
end

-- Whether something is still on its way.
function BenchGun.moving(): boolean
	for _, unit in units do
		if #unit.steps > 0 then
			return true
		end
	end
	return dropped < DROP_SECONDS
end

function BenchGun.update(dt: number)
	clock += dt
	glide = math.min(1, glide + dt / GLIDE_SECONDS)
	local share = 1 - math.exp(-7 * dt)
	focus = (focus or goal):Lerp(goal, share)
	near += (goalNear * span - near) * share
	if not root then
		return
	end
	local landed = dropped >= DROP_SECONDS
	dropped += dt
	if not landed and dropped >= DROP_SECONDS then
		Sfx.play("Take", { at = lying.Position, volume = 0.7, pitch = 0.8 })
		kick = 0.6
	end
	kick *= math.exp(-14 * dt)
	for _, unit in units do
		move(unit, dt)
		local flash = unit.flash
		if flash then
			unit.flashed += dt
			local t = math.min(1, unit.flashed / FLASH_SECONDS)
			flash.FillTransparency, flash.OutlineTransparency = 0.45 + 0.55 * t, t
			if t >= 1 then
				flash:Destroy()
				unit.flash = nil
			end
		end
	end
	redraw()
end

function BenchGun.open(from: CFrame)
	opened, glide, focus, near = from, 0, nil, span
end

function BenchGun.close()
	BenchGun.clear()
	opened = nil
end

function BenchGun.camera(): CFrame?
	local at = table_()
	if not at then
		return nil
	end
	-- The player stands where the camera is.
	local character = Players.LocalPlayer.Character
	local limbs: { Instance } = if character then character:GetDescendants() else {}
	for _, limb in limbs do
		if limb:IsA("BasePart") then
			limb.LocalTransparencyModifier = 1
		end
	end
	local screen = workspace.CurrentCamera.ViewportSize
	local tall = 2 * math.tan(math.rad(FOV) / 2)
	local wide = near / FREE -- studs across the whole sheet
	local away = wide / (tall * math.min(screen.X / math.max(1, screen.Y), SHEET))
	-- The gun belongs in the free part of the sheet, which is not the middle of the screen.
	local aim = (focus or goal) + v(-MIDDLE_Y * wide / SHEET / math.sin(PITCH), 0, -MIDDLE_X * wide)
	local view = CFrame.lookAt(at * (aim + v(-math.cos(PITCH), math.sin(PITCH), 0) * away), at * aim)
	local from = opened
	return if from and glide < 1 then from:Lerp(view, smooth(glide)) else view
end

return BenchGun
