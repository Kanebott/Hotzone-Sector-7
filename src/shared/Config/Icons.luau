--!strict
-- Menu pictures. After uploading the images in "UPLOAD TO ROBLOX/Menu pictures", put their asset ids here.
-- While an id is 0 the menus show names instead of pictures.
local Rects = require("./IconRects")

local ASSETS: { [string]: number } = {
	items = 111852294081779, -- HZ_Menu_Items.png
	weapons = 120711585295651, -- HZ_Menu_Weapons.png
	art = 139988437675432, -- HZ_Menu_Art.png
	snipers = 130761634041674, -- HZ_Menu_Snipers.png: the sniper rifles, their ammunition and attachments, the night vision goggles
	more = 126143075708533, -- HZ_Menu_More.png: the second set of guns and attachments
}

export type Icon = { image: string, offset: Vector2, size: Vector2 }

local Icons = {}
Icons.Assets = ASSETS

function Icons.get(key: string): Icon?
	-- Every blueprint looks the same.
	local rect = (Rects :: any)[if key:match("^Blueprint") then "Blueprint" else key]
	if not rect or ASSETS[rect[1]] == 0 then
		return nil
	end
	return {
		image = `rbxassetid://{ASSETS[rect[1]]}`,
		offset = Vector2.new(rect[2], rect[3]),
		size = Vector2.new(rect[4], rect[5]),
	}
end

return Icons
