--!strict
-- Invisible hazards. They hurt whoever walks in; a thrown bolt discharges them for a moment,
-- and only then can the artifact inside be taken.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Anomalies = require(Shared.Config.Anomalies)
local Blocks = require(Shared.Config.Blocks)
local Danger = require(Shared.Config.Danger)
local Noise = require(Shared.Config.Noise)
local Loot = require(Shared.Logic.Loot)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local BlockLoader = require(script.Parent.BlockLoader)
local LootService = require(script.Parent.LootService)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

type Anomaly = {
	id: number,
	type: string,
	config: Anomalies.Anomaly,
	position: Vector3,
	radius: number,
	safeUntil: number,
	artifact: LootService.Container?,
	nextHit: { [Player]: number },
}

local AnomalyService = {}

local anomalies: { Anomaly } = {}

local function showArtifact(anomaly: Anomaly, visible: boolean)
	local artifact = anomaly.artifact
	if artifact and artifact.part.Parent then
		artifact.part.Transparency = if visible then 0 else 1
		artifact.prompt.Enabled = visible
	end
end

function AnomalyService.setup(markers: BlockLoader.Markers)
	table.clear(anomalies)
	local spots = table.clone(markers.Anomalies or {})
	local names = {}
	for name in Anomalies.Types do
		table.insert(names, name)
	end
	for id = 1, math.min(#spots, math.random(Anomalies.PerRun.min, Anomalies.PerRun.max)) do
		local spot = table.remove(spots, math.random(#spots)) :: BasePart
		local type = (spot:GetAttribute("Type") or names[math.random(#names)]) :: string
		local config = Anomalies.Types[type]
		if config then
			local anomaly: Anomaly = {
				id = id,
				type = type,
				config = config,
				position = spot.Position,
				radius = (spot:GetAttribute("Radius") or Anomalies.DefaultRadius) :: number,
				safeUntil = 0,
				artifact = nil,
				nextHit = {},
			}
			if spot:GetAttribute("Artifact") ~= false and math.random() < Danger.Levels[Blocks.dangerOf(spot)].artifact then
				anomaly.artifact =
					LootService.spawn("Artifact", spot.Position, { { uid = 0, id = Loot.artifact(math.random), n = 1 } })
				showArtifact(anomaly, false)
			end
			table.insert(anomalies, anomaly)
		end
	end
end

local function view(anomaly: Anomaly, seconds: number, triggered: boolean): Types.AnomalyView
	return {
		id = anomaly.id,
		type = anomaly.type,
		position = anomaly.position,
		radius = anomaly.radius,
		seconds = seconds,
		triggered = triggered,
	}
end

function AnomalyService.step(run: Runs.Run)
	local now = os.clock()
	run.extraRad = 0
	run.pull = nil
	for _, anomaly in anomalies do
		local offset = anomaly.position - run.root.Position
		if now < anomaly.safeUntil or offset.Magnitude > anomaly.radius then
			continue
		end
		local config = anomaly.config
		run.extraRad += config.rad or 0
		if config.pull and offset.Magnitude > 1 then
			run.pull = offset.Unit * config.pull
		end
		if now >= (anomaly.nextHit[run.player] or 0) then
			anomaly.nextHit[run.player] = now + config.every
			local blocked = Runs.protection(run, if config.maskBlocks then "mask" else "armor")
			Runs.damage(run, config.damage * (1 - blocked), "Anomaly")
			NetService.send(run.player, "AnomalySync", view(anomaly, config.every + 0.5, false))
		end
	end
end

local function distanceToSegment(point: Vector3, from: Vector3, to: Vector3): number
	local line = to - from
	local length = line.Magnitude
	if length < 0.01 then
		return (point - from).Magnitude
	end
	local along = math.clamp((point - from):Dot(line) / (length * length), 0, 1)
	return (point - (from + line * along)).Magnitude
end

function AnomalyService.throwBolt(run: Runs.Run, aim: Vector3)
	local from = run.root.Position + Vector3.new(0, 1.5, 0)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { run.root.Parent :: Instance }
	local reach = aim.Unit * Game.BoltRange
	local hit = workspace:Raycast(from, reach, params)
	local to = if hit then hit.Position else from + reach
	NoiseService.emit(to, Noise.Bolt) -- where it lands, so a bolt also distracts mutants
	for _, anomaly in anomalies do
		if distanceToSegment(anomaly.position, from, to) <= anomaly.radius then
			anomaly.safeUntil = os.clock() + Anomalies.TriggeredSeconds
			NetService.sendAll("AnomalySync", view(anomaly, Anomalies.TriggeredSeconds, true))
			showArtifact(anomaly, true)
			task.delay(Anomalies.TriggeredSeconds, function()
				if os.clock() >= anomaly.safeUntil - 0.05 then
					showArtifact(anomaly, false)
				end
			end)
		end
	end
end

-- Some anomaly is discharged right now.
function AnomalyService.isTriggered(): boolean
	for _, anomaly in anomalies do
		if os.clock() < anomaly.safeUntil then
			return true
		end
	end
	return false
end

function AnomalyService.start()
	NetService.on("ThrowBolt", function(player, aim: Vector3)
		local run = Runs.get(player)
		if not run then
			return false, "NotReady"
		end
		if run.bolts <= 0 then
			return false, "NoBolts"
		end
		run.bolts -= 1
		AnomalyService.throwBolt(run, aim)
		Runs.sync(run)
		return true
	end)
end

return AnomalyService
