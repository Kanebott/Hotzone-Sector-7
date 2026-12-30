--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Extraction = require(Shared.Config.Extraction)
local Tutorial = require(Shared.Config.Tutorial)
local Box = require(Shared.Logic.Box)
local MapIntel = require(Shared.Logic.MapIntel)
local Types = require(Shared.Types)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local NetService = require(script.Parent.Parent.Services.NetService)
local BlockLoader = require(script.Parent.BlockLoader)
local RunEnd = require(script.Parent.RunEnd)
local Runs = require(script.Parent.Runs)

local GREEN = Color3.fromRGB(70, 220, 110)
local TOLERANCE = 3 -- studs; the root part sits above the ground and jumps

local ExtractionService = {}

type Point = { cframe: CFrame, size: Vector3, area: Vector3, flare: ParticleEmitter, usedUntil: number, nextAlarm: number }

local points: { Point } = {}

-- Red signal smoke while someone extracts, so everybody can see it.
-- One column from the middle of the floor; from the marker itself it would thin out over the whole landing pad.
local function flare(marker: BasePart): ParticleEmitter
	local source = Instance.new("Attachment")
	source.Name = "ExitFlare"
	source.Position = Vector3.new(0, -marker.Size.Y / 2, 0)
	source.Parent = marker
	local smoke = Instance.new("ParticleEmitter")
	smoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
	smoke.Color = ColorSequence.new(Color3.fromRGB(255, 70, 40), Color3.fromRGB(90, 30, 26))
	smoke.Size = NumberSequence.new(2, 14)
	smoke.Transparency = NumberSequence.new(0.3, 1)
	smoke.Lifetime = NumberRange.new(4, 6)
	smoke.Speed = NumberRange.new(10, 14)
	smoke.SpreadAngle = Vector2.new(8, 8)
	smoke.RotSpeed = NumberRange.new(-20, 20)
	smoke.Rate = 14
	smoke.Enabled = false
	smoke.Parent = source
	return smoke
end

-- Green while nobody uses it: a light at the exit, and a thin column of smoke where it is not under a ceiling.
local function signal(marker: BasePart)
	local light = Instance.new("PointLight")
	light.Name = "ExitLight"
	light.Color = GREEN
	light.Range = 26
	light.Brightness = 1.4
	light.Parent = marker
	if not MapIntel.isUnder(marker.Position) then
		local smoke = flare(marker)
		smoke.Name = "ExitSmoke"
		smoke.Color = ColorSequence.new(GREEN, Color3.fromRGB(30, 80, 48))
		smoke.Size = NumberSequence.new(1.5, 8)
		smoke.Rate = 6
		smoke.Enabled = true
	end
end

function ExtractionService.setup(markers: BlockLoader.Markers): { Types.ExtractionView }
	table.clear(points)
	local spots = table.clone(markers.Extractions or {})
	local views = {}
	local wanted = math.random(Extraction.ActivePerRun.min, Extraction.ActivePerRun.max)
	for id = 1, math.min(#spots, wanted) do
		local part = table.remove(spots, math.random(#spots)) :: BasePart
		local kind = (part:GetAttribute("Kind") or "Truck") :: string
		local reach = (Extraction.Reach[kind] or 0) * 2
		points[id] = { cframe = part.CFrame, size = part.Size, area = part.Size + Vector3.new(reach, 0, reach), flare = flare(part), usedUntil = 0, nextAlarm = 0 }
		signal(part)
		views[id] = {
			id = id,
			kind = kind,
			position = part.Position,
			size = part.Size,
		}
	end
	return views
end

-- True within the truce range around an active extraction point.
function ExtractionService.isNear(position: Vector3, studs: number): boolean
	for _, point in points do
		if Box.distance(point.cframe, point.size, position) <= studs then
			return true
		end
	end
	return false
end

-- Once per tick, after all players. An exit in use sounds an alarm for everybody else in the block. It does not go through
-- NoiseService, so mutants cannot hear it and it does not fill the alert meter of the player who is leaving.
function ExtractionService.signal()
	local now = os.clock()
	for id, point in points do
		local used = now < point.usedUntil
		if point.flare.Enabled ~= used then
			point.flare.Enabled = used
		end
		if used and now >= point.nextAlarm then
			point.nextAlarm = now + Extraction.AlarmEvery
			for player, run in Runs.all() do
				if run.spawned and run.open and run.exit ~= id then
					NetService.send(player, "ExtractionAlarm", id)
				end
			end
		end
	end
end

-- How long a player has to stay at an exit.
function ExtractionService.seconds(run: Runs.Run): number
	return if run.training then Tutorial.HoldSeconds else Extraction.HoldSeconds
end

-- The player has to stay inside for the whole time; leaving starts over.
function ExtractionService.step(run: Runs.Run, dt: number)
	run.extracting = false
	run.exit = nil
	for id, point in if run.training == "Steps" then {} else points do -- training: not before the guide says so
		if Box.distance(point.cframe, point.area, run.root.Position) <= TOLERANCE then
			run.extracting = true
			run.exit = id
			point.usedUntil = os.clock() + 1
			break
		end
	end
	if not run.extracting then
		run.extract = 0
		return
	end
	run.extract += dt
	Analytics.onboarding(run.player, "first_extraction_attempt")
	if run.extract >= ExtractionService.seconds(run) then
		RunEnd.finish(run, "Extracted")
	end
end

return ExtractionService
