--!strict
-- The players who are inside the block right now, and what each of them carries.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Zones = require(Shared.Config.Zones)
local Items = require(Shared.Config.Items)
local Inventory = require(Shared.Logic.Inventory)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)

type Stack = Types.Stack

export type Channel = {
	endsAt: number,
	check: () -> boolean,
	done: () -> (),
}
export type Run = {
	player: Player,
	startedAt: number,
	open: boolean, -- false once the run was settled, exactly once, by RunEnd
	spawned: boolean,
	baseKg: number,
	items: { Stack },
	nextUid: () -> number,
	pouchUid: number?,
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
	sprint: boolean,
	channel: Channel?,
	viewing: number?, -- container id
	cooldowns: { [string]: number },
	lastHit: { cause: string, at: number }?,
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
	local speed = if run.sprint and not overweight then Game.SprintSpeed else Game.WalkSpeed
	if overweight then
		speed *= Game.OverweightSpeed
	end
	if run.rad >= Zones.SickAt then
		speed *= Zones.SickSpeed
	end
	if run.humanoid.WalkSpeed ~= speed then
		run.humanoid.WalkSpeed = speed
	end
end

function Runs.sync(run: Run)
	local view: Types.RunView = {
		items = run.items,
		weight = Inventory.weight(run.items),
		capacity = Inventory.capacity(run.items, run.baseKg),
		pouchUid = run.pouchUid,
		bolts = run.bolts,
	}
	NetService.send(run.player, "RunSync", view)
end

function Runs.damage(run: Run, amount: number, cause: string)
	run.lastHit = { cause = cause, at = os.clock() }
	run.humanoid:TakeDamage(amount)
end

function Runs.protection(run: Run, category: string): number
	local worn = Inventory.ofCategory(run.items, category)
	return if worn then Items[worn.id].protection or 0 else 0
end

-- One timed action at a time: opening a container or using an item. It stops when `check` fails.
function Runs.startChannel(run: Run, kind: "open" | "use", label: string, seconds: number, check: () -> boolean, done: () -> ())
	run.channel = { endsAt = os.clock() + seconds, check = check, done = done }
	NetService.send(run.player, "ChannelSync", { kind = kind, label = label, seconds = seconds } :: Types.ChannelView)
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
	NetService.send(run.player, "ChannelSync", nil)
	if ok then
		channel.done()
	end
end

return Runs
