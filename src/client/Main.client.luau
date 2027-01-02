--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")

local Net = require(ReplicatedStorage.Shared.Net)
local Effects = require("./Controllers/Effects")
local Geiger = require("./Controllers/Geiger")
local LootSight = require("./Controllers/LootSight")
local Laser = require("./Controllers/Laser")
local Input = require("./Controllers/Input")
local Bodies = require("./Controllers/Bodies")
local BodyCheck = require("./Controllers/BodyCheck")
local Cinematic = require("./Controllers/Cinematic")
local DayNight = require("./Controllers/DayNight")
local Combat = require("./Controllers/Combat")
local Depot = require("./Controllers/Depot")
local Look = require("./Controllers/Look")
local Mates = require("./Controllers/Mates")
local FirstPerson = require("./Controllers/FirstPerson")
local Movement = require("./Controllers/Movement")
local Mutants = require("./Controllers/Mutants")
local Viewmodel = require("./Controllers/Viewmodel")
local Voice = require("./Controllers/Voice")
local WeaponFx = require("./Controllers/WeaponFx")
local Crates = require("./Controllers/Crates")
local Emotes = require("./Controllers/Emotes")
local ExtractFx = require("./Controllers/ExtractFx")
local CrateOpening = require("./UI/CrateOpening")
local Doors = require("./Controllers/Doors")
local Sounds = require("./Controllers/Sounds")
local State = require("./Controllers/State")
local Components = require("./UI/Components")
local Debrief = require("./UI/Debrief")
local Haul = require("./UI/Haul")
local EventScreen = require("./UI/EventScreen")
local Guide = require("./UI/Guide")
local Hideout = require("./UI/Hideout")
local Hud = require("./UI/Hud")
local Menu = require("./UI/Menu/Menu")
local Settings = require("./Controllers/Settings")
local LobbyHud = require("./UI/LobbyHud")
local MapScreen = require("./UI/MapScreen")
local Loot = require("./UI/Loot")
local Workbench = require("./UI/Workbench")
local Post = require("./UI/Post/Post")
local Sights = require("./UI/Sights")
local Trade = require("./UI/Trade")
local NoiseMeter = require("./UI/NoiseMeter")
local SquadList = require("./UI/SquadList")
local VoiceTag = require("./UI/VoiceTag")
local Prompts = require("./UI/Prompts")
local AdminPanel = require("./UI/AdminPanel")

StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)
StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)
-- Tab opens the bag instead of the player list.
StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)

local function toggleInventory()
	if Trade.isOpen() then
		Trade.close()
		return
	end
	if EventScreen.isOpen() then
		EventScreen.close()
		return
	end
	Loot.close()
	MapScreen.close()
	Menu.toggle()
end

local function toggleMap()
	if Trade.isOpen() then
		return
	end
	Loot.close()
	EventScreen.close()
	if Menu.isOpen() then
		Menu.close()
	end
	MapScreen.toggle()
end

-- UI and effects subscribe first, so nothing the server sends is missed.
Settings.start() -- before anything makes a sound
Geiger.start()
Effects.start()
Combat.start()
Movement.start()
FirstPerson.start()
Viewmodel.start()
Laser.start() -- after the viewmodel of the same frame
Mutants.start()
WeaponFx.start()
Crates.start()
Doors.start()
Bodies.start()
BodyCheck.start()
Sounds.start()
Emotes.start()
Net.event("ExtractFx").OnClientEvent:Connect(function(view: { effect: string, position: Vector3 })
	ExtractFx.play(view.effect, view.position)
end)
Net.event("CrateResult").OnClientEvent:Connect(CrateOpening.play)
Hud.start(toggleInventory)
Haul.start()
NoiseMeter.start()
SquadList.start()
Prompts.start()
Voice.start()
VoiceTag.start(Components.menuOpen)
Sights.start()
Loot.start()
LootSight.start()
Menu.start(function()
	LobbyHud.refresh()
end)
MapScreen.start()
Guide.start(Menu.isOpen, MapScreen.isOpen)
Look.start()
-- One window at a time.
local function openMenu(tab: string, gate: number?)
	EventScreen.close()
	Workbench.close()
	Post.close()
	MapScreen.close()
	Hideout.open(tab, gate)
