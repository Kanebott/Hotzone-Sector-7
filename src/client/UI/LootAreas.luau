--!strict
-- How the maps show where loot is likely: a highlighted area in the colour of what it is good for, and a bar that
-- splits it into the chances of each rarity.
local MapUi = require("./MapUi")
local Tactical = require("./TacticalTheme")

local LootAreas = {}

-- In the order of MapLoot.odds.
LootAreas.Rarities = table.freeze({
	{ name = "Common", color = Color3.fromRGB(154, 156, 140) },
	{ name = "Uncommon", color = Color3.fromRGB(106, 182, 68) },
	{ name = "Rare", color = Color3.fromRGB(72, 150, 214) },
	{ name = "Legendary", color = Color3.fromRGB(245, 176, 40) },
})

-- Gold where Rare or better is likely, blue where it is a fair chance, green elsewhere.
function LootAreas.color(odds: { number }): Color3
	local good = (odds[3] or 0) + (odds[4] or 0)
	return LootAreas.Rarities[if good >= 30 then 4 elseif good >= 10 then 3 else 2].color
end

-- "0%" would read as never.
function LootAreas.percent(value: number): string
	return if value <= 0 then "0%" elseif value < 1 then "<1%" else `{math.floor(value + 0.5)}%`
end

-- More containers, stronger highlight.
function LootAreas.transparency(count: number): number
	return 0.86 - 0.2 * math.clamp((count - 1) / 9, 0, 1)
end

-- A stacked bar with its middle at x, y.
function LootAreas.bar(parent: Instance, x: number, y: number, width: number, height: number, odds: { number }): Frame
	local back = MapUi.frame(parent, x - width / 2, y - height / 2, width, height, Tactical.Bg, Tactical.Bg)
	back.Name = "Odds"
	local left = 0
	for index, rarity in LootAreas.Rarities do
		local share = width * (odds[index] or 0) / 100
		if share > 0 then
			MapUi.frame(back, left, 0, share, height, rarity.color)
		end
		left += share
	end
	return back
end

return LootAreas
