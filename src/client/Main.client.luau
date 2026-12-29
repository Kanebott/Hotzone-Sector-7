--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")

local Net = require(ReplicatedStorage.Shared.Net)
local Effects = require("./Controllers/Effects")
local Geiger = require("./Controllers/Geiger")
local Input = require("./Controllers/Input")
local Combat = require("./Controllers/Combat")
local Depot = require("./Controllers/Depot")
local Look = require("./Controllers/Look")
local Mates = require("./Controllers/Mates")
local CameraWalls = require("./Controllers/CameraWalls")
local Mutants = require("./Controllers/Mutants")
local WeaponFx = require("./Controllers/WeaponFx")
local Doors = require("./Controllers/Doors")
local Sounds = require("./Controllers/Sounds")
local State = require("./Controllers/State")
local Components = require("./UI/Components")
local Debrief = require("./UI/Debrief")
local Hideout = require("./UI/Hideout")
local Hud = require("./UI/Hud")
local Inventory = require("./UI/Inventory")
local LobbyHud = require("./UI/LobbyHud")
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
Look.start()
Depot.start(Hideout.open)
Hideout.start(LobbyHud.refresh)
LobbyHud.start(Hideout.open, Hideout.isOpen, Hideout.close)
Debrief.start(function()
	-- On a run server the way back is a journey; elsewhere the player is already in the depot.
	if workspace:GetAttribute("Role") == "Run" then
		Net.event("ReturnToLobby"):FireServer()
	end
end)
Net.event("Notice").OnClientEvent:Connect(Components.refuse)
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
	Depot.update(dt)
	LobbyHud.update(dt)
	Mates.update(dt)
end)

Net.event("ClientReady"):FireServer()
