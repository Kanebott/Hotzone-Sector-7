--!strict
-- The full-screen menu: inventory (the backpack in the depot), stash, quests and settings.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local QuestRules = require(ReplicatedStorage.Shared.Logic.Quests)
local Depot = require("../../Controllers/Depot")
local State = require("../../Controllers/State")
local Components = require("../Components")
local ContextMenu = require("../ContextMenu")
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")
local TabBar = require("./TabBar")
local Inventory = require("./Inventory")
local Stash = require("./Stash")
local Quests = require("./Quests")
local Settings = require("./Settings")
local ShopPage = require("./ShopPage")
local SkinViewer = require("../SkinViewer")

local TITLES: { [string]: string } = { inventory = "INVENTORY", stash = "INVENTORY", quests = "QUESTS", settings = "SETTINGS", shop = "SHOP" }

local Menu = {}

local canvas: Frame
local gui: ScreenGui
local tab = "inventory"
local update: () -> () = function() end
local changed: () -> () = function() end
local elapsed = 0

-- The map is a screen of its own; it is used only where it exists.
local function map(): any
	local ui = script.Parent and script.Parent.Parent
	local module = ui and ui:FindFirstChild("MapScreen")
	return if module then (require :: any)(module) else nil
end

local draw: () -> ()

local host = {
	redraw = function()
		draw()
	end,
	close = function()
		Menu.close()
	end,
	stash = function()
		Menu.open("stash")
	end,
	backpack = function()
		Menu.open("inventory")
	end,
}

function draw()
	if not gui.Enabled then
		return
	end
	Components.rebuild(canvas, function()
		TabBar.mount(canvas, TITLES[tab])
		local page: () -> ()
		if tab == "stash" then
			page = Stash.draw(canvas, host)
		elseif tab == "shop" then
			page = ShopPage.draw(canvas, host)
		elseif tab == "quests" then
			page = Quests.draw(canvas, host.redraw)
		elseif tab == "settings" then
			page = Settings.draw(canvas, host)
		else
			page = Inventory.draw(canvas, host)
		end
		update = function()
			page()
		end
	end)
end

function Menu.isOpen(): boolean
	return if gui then gui.Enabled else false
end

function Menu.tab(): string
	return tab
end

function Menu.close()
	if not gui.Enabled then
		return
	end
	ContextMenu.close()
	SkinViewer.close()
	gui.Enabled = false
	Components.unfocus(canvas)
	changed()
end

function Menu.open(name: string)
	-- The stash is in the depot; there is nothing to reach it from during a run.
	if State.travel or (name == "stash" and State.place ~= "Lobby") then
		return
	end
	if name == "shop" and State.place ~= "Lobby" then
		Components.toast("The shop is open in the depot", Theme.Orange)
		return
	end
	if name == "stash" and not Depot.atStash() then
		Components.toast("Your stash is the lockers on the right side of the hall", Theme.Orange)
		return
	end
	if name ~= tab or not gui.Enabled then
		Inventory.reset()
		Stash.reset()
	end
	tab = name
	SkinViewer.close()
	local was = gui.Enabled
	gui.Enabled = true
	draw()
	if not was then
		local first = canvas:FindFirstChild("TabINVENTORY", true)
		if first then
			Components.focus(first :: GuiObject)
		end
		changed()
	end
end

-- The bag key: opens the inventory, closes the menu.
function Menu.toggle()
	if gui.Enabled then
		Menu.close()
	elseif State.run or State.place == "Lobby" then
		Menu.open("inventory")
	end
end

function Menu.start(onChange: () -> ())
	changed = onChange
	canvas, gui = Kit.screen("HotzoneMenu", 7)
	canvas.BackgroundColor3 = Theme.Bg
	gui.Enabled = false

	TabBar.onSelect(function(name)
		local screen = map()
		if name == "MAP" then
			if screen and State.run then
				Menu.close()
				screen.open()
			else
				Components.toast("The map opens during a run", Theme.Orange)
			end
		elseif name == "CLOSE" then
			if screen and screen.close then
				screen.close()
			end
			Menu.close()
		else
			if screen and screen.close then
				screen.close()
			end
			Menu.open(string.lower(name))
		end
	end)

	-- Says when a quest is finished, wherever the player is.
	local finished: { [string]: boolean }? = nil
	State.changed("profile", function(profile)
		local now = {}
		for _, list in { profile.quests.daily, profile.quests.contracts } do
			for _, entry in list do
				local quest = QuestRules.find(entry.id)
				if quest and entry.progress >= quest.target then
					now[entry.id] = true
					if finished and not finished[entry.id] and not entry.claimed then
						Components.toast(`Quest done: {quest.title}`, Theme.Green)
					end
				end
			end
		end
		finished = now
		draw()
	end)
	State.changed("run", function(run)
		if run then
			draw()
		elseif State.place ~= "Lobby" then
			Menu.close()
		end
	end)
	State.changed("place", Menu.close)
	State.changed("travel", Menu.close)
	State.changed("container", function(container)
		if container then
			Menu.close()
		end
	end)
end

-- Keeps the body's numbers current.
function Menu.update(dt: number)
	elapsed += dt
	if elapsed >= 0.25 and gui.Enabled then
		elapsed = 0
		update()
	end
end

return Menu
