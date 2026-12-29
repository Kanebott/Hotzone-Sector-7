--!strict
-- The dark military look of the map and menus: flat panels, square corners, Roboto Condensed.
local rgb = Color3.fromRGB
local CONDENSED = "rbxasset://fonts/families/RobotoCondensed.json"

return table.freeze({
	Bg = rgb(11, 12, 12),
	Panel = rgb(17, 18, 18),
	Head = rgb(23, 24, 24),
	Slot = rgb(21, 22, 22),
	Line = rgb(42, 44, 43),
	Bright = rgb(90, 92, 89),
	Text = rgb(214, 212, 205),
	Muted = rgb(134, 134, 127),
	TabActive = rgb(74, 75, 72),
	Red = rgb(200, 69, 63),
	RedBg = rgb(46, 18, 20),
	Orange = rgb(217, 144, 47),
	Green = rgb(118, 179, 94),
	GreenBg = rgb(21, 37, 23),
	Hazard = rgb(176, 138, 46),

	Title = Font.new(CONDENSED, Enum.FontWeight.Bold),
	Bold = Font.new(CONDENSED, Enum.FontWeight.Bold),
	Body = Font.new(CONDENSED, Enum.FontWeight.Medium),
})
