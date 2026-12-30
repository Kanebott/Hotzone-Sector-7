--!strict
-- Geiger clicks: random (Poisson) intervals. The zone the player stands in sets how often and how loud (Config/Zones).
-- Only during a run: the lobby has no radiation.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Zones = require(ReplicatedStorage.Shared.Config.Zones)
local Sfx = require("./Sfx")
local State = require("./State")

local POOL = 8
local MAX_PER_FRAME = 3
local BUILT_IN = 0.45 -- the built-in click is louder than the own one

local Geiger = {}

local random = Random.new()
local pool: { Sound } = {}
local index = 0
local progress = 0
local threshold = 1

function Geiger.start()
	for _ = 1, POOL do
		local sound = Instance.new("Sound")
		sound.Name = "GeigerClick"
		sound.SoundId = "rbxasset://sounds/clickfast.wav"
		sound.Parent = SoundService
		table.insert(pool, sound)
	end
end

function Geiger.update(dt: number)
	local vitals = State.vitals
	if not State.run or not vitals then
		progress = 0
		return
	end
	local clicks = Zones.Levels[vitals.zone].clicks
	progress += clicks.rate * dt
	local played = 0
	while progress >= threshold and played < MAX_PER_FRAME do
		progress -= threshold
		threshold = -math.log(1 - random:NextNumber())
		played += 1
		if not Sfx.play("Geiger", { volume = clicks.volume, pool = "GeigerClick" }) then
			index = index % POOL + 1
			pool[index].Volume = clicks.volume * BUILT_IN
			pool[index].PlaybackSpeed = random:NextNumber(0.85, 1.15)
			pool[index]:Play()
		end
	end
	progress = math.min(progress, threshold)
end

return Geiger
