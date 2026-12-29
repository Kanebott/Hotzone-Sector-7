--!strict
-- The Relief Crate: free, once a day (UTC). It is never sold, neither for Robux nor for rubles: random items that can
-- be bought count as paid random items in Roblox's rules, also through a currency that can be bought.
export type Prize = { chance: number, sets: { { { id: string, n: number } } } }

local Prizes: { Prize } = {
	{ chance = 60, sets = { { { id = "RadAway", n = 2 }, { id = "Bandage", n = 2 } } } },
	{ chance = 28, sets = { { { id = "ServicePistol", n = 1 } }, { { id = "VestLight", n = 1 } }, { { id = "BackpackT1", n = 1 } } } },
	{ chance = 10, sets = { { { id = "MaskT2", n = 1 } }, { { id = "Carbine", n = 1 } }, { { id = "VestHeavy", n = 1 } } } },
	{ chance = 2, sets = { { { id = "BackpackT3", n = 1 } }, { { id = "MaskT3", n = 1 } } } },
}

return table.freeze({
	Prizes = Prizes, -- the chances add up to 100
	Day = 24 * 60 * 60,
	OpenSeconds = 5, -- how long the lid stays up
})
