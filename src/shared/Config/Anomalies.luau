--!strict
export type Anomaly = {
	name: string,
	damage: number, -- HP per hit
	every: number, -- seconds between hits
	rad: number?, -- % radiation per second
	pull: number?, -- studs per second towards the centre
	maskBlocks: boolean?,
	color: Color3,
}

local Types: { [string]: Anomaly } = {
	Gravity = { name = "Gravity Anomaly", damage = 15, every = 1, pull = 9, color = Color3.fromRGB(170, 180, 200) },
	Electric = { name = "Electric Anomaly", damage = 25, every = 2, color = Color3.fromRGB(90, 170, 255) },
	Thermal = { name = "Thermal Anomaly", damage = 20, every = 1, color = Color3.fromRGB(255, 130, 50) },
	Chemical = { name = "Chemical Anomaly", damage = 10, every = 1, rad = 5, maskBlocks = true, color = Color3.fromRGB(120, 200, 70) },
}

return table.freeze({
	Types = Types,
	PerRun = { min = 2, max = 4 },
	DefaultRadius = 14,
	-- A bolt makes the anomaly visible and harmless for this long. That is the window to grab the artifact.
	TriggeredSeconds = 3,
	ArtifactChance = 0.6,
})
