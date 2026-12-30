--!strict
-- The portraits of the guide. After uploading "UPLOAD TO ROBLOX/Guide pictures/HZ_Guide_Flare.png", put its asset id
-- here. While it is 0 the pop-up shows a plain name plate instead.
local ATLAS = 94230458225834 -- HZ_Guide_Flare.png
local CELL = 512
local CELLS: { [string]: Vector2 } = {
	Talk = Vector2.new(0, 0),
	Point = Vector2.new(1, 0),
	Warn = Vector2.new(0, 1),
	Good = Vector2.new(1, 1),
}

export type Picture = { image: string, offset: Vector2, size: Vector2 }

return table.freeze({
	Atlas = ATLAS,
	portrait = function(pose: string): Picture?
		local cell = CELLS[pose]
		if ATLAS == 0 or not cell then
			return nil
		end
		return { image = `rbxassetid://{ATLAS}`, offset = cell * CELL, size = Vector2.new(CELL, CELL) }
	end,
})
