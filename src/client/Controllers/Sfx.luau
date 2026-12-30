--!strict
-- Plays the game's own sounds. Many short sounds share one uploaded file, so a sound is a start and a length in it.
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Game = require(ReplicatedStorage.Shared.Config.Game)
local Config = require(ReplicatedStorage.Shared.Config.Sfx)
local Regions = require(ReplicatedStorage.Shared.Config.SfxRegions)

export type Options = {
	at: any, -- Instance | Vector3 | nil: a part, an attachment or a point; nil = inside the listener's head
	metres: number?, -- how far the action carries, as in Config/Noise: sets volume and range
	near: number?, -- studs around it without any fading
	volume: number?, -- on top of that
	pitch: number?,
	fresh: boolean?, -- heard without a mask: open and close instead of muffled
	pool: string?, -- a name of its own for the Sound, so Settings can put it in another volume group
}
export type Playing = { stop: () -> () }

local NEAR = 5 -- studs without any fading
local FAR_AWAY = 160 -- studs; from here on loud noises lose their treble
local FADE_SECONDS = 0.12
local FRESH_LOW, FRESH_MID, FRESH_HIGH = -7, 1, 9 -- dB, on a masked sound that has no fresh recording yet

local Sfx = {}

local random = Random.new()
local pools: { [string]: { Sound } } = {}
local lastTake: { [string]: number } = {}
local holder: Folder?
local points: Part?

function Sfx.ready(sheet: string): boolean
	return Config.Ids[sheet] ~= 0
end

function Sfx.id(sheet: string): string
	return `rbxassetid://{Config.Ids[sheet]}`
end

function Sfx.loudness(metres: number): number
	return math.sqrt(math.clamp(metres / Config.LoudestMetres, 0, 1))
end

local function home(): Folder
	if holder then
		return holder
	end
	local folder = Instance.new("Folder")
	folder.Name = "HotzoneSfx"
	folder.Parent = SoundService
	holder = folder
	return folder
end

local function pointHolder(): Part
	if points then
		return points
	end
	local part = Instance.new("Part")
	part.Name = "HotzoneSfxPoints"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Transparency = 1
	part.Size = Vector3.one
	part.CFrame = CFrame.new()
	part.Parent = workspace
	points = part
	return part
end

local function pointAt(position: Vector3): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Position = position -- the part stands at the origin
	attachment.Parent = pointHolder()
	return attachment
end

local function take(sheet: string, name: string): Sound
	local pool = pools[name] or {}
	pools[name] = pool
	local free = table.remove(pool)
	if free then
		return free
	end
	local sound = Instance.new("Sound")
	sound.Name = name
	sound.SoundId = Sfx.id(sheet)
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = NEAR
	local eq = Instance.new("EqualizerSoundEffect")
	eq.Name = "Distance"
	eq.LowGain = 0
	eq.MidGain = 0
	eq.HighGain = 0
	eq.Parent = sound
	return sound
end

-- Never the same take twice in a row.
local function pick(name: string, count: number): number
	local take = random:NextInteger(1, count)
	if count > 1 and take == lastTake[name] then
		take = take % count + 1
	end
	lastTake[name] = take
	return take
end

function Sfx.seconds(name: string): number
	return Regions[name].takes[1][2]
end

function Sfx.play(name: string, options: Options?): Playing?
	local o: Options = options or {}
	local brighter = false
	if o.fresh then
		local open = Regions[name .. "Fresh"]
		if open and Sfx.ready(open.sheet) then
			name ..= "Fresh"
		else
			brighter = true
		end
	end
	local region = Regions[name]
	if not region or not Sfx.ready(region.sheet) then
		return nil
	end
	local start = region.takes[pick(name, #region.takes)]
	local speed = (o.pitch or 1) * random:NextNumber(0.95, 1.05)
	local at = o.at
	local attachment = if typeof(at) == "Vector3" then pointAt(at :: Vector3) else nil

	local pool = o.pool or region.sheet
	local sound = take(region.sheet, pool)
	local volume = (o.volume or 1) * (if o.metres then Sfx.loudness(o.metres) else 1)
	sound.Volume = volume
	sound.PlaybackSpeed = speed
	sound.RollOffMinDistance = o.near or NEAR
	sound.RollOffMaxDistance = (o.metres or Config.LoudestMetres) * Game.StudsPerMeter * Config.HeardFactor
	sound.Parent = attachment or (at :: Instance?) or home()

	local eq = sound:FindFirstChild("Distance") :: EqualizerSoundEffect
	local where = if typeof(at) == "Vector3"
		then at :: Vector3
		elseif at and (at :: Instance):IsA("Attachment") then (at :: Attachment).WorldPosition
		elseif at and (at :: Instance):IsA("BasePart") then (at :: BasePart).Position
		else nil
	local distance = if where then (where - workspace.CurrentCamera.CFrame.Position).Magnitude else 0
	eq.LowGain = if brighter then FRESH_LOW else 0
	eq.MidGain = if brighter then FRESH_MID else 0
	eq.HighGain = (if brighter then FRESH_HIGH else 0) - 30 * math.clamp((distance - FAR_AWAY) / 400, 0, 1)

	sound.TimePosition = start[1]
	sound:Play()

	local done = false
	local function finish()
		if done then
			return
		end
		done = true
		sound:Stop()
		if sound.Parent then
			sound.Parent = home()
			table.insert(pools[pool], sound)
		end -- otherwise it was destroyed with the character it was on
		if attachment then
			attachment:Destroy()
		end
	end
	task.delay(start[2] / speed + 0.05, finish) -- lands in the silence behind the sound
	return {
		stop = function()
			if done then
				return
			end
			for step = 1, 4 do
				task.delay(FADE_SECONDS * step / 4, function()
					if not done then
						sound.Volume = volume * (1 - step / 4)
						if step == 4 then
							finish()
						end
					end
				end)
			end
		end,
	}
end

function Sfx.start()
	task.spawn(function()
		local list: { Instance } = {}
		for sheet, id in Config.Ids do
			if id ~= 0 and sheet ~= "Wind" then
				local sound = take(sheet, sheet)
				sound.Parent = home()
				table.insert(pools[sheet], sound)
				table.insert(list, sound)
			end
		end
		ContentProvider:PreloadAsync(list)
	end)
end

return Sfx
