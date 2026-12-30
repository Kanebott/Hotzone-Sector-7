--!strict
-- Which portrait is whose. Nobody in a server gets the same one as somebody else.
local Config = require("../Config/Portraits")

local PER_SHEET = Config.Columns * Config.Rows

local Portraits = {}

-- How many there are to hand out: the uploaded sheets, counted from the first.
function Portraits.count(sheets: { number }?): number
	local count = 0
	for _, id in sheets or Config.Sheets do
		if id == 0 then
			break
		end
		count += PER_SHEET
	end
	return math.max(count, PER_SHEET)
end

-- A player keeps the same portrait from visit to visit unless somebody here already wears it.
function Portraits.pick(userId: number, taken: { [number]: boolean }, count: number): number
	local first = userId % count
	for step = 0, count - 1 do
		local index = (first + step) % count + 1
		if not taken[index] then
			return index
		end
	end
	return first + 1
end

export type Picture = { image: string, offset: Vector2, size: Vector2 }

function Portraits.picture(index: number, sheets: { number }?): Picture?
	local id = (sheets or Config.Sheets)[(index - 1) // PER_SHEET + 1]
	if not id or id == 0 then
		return nil
	end
	local cell = (index - 1) % PER_SHEET
	return {
		image = `rbxassetid://{id}`,
		offset = Vector2.new(cell % Config.Columns * Config.CellWidth, cell // Config.Columns * Config.CellHeight),
		size = Vector2.new(Config.CellWidth, Config.CellHeight),
	}
end

return Portraits
