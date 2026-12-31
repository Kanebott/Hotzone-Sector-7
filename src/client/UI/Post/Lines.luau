--!strict
-- What the two traders say.
local Items = require(game:GetService("ReplicatedStorage").Shared.Config.Items)

local SELL: { [string]: string } = {
	weapon = "Still shoots? Then it still sells.",
	armor = "Someone wore this to the end. I will take it.",
	mask = "Fresh air is worth money these days.",
	backpack = "An empty bag. Full of promise.",
	ammo = "Small, loud, always wanted.",
	medicine = "You sure? You look like you might need that.",
	radaway = "Glow less, earn more.",
	filter = "Somebody will breathe through this. Lucky them.",
	tool = "Rust is only colour. I like it.",
	valuable = "Oh. Oh, that is pretty.",
	blueprint = "Paper that knows things. Give it here.",
	artifact = "It hums. Put it down slowly.",
	attachment = "Bits of guns. Anvil hates it when I sell those.",
}
local BUY: { [string]: string } = {
	weapon = "Cleaned it myself. It will not let you down.",
	ammo = "Never leave without it.",
	armor = "Heavy is good. Heavy is alive.",
	mask = "Check the filter before you go, not after.",
	filter = "Take two. Nobody ever says they had too many.",
	backpack = "More room, more loot. Mind your back.",
	medicine = "Buy it now. Out there it costs more.",
	radaway = "Tastes like metal. Works like magic.",
}

return table.freeze({
	welcomeSell = "Shiny things on the tray, please.",
	welcomeBuy = "Look, do not touch. Then pay, then touch.",
	empty = "Empty hands? Come back when they are full.",
	sold = "A pleasure. No refunds.",
	bought = "Good choice. Do not get it taken off you.",
	about = function(counter: "Sell" | "Buy", id: string): string
		if id == "SealedDossier" and counter == "Sell" then
			return "A sealed one? Do not tell me where you found it."
		elseif id == "BoltRifle" and counter == "Buy" then
			return "Bolt rifle. Slow, honest, never let me down."
		elseif id == "SniperRifle" and counter == "Buy" then
			return "One round, one problem less. Do not miss."
		end
		return (if counter == "Sell" then SELL else BUY)[Items[id].category] or "Hm. Interesting."
	end,
})
