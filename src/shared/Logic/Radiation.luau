--!strict
-- Radiation maths: which level each zone gets in a run, and how a body reacts.
local Zones = require("../Config/Zones")

type Level = Zones.Level
type Random01 = () -> number

local Radiation = {}

local RANK = { Green = 1, Yellow = 2, Red = 3 }

-- Gives every rad zone of a block a level. "Heat" is rolled per run, so a block can be mostly green or mostly red.
function Radiation.layout(biases: { string | false }, random: Random01): { Level }
	local heat = random()
	local red = 0.1 + 0.45 * heat
	local yellow = 0.35
	local levels: { Level } = {}
	for index, bias in biases do
		local roll = random()
		if bias == "Hot" then
			levels[index] = if roll < 0.8 then "Red" :: Level else "Yellow"
		elseif bias == "Cold" then
			levels[index] = if roll < yellow then "Yellow" :: Level else "Green"
		else
			local level: Level = "Green"
			if roll < red then
				level = "Red"
			elseif roll < red + yellow then
				level = "Yellow"
			end
			levels[index] = level
		end
	end
	-- Rare loot and artifacts need red zones, so every run gets at least one red and one yellow.
	local function ensure(wanted: Level)
		local reds = 0
		for _, level in levels do
			if level == wanted then
				return
			end
			reds += if level == "Red" then 1 else 0
		end
		local options: { number } = {}
		for index, level in levels do
			if biases[index] ~= "Cold" and (level ~= "Red" or reds > 1) then
				table.insert(options, index)
			end
		end
		if #options > 0 then
			levels[options[1 + math.floor(random() * #options)]] = wanted
		end
	end
	ensure("Red")
	ensure("Yellow")
	return levels
end

function Radiation.higher(a: Level, b: Level): Level
	return if RANK[b] > RANK[a] then b else a
end

-- One step of exposure. Returns the new meter and the new filter seconds.
function Radiation.step(
	rad: number,
	level: Level,
	extraRate: number,
	protection: number,
	filter: number?,
	dt: number
): (number, number?)
	local zone = Zones.Levels[level]
	local shield = if filter and filter > 0 then protection else 0
	local gained = (zone.rate + extraRate) * (1 - shield) * dt
	local left = if filter then math.max(0, filter - zone.filterDrain * dt) else nil
	return math.clamp(rad + gained, 0, 100), left
end

-- How much the Geiger counter reacts to a zone `distance` studs away (0 = inside): 0..1.
function Radiation.heatAt(level: Level, distance: number, range: number): number
	return Zones.Levels[level].heat * math.clamp(1 - distance / range, 0, 1)
end

return Radiation
