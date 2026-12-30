--!strict
-- What the player chose in the settings screen. Kept until the player leaves the game.
local Lighting = game:GetService("Lighting")
local SoundService = game:GetService("SoundService")
local UserInputService = game:GetService("UserInputService")

local State = require("./State")

local Settings = {
	fov = 70,
	sensitivity = 1,
	brightness = 1, -- 0.5 .. 1.5
	shadows = true,
	autoSort = true,
	volume = 1, -- 0..1
	geiger = 1, -- 0..1
}

local slower = 1 -- share of the mouse speed that is left while zoomed in

local groups: { [string]: SoundGroup } = {}

local APPLY: { [string]: (value: any) -> () } = {
	volume = function(value)
		if groups.master then
			groups.master.Volume = value
		end
	end,
	geiger = function(value)
		if groups.geiger then
			groups.geiger.Volume = value
		end
	end,
	sensitivity = function(value)
		UserInputService.MouseDeltaSensitivity = value * slower
	end,
	brightness = function(value)
		Lighting.ExposureCompensation = (value - 1) * 1.6
	end,
	shadows = function(value)
		Lighting.GlobalShadows = value
	end,
}

local DEFAULTS = table.clone(Settings)

function Settings.set(key: string, value: any)
	(Settings :: any)[key] = value
	local apply = APPLY[key]
	if apply then
		apply(value)
	end
	State.set("settings", key)
end

function Settings.steady(share: number)
	if math.abs(share - slower) > 1e-3 then
		slower = share
		UserInputService.MouseDeltaSensitivity = Settings.sensitivity * share
	end
end

function Settings.reset()
	for key, value in DEFAULTS :: { [string]: any } do
		if type(value) ~= "function" then
			Settings.set(key, value)
		end
	end
end

-- Sorts every sound of the game into a group, so the two volume sliders reach it.
function Settings.start()
	local function group(name: string, parent: Instance): SoundGroup
		local made = Instance.new("SoundGroup")
		made.Name = name
		made.Volume = 1
		made.Parent = parent
		return made
	end
	groups.master = group("HotzoneMaster", SoundService)
	groups.geiger = group("HotzoneGeiger", groups.master)
	local function sort(object: Instance)
		if object:IsA("Sound") and not object.SoundGroup then
			object.SoundGroup = if object.Name == "GeigerClick" then groups.geiger else groups.master
		end
	end
	for _, root in { SoundService :: Instance, workspace } do
		root.DescendantAdded:Connect(sort)
		for _, object in root:GetDescendants() do
			sort(object)
		end
	end
end

return Settings
