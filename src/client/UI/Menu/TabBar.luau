--!strict
-- The bar across the top of the full-screen menus: MAP, INVENTORY, QUESTS, SETTINGS and SHOP.
-- There is no trader or crafting tab on purpose: those are places in the hub.
local Kit = require("./Kit")
local Theme = require("../TacticalTheme")

local TABS = {
	{ name = "MAP", icon = "tab_map", x = 38, w = 232 },
	{ name = "INVENTORY", icon = "tab_bag", x = 272, w = 262 },
	{ name = "QUESTS", icon = "tab_quest", x = 536, w = 232 },
	{ name = "SETTINGS", icon = "tab_gear", x = 770, w = 256 },
	{ name = "SHOP", icon = "tab_shop", x = 1028, w = 200 },
}

local TabBar = {}

local handler: (string) -> () = function() end

-- Who opens the screen of a tab.
function TabBar.onSelect(fn: (string) -> ())
	handler = fn
end

function TabBar.mount(parent: Instance, active: string): Frame
	local bar = Kit.rect(parent, 0, 0, Kit.WIDTH, 80)
	bar.Name = "TabBar"
	Kit.rect(bar, 38, 14, 1600, 50, Theme.Panel, Theme.Line)
	for _, tab in TABS do
		local on = tab.name == active
		local button = Kit.button(bar, `Tab{tab.name}`, tab.x, 14, tab.w - 2, 50, "", if on then "on" else "plain", function()
			handler(tab.name)
		end)
		if not on then
			button.face.BackgroundColor3 = Theme.Panel
		end
		local color = if on then Color3.new(1, 1, 1) else Theme.Muted
		if tab.icon == "tab_shop" then
			-- No picture for it in the atlas: the ruble sign stands in.
			Kit.text(button.face, 52, 9, "₽", 28, Theme.Orange, "Center", 30)
		else
			Kit.picture(button.face, 38, 12, 28, 26, tab.icon, nil, color)
		end
		Kit.text(button.face, 84, 9, tab.name, 26, color)
	end
	local close = Kit.button(bar, "CloseMenu", 1582, 18, 50, 42, "X", "red", function()
		handler("CLOSE")
	end)
	close.face.Modal = true -- frees the mouse in first person
	return bar
end

return TabBar
