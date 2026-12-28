--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Extraction = require(Shared.Config.Extraction)
local Box = require(Shared.Logic.Box)
local Types = require(Shared.Types)
local Analytics = require(script.Parent.Parent.Services.Analytics)
local BlockLoader = require(script.Parent.BlockLoader)
local RunEnd = require(script.Parent.RunEnd)
local Runs = require(script.Parent.Runs)

local TOLERANCE = 3 -- studs; the root part sits above the ground and jumps

local ExtractionService = {}

local points: { { cframe: CFrame, size: Vector3 } } = {}

function ExtractionService.setup(markers: BlockLoader.Markers): { Types.ExtractionView }
	table.clear(points)
	local spots = table.clone(markers.Extractions or {})
	local views = {}
	local wanted = math.random(Extraction.ActivePerRun.min, Extraction.ActivePerRun.max)
	for id = 1, math.min(#spots, wanted) do
		local part = table.remove(spots, math.random(#spots)) :: BasePart
		points[id] = { cframe = part.CFrame, size = part.Size }
		views[id] = {
			id = id,
			kind = (part:GetAttribute("Kind") or "Truck") :: string,
			position = part.Position,
			size = part.Size,
		}
	end
	return views
end

-- The player has to stay inside for the whole time; leaving starts over.
function ExtractionService.step(run: Runs.Run, dt: number)
	run.extracting = false
	for _, point in points do
		if Box.distance(point.cframe, point.size, run.root.Position) <= TOLERANCE then
			run.extracting = true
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
