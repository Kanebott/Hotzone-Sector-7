--!strict
-- What the map knows about a run, and where a point of the world lands on its pictures. No instances in here.
local Types = require("../Types")
local Box = require("./Box")

local NEAR_AREA = 100 -- studs from a named place within which a container still belongs to it
local LAIR = 90 -- mutant spawns closer than this are one danger point
local CELL = 120 -- containers far from every named place are grouped by squares of this size
local SMALLEST, LARGEST = 18, 70 -- studs, the radius of a highlighted loot area

export type Spot = { cframe: CFrame }

local MapIntel = {}

-- "DepartmentStore" -> "Department Store", "House3North" -> "House 3 North"
function MapIntel.title(name: string): string
	local spaced = name:gsub("(%l)(%u)", "%1 %2"):gsub("(%a)(%d)", "%1 %2"):gsub("(%d)(%u)", "%1 %2")
	return spaced
end

local function flatDistance(cframe: CFrame, size: Vector3, position: Vector3): number
	return Box.distance(cframe, size, Vector3.new(position.X, cframe.Position.Y, position.Z))
end

local function nearest(spots: { Vector3 }, to: Vector3): Vector3
	local best = spots[1]
	for _, spot in spots do
		if (spot - to).Magnitude < (best - to).Magnitude then
			best = spot
		end
	end
	return best
end

-- Percent per item for a container at this place, Common to Legendary.
export type Odds = (position: Vector3) -> { number }

-- Every group is marked on one of its containers, the one closest to their middle: the middle itself can be an empty street.
local function loot(areas: { Types.MapArea }, containers: { Vector3 }, odds: Odds?): { Types.MapLoot }
	local groups: { [string]: { name: string, sum: Vector3, count: number, area: number?, members: { Vector3 } } } = {}
	local order: { string } = {}
	for _, position in containers do
		-- Nearest by distance to the box; between boxes that both hold it, the nearest middle on the same level.
		local best: number? = nil
		local bestScore = math.huge
		for index, area in areas do
			local outside = flatDistance(area.cframe, area.size, position)
			if outside <= NEAR_AREA then
				local score = outside * 1000 + (area.cframe.Position - position).Magnitude
				if score < bestScore then
					best, bestScore = index, score
				end
			end
		end
		local key = if best
			then areas[best].name
			else `{math.floor(position.X / CELL)}:{math.floor(position.Z / CELL)}`
		local group = groups[key]
		if not group then
			group = { name = if best then areas[best].name else "Stash", sum = Vector3.zero, count = 0, area = best, members = {} }
			groups[key] = group
			table.insert(order, key)
		end
		group.sum += position
		group.count += 1
		table.insert(group.members, position)
	end
	table.sort(order)
	local list: { Types.MapLoot } = {}
	for _, key in order do
		local group = groups[key]
		-- A lonely container away from every named place is not worth a marker.
		if group.area or group.count >= 3 then
			local middle = nearest(group.members, group.sum / group.count)
			-- Most containers lie inside the circle; one stray does not blow it up.
			local spread = 0
			local average = { 0, 0, 0, 0 }
			for _, position in group.members do
				spread += Vector3.new(position.X - middle.X, 0, position.Z - middle.Z).Magnitude / group.count
				if odds then
					for rarity, percent in odds(position) do
						average[rarity] += percent / group.count
					end
				end
			end
			table.insert(list, {
				name = group.name,
				position = middle,
				count = group.count,
				area = group.area,
				radius = math.clamp(spread * 1.5 + 8, SMALLEST, LARGEST),
				odds = average,
			})
		end
	end
	return list
end

-- Places where mutants can turn up in radiation. It names no live mutant.
local function danger(areas: { Types.MapArea }, spawns: { Vector3 }): { Types.MapDanger }
	local list: { Types.MapDanger } = {}
	for _, position in spawns do
		local level: ("Yellow" | "Red")? = nil
		for _, area in areas do
			if area.level ~= "Green" and Box.distance(area.cframe, area.size, position) < 4 then
				level = if area.level == "Red" or level == "Red" then "Red" else "Yellow"
			end
		end
		if level then
			local near = false
			for _, other in list do
				if (other.position - position).Magnitude < LAIR then
					near = true
					if level == "Red" then
						other.level = "Red"
					end
					break
				end
			end
			if not near then
				table.insert(list, { position = position, level = level })
			end
		end
	end
	return list
end

function MapIntel.build(areas: { Types.MapArea }, containers: { Vector3 }, spawns: { Vector3 }, odds: Odds?): Types.MapIntel
	return { areas = areas, loot = loot(areas, containers, odds), danger = danger(areas, spawns) }
end

local UNDER = -4 -- studs; everything lower is under the street

-- Where to walk first to reach `to`: the place itself, or the door with the shortest way when it is on the other level.
function MapIntel.way(entrances: { Vector3 }?, from: Vector3, to: Vector3): Vector3
	if (from.Y < UNDER) == (to.Y < UNDER) then
		return to
	end
	local best, bestLength = to, math.huge
	for _, entrance in (entrances or {}) :: { Vector3 } do
		local length = (entrance - from).Magnitude + (to - entrance).Magnitude
		if length < bestLength then
			best, bestLength = entrance, length
		end
	end
	return best
end

-- Where the signs for the ways out point. An exit in a tunnel is no use as a dot on the road above it, so as long as the player is
-- on the other level the sign leads to the door with the shortest way.
function MapIntel.guide(exits: { Types.ExtractionView }, entrances: { Vector3 }?, from: Vector3): { Types.ExitSign }
	local signs: { Types.ExitSign } = {}
	for index, exit in exits do
		local position = MapIntel.way(entrances, from, exit.position)
		signs[index] = { id = exit.id, kind = exit.kind, position = position, rise = exit.position.Y - from.Y }
	end
	return signs
end

function MapIntel.isUnder(position: Vector3): boolean
	return position.Y < UNDER
end

-- The full-map picture is taken at an angle. These numbers are the camera of assets/source/map/mapshot.py.
export type Camera = { tilt: number, distance: number, target: Vector3, focal: number, width: number, height: number }

-- Pixel of the picture on which a point of the world appears.
function MapIntel.project(camera: Camera, position: Vector3): (number, number)
	local sin, cos = math.sin(math.rad(camera.tilt)), math.cos(math.rad(camera.tilt))
	local eye = camera.target + Vector3.new(0, cos, sin) * camera.distance
	local offset = position - eye
	local forward = Vector3.new(0, -cos, -sin)
	local up = Vector3.new(0, sin, -cos)
	local depth = math.max(offset:Dot(forward), 1)
	return camera.width / 2 + camera.focal * offset.X / depth, camera.height / 2 - camera.focal * offset:Dot(up) / depth
end

-- The point at height `y` that a pixel of the picture shows; the reverse of `project`.
function MapIntel.unproject(camera: Camera, u: number, v: number, y: number): Vector3
	local sin, cos = math.sin(math.rad(camera.tilt)), math.cos(math.rad(camera.tilt))
	local eye = camera.target + Vector3.new(0, cos, sin) * camera.distance
	local a = (u - camera.width / 2) / camera.focal
	local b = (camera.height / 2 - v) / camera.focal
	local ray = Vector3.new(a, -cos + b * sin, -sin - b * cos)
	return eye + ray * ((y - eye.Y) / ray.Y)
end

return MapIntel
