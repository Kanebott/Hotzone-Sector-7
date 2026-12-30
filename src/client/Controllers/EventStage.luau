--!strict
-- The event's machine in the depot: its sign, the 26 lamps round its doors and the light in its glass tube. The lamps
-- show each player their own progress, so all of this happens on the client. Every marker is optional.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config.Event)
local Event = require(ReplicatedStorage.Shared.Logic.Event)
local SignFace = require("./SignFace")
local State = require("./State")
local Theme = require("../UI/Theme")

local CLAIMED = Color3.fromRGB(96, 220, 110)
local READY = Color3.fromRGB(255, 176, 40)
local LOCKED = Color3.fromRGB(58, 60, 58)
local GLOW = Color3.fromRGB(120, 255, 190)
local FLASH = 1.6 -- seconds the light takes to calm down after a claim

local EventStage = {}

local lamps: { [number]: BasePart } = {}
local light: PointLight?
local day: TextLabel?
local nextLine: TextLabel?
local flashAt = -math.huge
local wait = 0

-- What the sign says: the day of the event, and when this player can claim again.
function EventStage.lines(now: number): (string, string)
	local progress = State.profile and State.profile.event
	local today = Event.day(now)
	local first = if today
		then `DAY {today} OF {Config.Days}`
		elseif now < Config.Starts then `STARTS IN {Event.duration(Config.Starts - now)}`
		else "EVENT OVER"
	if not progress then
		return first, ""
	end
	local status = Event.status(progress.claimed, progress.lastDay, now)
	if status == "Ready" then
		return first, "YOUR REWARD IS READY"
	elseif status == "Done" then
		return first, "ALL REWARDS CLAIMED"
	elseif status == "Waiting" then
		local at = Event.nextAt(progress.claimed, progress.lastDay, now)
		return first, if at then `NEXT CLAIM IN {Event.duration(at - now)}` else "NO MORE CLAIMS"
	end
	return first, ""
end

local function write()
	if day and nextLine then
		local first, second = EventStage.lines(State.time())
		day.Text, nextLine.Text = first, second
	end
end

local function paint(at: number)
	local progress = State.profile and State.profile.event
	local claimed = if progress then progress.claimed else 0
	local ready = progress ~= nil and Event.status(progress.claimed, progress.lastDay, State.time()) == "Ready"
	local pulse = 0.5 + 0.5 * math.sin(at * 4)
	for number, lamp in lamps do
		lamp.Color = if number <= claimed
			then CLAIMED
			elseif ready and number == claimed + 1 then LOCKED:Lerp(READY, 0.35 + 0.65 * pulse)
			else LOCKED
	end
end

function EventStage.build(markers: (kind: string) -> { Instance })
	for _, part in markers("EventDoors") do
		local number = tonumber(part.Name)
		if number and part:IsA("BasePart") then
			part.Material = Enum.Material.Neon
			part.Color = LOCKED
			part.Transparency = 0
			lamps[number] = part
		end
	end
	local core = markers("EventCore")[1]
	if core then
		local made = Instance.new("PointLight")
		made.Color = GLOW
		made.Range = 14
		made.Brightness = 1
		made.Parent = core
		light = made
	end
	local sign = markers("EventSign")[1]
	if sign then
		local gui = SignFace.surface(sign)
		SignFace.text(gui, 0.04, 0.38, Theme.Title, READY).Text = Config.Name
		day = SignFace.text(gui, 0.46, 0.28, Theme.Bold, Theme.Text)
		nextLine = SignFace.text(gui, 0.76, 0.2, Theme.Body, Theme.Muted)
		write()
	end
end

function EventStage.update(dt: number)
	local at = os.clock()
	wait += dt
	if wait >= 0.25 then
		wait = 0
		write()
	end
	paint(at)
	if light then
		local flash = math.max(0, 1 - (at - flashAt) / FLASH)
		light.Brightness = 1.2 + 0.5 * math.sin(at * 1.7) + 8 * flash * flash
		light.Range = 14 + 14 * flash
	end
end

function EventStage.start()
	State.changed("eventClaim", function()
		flashAt = os.clock()
	end)
end

return EventStage
