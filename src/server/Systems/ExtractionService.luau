--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Extraction = require(Shared.Config.Extraction)
local Noise = require(Shared.Config.Noise)
local Box = require(Shared.Logic.Box)
local Types = require(Shared.Types)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local BlockLoader = require(script.Parent.BlockLoader)
local RunEnd = require(script.Parent.RunEnd)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

local TOLERANCE = 3 -- studs; the root part sits above the ground and jumps

local ExtractionService = {}

type Point = { cframe: CFrame, size: Vector3, flare: ParticleEmitter, usedUntil: number, nextNoise: number }

local points: { Point } = {}

-- Red signal smoke while someone extracts, so everybody can see it.
local function flare(marker: BasePart): ParticleEmitter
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
	smoke.Parent = marker
	return smoke
end

function ExtractionService.setup(markers: BlockLoader.Markers): { Types.ExtractionView }
	table.clear(points)
	local spots = table.clone(markers.Extractions or {})
	local views = {}
	local wanted = math.random(Extraction.ActivePerRun.min, Extraction.ActivePerRun.max)
	for id = 1, math.min(#spots, wanted) do
		local part = table.remove(spots, math.random(#spots)) :: BasePart
		points[id] = { cframe = part.CFrame, size = part.Size, flare = flare(part), usedUntil = 0, nextNoise = 0 }
		views[id] = {
			id = id,
			kind = (part:GetAttribute("Kind") or "Truck") :: string,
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

-- Once per tick, after all players.
function ExtractionService.signal()
	local now = os.clock()
	for _, point in points do
		local used = now < point.usedUntil
		if point.flare.Enabled ~= used then
			point.flare.Enabled = used
		end
		if used and now >= point.nextNoise then
			point.nextNoise = now + Noise.ExtractionEvery
			NoiseService.emit(point.cframe.Position, Noise.Extraction)
		end
	end
end

-- The player has to stay inside for the whole time; leaving starts over.
function ExtractionService.step(run: Runs.Run, dt: number)
	run.extracting = false
	for _, point in points do
		if Box.distance(point.cframe, point.size, run.root.Position) <= TOLERANCE then
			run.extracting = true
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
	if run.extract >= Extraction.HoldSeconds then
		RunEnd.finish(run, "Extracted")
	end
end

return ExtractionService
