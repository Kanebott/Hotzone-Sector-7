--!strict
-- Pictures of the touch HUD. After uploading the three files in "UPLOAD TO ROBLOX/HUD pictures", put their asset
-- ids here. While an id is 0 the buttons are plain frames with their names.
local ASSETS: { [string]: number } = {
	fill = 84992004257937, -- HZ_Hud_PanelFill.png
	lines = 74158663961716, -- HZ_Hud_PanelLines.png
	icons = 120052857391260, -- HZ_Hud_Icons.png
}

-- Cells of 204 in the icon atlas, five to a row, in the order of tools/pack_hud.py.
local ORDER = {
	"Run",
	"Duck",
	"Aim",
	"Bag",
	"Ping",
	"Bolt",
	"Reload",
	"Fire",
	"Heart",
	"Rad",
	"Weight",
	"Shield",
	"Exit",
	"Clock",
	"Crate",
	"Warn",
	"Mask",
	"Noise",
	"Money",
}
local CELL = 204

export type Icon = { image: string, offset: Vector2, size: Vector2 }

local HudArt = {}
HudArt.Assets = ASSETS

function HudArt.image(name: string): string?
	local id = ASSETS[name]
	return if id and id ~= 0 then `rbxassetid://{id}` else nil
end

function HudArt.icon(name: string): Icon?
	local index = table.find(ORDER, name)
	local image = HudArt.image("icons")
	if not index or not image then
		return nil
	end
	local i = index - 1
	return {
		image = image,
		offset = Vector2.new(i % 5 * CELL, i // 5 * CELL),
		size = Vector2.new(CELL, CELL),
	}
end

return HudArt
