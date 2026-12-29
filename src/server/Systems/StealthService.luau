--!strict
-- How loud each player is, and what that brings: noise fills an alert meter, and a full meter calls a rush.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Game = require(Shared.Config.Game)
local Noise = require(Shared.Config.Noise)
local Types = require(Shared.Types)
local NetService = require(script.Parent.Parent.Services.NetService)
local NoiseService = require(script.Parent.NoiseService)
local Runs = require(script.Parent.Runs)

local SEND_EVERY = 0.25

type Track = { noise: number, noiseAt: number, alert: number, calmUntil: number, nextSend: number }

local StealthService = {}

local tracks: { [Runs.Run]: Track } = setmetatable({}, { __mode = "k" }) :: any

local function trackOf(run: Runs.Run): Track
	local track = tracks[run]
	if not track then
		track = { noise = 0, noiseAt = 0, alert = 0, calmUntil = run.startedAt + Noise.RushGrace, nextSend = 0 }
		tracks[run] = track
	end
	return track
end

-- What a noise of this many metres adds to the alert meter.
function StealthService.attention(metres: number): number
	return (math.max(0, metres - Noise.AlertFrom) / Noise.AlertSpan) ^ 1.5
end

-- How many metres away the player can be heard right now.
function StealthService.loudness(run: Runs.Run): number
	local track = trackOf(run)
	return if os.clock() - track.noiseAt <= Noise.Fade then track.noise else 0
end

local function hear(position: Vector3, studs: number)
	local owner: Runs.Run?
	local nearest = Noise.Nearby
	for _, run in Runs.all() do
		if run.spawned and run.open then
			local distance = (run.root.Position - position).Magnitude
			if distance <= nearest then
				owner, nearest = run, distance
			end
		end
	end
	if not owner then
		return
	end
	local metres = studs / Game.StudsPerMeter
	local track = trackOf(owner)
	if metres >= StealthService.loudness(owner) then
		track.noise, track.noiseAt = metres, os.clock()
	end
	track.alert = math.min(1, track.alert + StealthService.attention(metres))
end

-- `rush` sends monsters to the player and says whether any are coming.
function StealthService.step(dt: number, rush: (Runs.Run) -> boolean)
	local now = os.clock()
	for player, run in Runs.all() do
		if not run.spawned or not run.open or run.humanoid.Health <= 0 then
			continue
		end
		local track = trackOf(run)
		local rushed = false
		if track.alert >= 1 and now >= track.calmUntil then
			rushed = rush(run)
			track.calmUntil = now + (if rushed then Noise.RushCooldown else 2) -- nobody around: ask again soon
			track.alert = if rushed then 0 else track.alert
		end
		if rushed or now >= track.nextSend then
			track.nextSend = now + SEND_EVERY
			NetService.send(
				player,
				"StealthSync",
				{ noise = StealthService.loudness(run), alert = track.alert, rush = rushed } :: Types.Stealth
			)
		end
		track.alert = math.max(0, track.alert - Noise.AlertDecay * dt)
	end
end

function StealthService.start()
	NoiseService.listen(hear)
	NetService.on("SetCrouch", function(player, crouch: boolean)
		local run = Runs.get(player)
		if run then
			run.crouch = crouch
			Runs.applySpeed(run)
			local character = run.root.Parent
			if character then
				character:SetAttribute("Crouch", crouch) -- other clients draw the pose from it
			end
		end
	end)
end

return StealthService