end
local function openPage(page: string)
	EventScreen.close()
	Workbench.close()
	Post.close()
	MapScreen.close()
	Menu.open(page)
end
local function openEvent()
	Hideout.close()
	Menu.close()
	Workbench.close()
	Post.close()
	MapScreen.close()
	EventScreen.open()
end
Depot.start(openMenu, function()
	EventScreen.close()
	Hideout.close()
	Menu.close()
	Workbench.open()
end, function(counter)
	EventScreen.close()
	Hideout.close()
	Menu.close()
	Post.open(counter)
end, Hideout.join, openEvent)
Depot.watchStash(function()
	return Menu.isOpen() and Menu.tab() == "stash"
end)
Hideout.start(LobbyHud.refresh, openPage)
Workbench.start(LobbyHud.refresh)
Post.start(LobbyHud.refresh)
EventScreen.start(function()
	LobbyHud.refresh()
end)
Trade.start(function()
	EventScreen.close()
	Hideout.close()
	Menu.close()
	Workbench.close()
	Post.close()
	MapScreen.close()
end, function()
	LobbyHud.refresh()
end)
LobbyHud.start(openMenu, function()
	return Hideout.isOpen() or Workbench.isOpen() or Post.isOpen() or Trade.isOpen() or EventScreen.isOpen()
end, function()
	EventScreen.close()
	Workbench.close()
	Post.close()
	Hideout.close()
end, openPage, Menu.isOpen, Menu.close)
Debrief.start(function()
	-- On a run server the way back is a journey; elsewhere the player is already in the depot.
	if workspace:GetAttribute("Role") == "Run" then
		Net.event("ReturnToLobby"):FireServer()
	end
end)
Cinematic.start(Debrief.busy)
for _, isOpen in { Hideout.isOpen, Workbench.isOpen, Post.isOpen, Menu.isOpen, Loot.isOpen, Debrief.isOpen, MapScreen.isOpen, Trade.isOpen, CrateOpening.isOpen, EventScreen.isOpen } do
	Components.menu(isOpen)
end
Net.event("Notice").OnClientEvent:Connect(Components.refuse)
Input.start({
	toggleInventory = toggleInventory,
	toggleMap = toggleMap,
	quickItem = Hud.useQuick,
	back = function()
		if Trade.isOpen() then
			Trade.close()
		elseif EventScreen.isOpen() then
			EventScreen.close()
		elseif MapScreen.isOpen() then
			MapScreen.close()
		elseif Menu.isOpen() then
			Menu.close()
		elseif Loot.isOpen() then
			Loot.close()
		end
	end,
})
State.start()
AdminPanel.start()

-- The bench and the traders have a camera of their own, set after the camera script of the engine.
RunService:BindToRenderStep("HotzoneBench", Enum.RenderPriority.Camera.Value + 3, function()
	local bench, trader = Workbench.camera(), Post.camera()
	local at = bench or trader
	if at then
		local camera = workspace.CurrentCamera
		camera.CFrame, camera.FieldOfView = at, if bench then Workbench.FieldOfView else Post.FieldOfView
	else
		-- Watching the own emote. The menu closes for it.
		local emote = Emotes.camera()
		if emote then
			workspace.CurrentCamera.CFrame = emote
		end
	end
end)

RunService.RenderStepped:Connect(function(dt)
	Geiger.update(dt)
	Effects.update(dt)
	DayNight.update(dt)
	Mutants.update(dt)
	Movement.update(dt)
	FirstPerson.update()
	Combat.update()
	BodyCheck.update()
	Crates.update(dt)
	Doors.update(dt)
	Sounds.update(dt)
	Bodies.update()
	Hud.update(dt)
	Sights.update()
	Loot.update()
	LootSight.update(dt)
	Hideout.update(dt)
	Workbench.update(dt)
	Post.update(dt)
	Menu.update(dt)
	Trade.update()
	EventScreen.update()
	Depot.update(dt)
	LobbyHud.update(dt)
	Haul.update(dt)
	Guide.update(dt)
	Mates.update(dt)
end)

Net.event("ClientReady"):FireServer()
