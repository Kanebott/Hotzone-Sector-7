--!strict
-- Characters are moved by the client, so an exploiter could teleport to the exit. Each player has a distance budget
-- that refills at a generous running speed; whoever overspends it is put back. The buffer absorbs lag spikes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Game = require(ReplicatedStorage.Shared.Config.Game)
local Noise = require(ReplicatedStorage.Shared.Config.Noise)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

local SPEED = Game.SprintSpeed * Game.SpeedTolerance
local BUFFER_SECONDS = 2

type Track = { cframe: CFrame, budget: number }

local MovementGuard = {}

local tracks: { [Runs.Run]: Track } = setmetatable({}, { __mode = "k" }) :: any

function MovementGuard.step(run: Runs.Run, dt: number)
	if run.free then
		tracks[run] = nil
		return
	end
	local cframe = run.root.CFrame
	local track = tracks[run]
	if not track then
		tracks[run] = { cframe = cframe, budget = SPEED * BUFFER_SECONDS }
		return
	end
	local moved = cframe.Position - track.cframe.Position
	track.budget = math.min(SPEED * BUFFER_SECONDS, track.budget + SPEED * dt)
	local distance = Vector3.new(moved.X, 0, moved.Z).Magnitude
	if distance > track.budget then
		run.root.CFrame = track.cframe
		return
	end
	track.budget -= distance
	-- Footsteps: how far they carry depends on how fast the player really moves.
	local speed = distance / dt
	if speed > 1.5 and os.clock() >= run.nextStep then
		run.nextStep = os.clock() + Noise.StepEvery
		NoiseService.emit(cframe.Position, if speed <= Game.CrouchSpeed * 1.3
			then Noise.Sneak
			elseif speed > Game.WalkSpeed * 1.15 then Noise.Sprint
			else Noise.Walk)
	end
	track.cframe = cframe
end

-- After the server itself moved somebody.
function MovementGuard.reset(run: Runs.Run)
	tracks[run] = nil
end

return MovementGuard
