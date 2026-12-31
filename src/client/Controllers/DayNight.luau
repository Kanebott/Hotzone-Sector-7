--!strict
-- Turns the sector's light with the time of day, on top of what Look took from the map, and adds what the night vision
-- goggles see. The depot is indoors and is left alone.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config.DayNight)
local Logic = require(Shared.Logic.DayNight)
local State = require("./State")
local NightVision = require("./NightVision")

local EVERY = 0.25

local DayNight = {}

local elapsed = EVERY
local air: { [Instance]: any } = setmetatable({}, { __mode = "k" }) :: any -- what the map gave each atmosphere

local function mix(day: any, night: any, t: number): any
	if typeof(day) == "Color3" then
		return (day :: Color3):Lerp(night, t)
	end
	return day + (night - day) * t
end

local function apply()
	local look = ReplicatedStorage:FindFirstChild("LookBlock")
	local inSector = State.scenery == "LookBlock" or State.scenery == nil and State.place == "Sector"
	if not look or not inSector then
		NightVision.set(false)
		return
	end
	-- The training raid is always by day.
	local forced = if workspace:GetAttribute("Training") then "Day" else workspace:GetAttribute("TimeOfDay")
	local clock, dark = Logic.at(workspace:GetServerTimeNow(), forced)
	local seeing = dark >= Config.DarkAt and NightVision.worn()

	Lighting.ClockTime = clock
	for name, night in Config.Night :: any do
		local day = look:GetAttribute(name)
		if day ~= nil then
			(Lighting :: any)[name] = mix(day, night, dark)
		end
	end
	if seeing then
		NightVision.brighten()
	end

	-- A hazy zone tints the air itself (Effects), so it is left to that.
	local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
	if atmosphere and (not State.vitals or State.vitals.zone == "Green") then
		local day = air[atmosphere]
		if not day then
			day = { Color = atmosphere.Color, Decay = atmosphere.Decay, Glare = atmosphere.Glare }
			air[atmosphere] = day
		end
		for name, night in Config.Air :: any do
			(atmosphere :: any)[name] = mix(day[name], night, dark)
		end
	end
	NightVision.set(seeing)
end

function DayNight.update(dt: number)
	elapsed += dt
	if elapsed >= EVERY then
		elapsed = 0
		apply()
	end
end

return DayNight
