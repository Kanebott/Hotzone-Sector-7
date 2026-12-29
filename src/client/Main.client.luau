--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")

local Net = require(ReplicatedStorage.Shared.Net)
local Effects = require("./Controllers/Effects")
local Geiger = require("./Controllers/Geiger")
local Input = require("./Controllers/Input")
local BodyCheck = require("./Controllers/BodyCheck")
local Combat = require("./Controllers/Combat")
local Depot = require("./Controllers/Depot")
local Look = require("./Controllers/Look")
local Mates = require("./Controllers/Mates")
local FirstPerson = require("./Controllers/FirstPerson")
local Movement = require("./Controllers/Movement")
local Mutants = require("./Controllers/Mutants")
local Viewmodel = require("./Controllers/Viewmodel")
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
local Workbench = require("./UI/Workbench")
local Sights = require("./UI/Sights")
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
Movement.start()
FirstPerson.start()
Viewmodel.start()
Mutants.start()
WeaponFx.start()
Doors.start()
BodyCheck.start()
Sounds.start()
Hud.start(toggleInventory)
NoiseMeter.start()
Sights.start()
Loot.start()
Inventory.start()
Look.start()
-- One window at a time.
local function openMenu(tab: string, gate: number?)
	Workbench.close()
	Hideout.open(tab, gate)
end
Depot.start(openMenu, function()
	Hideout.close()
	Workbench.open()
end)
Hideout.start(LobbyHud.refresh)
Workbench.start(LobbyHud.refresh, function()
	Hideout.open("Stash")
end)
LobbyHud.start(openMenu, function()
	return Hideout.isOpen() or Workbench.isOpen()
end, function()
	Workbench.close()
	Hideout.close()
end)
Debrief.start(function()
	-- On a run server the way back is a journey; elsewhere the player is already in the depot.
	if workspace:GetAttribute("Role") == "Run" then
		Net.event("ReturnToLobby"):FireServer()
	end
end)
for _, isOpen in { Hideout.isOpen, Workbench.isOpen, Inventory.isOpen, Loot.isOpen, Debrief.isOpen } do
	Components.menu(isOpen)
end
Net.event("Notice").OnClientEvent:Connect(Components.refuse)
Input.start({
	toggleInventory = toggleInventory,
	quickItem = Hud.useQuick,
	back = function()
		if Inventory.isOpen() then
			Inventory.close()
		elseif Loot.isOpen() then
			Loot.close()
		end
	end,
})
State.start()

-- The bench has a camera of its own, set after the camera script of the engine.
RunService:BindToRenderStep("HotzoneBench", Enum.RenderPriority.Camera.Value + 3, function()
	local at = Workbench.camera()
	if at then
		local camera = workspace.CurrentCamera
		camera.CFrame, camera.FieldOfView = at, Workbench.FieldOfView
	end
end)

RunService.RenderStepped:Connect(function(dt)
	Geiger.update(dt)
	Effects.update(dt)
	Mutants.update(dt)
	Movement.update(dt)
	FirstPerson.update()
	Combat.update()
	BodyCheck.update()
	Doors.update(dt)
	Sounds.update(dt)
	Hud.update(dt)
	Sights.update()
	Loot.update()
	Hideout.update(dt)
	Workbench.update(dt)
	Depot.update(dt)
	LobbyHud.update(dt)
	Mates.update(dt)
end)

Net.event("ClientReady"):FireServer()
