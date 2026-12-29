--!strict
-- Geiger clicks: random (Poisson) intervals whose rate follows vitals.heat.
local SoundService = game:GetService("SoundService")

local Sfx = require("./Sfx")
local State = require("./State")

local QUIET_RATE = 1
local HOT_RATE = 25
local POOL = 8
local MAX_PER_FRAME = 3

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
		sound.Volume = 0.35
		sound.Parent = SoundService
		table.insert(pool, sound)
	end
end

function Geiger.update(dt: number)
	local vitals = State.vitals
	if not vitals or not State.run then
		return
	end
	progress += (QUIET_RATE + (HOT_RATE - QUIET_RATE) * math.clamp(vitals.heat, 0, 1)) * dt
	local played = 0
	while progress >= threshold and played < MAX_PER_FRAME do
		progress -= threshold
		threshold = -math.log(1 - random:NextNumber())
		played += 1
		if not Sfx.play("Geiger", { volume = 0.8 }) then
			index = index % POOL + 1
			pool[index].PlaybackSpeed = random:NextNumber(0.85, 1.15)
			pool[index]:Play()
		end
	end
	progress = math.min(progress, threshold)
end

return Geiger
