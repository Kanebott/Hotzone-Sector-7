--!strict
-- The quests tab: not in the game yet.
local Theme = require("../TacticalTheme")
local Kit = require("./Kit")

return {
	draw = function(canvas: Instance): () -> ()
		local panel = Kit.panel(canvas, 35, 91, 1603, 824, "QUESTS")
		Kit.text(panel, 801, 340, "COMING SOON", 64, Theme.Text, "Center", 900).Size = UDim2.fromOffset(900, 80)
		Kit.text(panel, 801, 432, "Contracts from the depot will show up here.", 26, Theme.Muted, "Center", 900)
		return function() end
	end,
}
