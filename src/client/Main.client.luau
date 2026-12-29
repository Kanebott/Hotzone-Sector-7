--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")

local Net = require(ReplicatedStorage.Shared.Net)
local Effects = require("./Controllers/Effects")
local Geiger = require("./Controllers/Geiger")
local Input = require("./Controllers/Input")
local Combat = require("./Controllers/Combat")
local CameraWalls = require("./Controllers/CameraWalls")
local Mutants = require("./Controllers/Mutants")
local WeaponFx = require("./Controllers/WeaponFx")
local Doors = require("./Controllers/Doors")
local Sounds = require("./Controllers/Sounds")
local State = require("./Controllers/State")
local Debrief = require("./UI/Debrief")
local Hideout = require("./UI/Hideout")
local Hud = require("./UI/Hud")
local Inventory = require("./UI/Inventory")
local Loot = require("./UI/Loot")
local NoiseMeter = require("./UI/NoiseMeter")

StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)
StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)
-- Tab opens the bag instead of the player list.
StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)

local function toggleInventory()
	Loot.close()
	Inventory.toggle()
end

-- UI and effects subscribe first, so nothing the server sends is missed.
Geiger.start()
Effects.start()
Combat.start()
CameraWalls.start()
Mutants.start()
WeaponFx.start()
Doors.start()
Sounds.start()
Hud.start(toggleInventory)
NoiseMeter.start()
Loot.start()
Inventory.start()
Hideout.start()
Debrief.start(Hideout.focus)
Input.start({
	toggleInventory = toggleInventory,
	back = function()
		if Inventory.isOpen() then
			Inventory.close()
		elseif Loot.isOpen() then
			Loot.close()
		end
	end,
})
State.start()

RunService.RenderStepped:Connect(function(dt)
	Geiger.update(dt)
	Effects.update(dt)
	Mutants.update(dt)
	Combat.update(dt)
	Doors.update(dt)
	Sounds.update(dt)
	Hud.update(dt)
	Loot.update()
	Hideout.update(dt)
end)

Net.event("ClientReady"):FireServer()
