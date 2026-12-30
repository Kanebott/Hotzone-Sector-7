--!strict
-- Rad zones of the current run, exposure per player, the Geiger needle and pings.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Zones = require(Shared.Config.Zones)
local Noise = require(Shared.Config.Noise)
local Radiation = require(Shared.Logic.Radiation)
local Inventory = require(Shared.Logic.Inventory)
local Box = require(Shared.Logic.Box)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local BlockLoader = require(script.Parent.BlockLoader)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

local RANGE = Zones.GeigerRange * Game.StudsPerMeter
local PING_RANGE = Zones.PingRange * Game.StudsPerMeter

local RadiationService = {}

local zones: { Types.PingZone } = {}
local redShare = 0
local areas: { Types.MapArea } = {} -- every zone marker with its name, for the map

function RadiationService.setup(markers: BlockLoader.Markers)
	table.clear(zones)
	table.clear(areas)
	local parts: { Instance } = markers.RadZones or {}
	local biases: { string | false } = {}
	for index, part in parts do
		biases[index] = (part:GetAttribute("Bias") or false) :: any
	end
	local reds = 0
	for index, level in Radiation.layout(biases, math.random) do
		local part = parts[index] :: BasePart
		level = (part:GetAttribute("Level") or level) :: any -- fixed in the training run
		reds += if level == "Red" then 1 else 0
		local name: string = part.Name
		table.insert(areas, { name = name, cframe = part.CFrame, size = part.Size, level = level :: any })
		-- Green zones equal the open street, so they need no entry.
		if level ~= "Green" then
			local zone: Types.PingZone = { cframe = part.CFrame, size = part.Size, level = level :: Zones.Level }
			table.insert(zones, zone)
		end
	end
	redShare = reds / math.max(1, #parts)
end

function RadiationService.areas(): { Types.MapArea }
	return areas
end

-- How much of the block is red in this run, 0..1.
function RadiationService.redShare(): number
	return redShare
end

function RadiationService.levelAt(position: Vector3): Zones.Level
	local level: Zones.Level = "Green"
	for _, zone in zones do
		if Box.distance(zone.cframe, zone.size, position) < 0.01 then
			level = Radiation.higher(level, zone.level)
		end
	end
	return level
end

function RadiationService.step(run: Runs.Run, dt: number)
	local position = run.root.Position
	run.zone = RadiationService.levelAt(position)
	run.heat = 0
	run.needle = nil
	for _, zone in zones do
		local closest = Box.closest(zone.cframe, zone.size, position)
		local distance = (closest - position).Magnitude
		local heat = Radiation.heatAt(zone.level, distance, RANGE)
		if heat > run.heat then
			run.heat = heat
			-- Inside a zone the needle points to its centre.
			local offset = (if distance < 0.01 then zone.cframe.Position else closest) - position
			local flat = Vector3.new(offset.X, 0, offset.Z)
			run.needle = if flat.Magnitude > 0.1 then flat.Unit else nil
		end
	end

	local mask = Inventory.ofCategory(run.items, "mask")
	local rad, filter = Radiation.step(
		run.rad,
		run.zone,
		run.extraRad,
		Runs.protection(run, "mask"),
		if mask then mask.dur else nil,
		dt
	)
	run.rad = rad
	if mask then
		mask.dur = filter
	end
	if rad >= Zones.LethalAt then
		Runs.damage(run, Zones.LethalDrain * dt, "Radiation")
	end
end

function RadiationService.start()
	NetService.on("PingGeiger", function(player)
		local run = Runs.get(player)
		if not run then
			return false, "NotReady"
		end
		local now = os.clock()
		if now < (run.cooldowns.ping or 0) then
			return false, "Cooldown"
		end
		run.cooldowns.ping = now + Zones.PingCooldown
		local found = {}
		for _, zone in zones do
			if Box.distance(zone.cframe, zone.size, run.root.Position) <= PING_RANGE then
				table.insert(found, zone)
			end
		end
		NoiseService.emit(run.root.Position, Noise.Ping)
		Analytics.onboarding(player, "first_rad_ping")
		NetService.send(player, "GeigerPing", found)
		return true
	end)
end

return RadiationService
