--!strict
-- The event "Dead Signal": 26 days, one reward per day. Rewards are claimed in order, so a missed day costs the
-- last reward, not the next one. A new `Id` starts everybody over.
export type Reward = { items: { { id: string, n: number } }?, rubles: number? }

local function items(...: any): Reward
	local list, given = {}, { ... }
	for index = 1, #given, 2 do
		table.insert(list, { id = given[index] :: string, n = given[index + 1] :: number })
	end
	return { items = list }
end

local function rubles(amount: number): Reward
	return { rubles = amount }
end

local Rewards: { Reward } = {
	items("Bandage", 3, "RadAway", 2),
	items("AmmoServicePistol", 60),
	rubles(150),
	items("Medkit", 1, "Filter", 2),
	items("ServicePistol", 1, "AmmoServicePistol", 30),
	items("RadAway", 4),
	items("RedDot", 1),
	rubles(200),
	items("Medkit", 2),
	items("BackpackT1", 1, "AmmoServicePistol", 60),
	items("OldBanknotes", 5),
	items("VestLight", 1),
	items("RepairKit", 1),
	items("Suppressor", 1),
	items("SilverWatch", 2),
	rubles(300),
	items("MaskT2", 1),
	items("AmmoAssaultRifle", 60, "Medkit", 1),
	items("LongMagazine", 1, "Flashlight", 1),
	items("MachinePistol", 1),
	items("DoctorsKit", 1),
	items("SealedDossier", 1),
	rubles(400),
	items("VestHeavy", 1),
	items("BackpackT2", 1),
	items("LightMachineGun", 1, "AmmoLightMachineGun", 60),
}

return table.freeze({
	Id = "DeadSignal",
	Name = "DEAD SIGNAL",
	Starts = 1798848000, -- 2027-01-02 00:00 UTC
	Days = 26,
	Rewards = table.freeze(Rewards),
})
