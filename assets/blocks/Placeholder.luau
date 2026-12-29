--!strict
-- Grey test block, only used while assets/blocks has no real block. It is also the example for docs/BLOCKS.md.
local function part(parent: Instance, name: string, size: Vector3, cframe: CFrame, color: Color3?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cframe
	p.Color = color or Color3.fromRGB(120, 118, 112)
	p.Parent = parent
	return p
end

local function folder(parent: Instance, name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

local HALF = 260
local CONTAINERS = { "Wardrobe", "Crate", "Corpse", "Safe", "Toolbox", "MedCabinet", "AmmoBox" }
local EXTRACTIONS = { "Truck", "Sewer", "Helipad", "Metro" }

return function(): Model
	local block = Instance.new("Model")
	block.Name = "Placeholder"
	local geometry = folder(block, "Geometry")
	local markers = folder(block, "Markers")
	local spawns = folder(markers, "PlayerSpawns")
	local containers = folder(markers, "Containers")
	local zones = folder(markers, "RadZones")
	local anomalies = folder(markers, "Anomalies")
	local extractions = folder(markers, "Extractions")
	local mutants = folder(markers, "MutantSpawns")
	local doors = folder(markers, "Doors")

	part(geometry, "Ground", Vector3.new(2 * HALF, 4, 2 * HALF), CFrame.new(0, -2, 0), Color3.fromRGB(70, 72, 70))
	for side = 0, 3 do
		local turn = CFrame.Angles(0, side * math.pi / 2, 0)
		part(geometry, "Border", Vector3.new(2 * HALF, 40, 4), turn * CFrame.new(0, 20, HALF))
		for offset = -1, 1 do
			local position = turn * Vector3.new(offset * 120, 0.5, HALF - 20)
			part(spawns, "Spawn", Vector3.new(6, 1, 6), CFrame.lookAt(position, Vector3.new(0, 0.5, 0)))
		end
		local corner = turn * CFrame.new(HALF - 40, 6, HALF - 40)
		local exit = part(extractions, EXTRACTIONS[side + 1], Vector3.new(24, 12, 24), corner)
		exit:SetAttribute("Kind", EXTRACTIONS[side + 1])
	end

	-- 3 x 3 open houses with a doorway on two sides, each one a rad zone
	local index = 0
	for x = -1, 1 do
		for z = -1, 1 do
			local centre = CFrame.new(x * 130, 0, z * 130)
			part(geometry, "Roof", Vector3.new(60, 2, 60), centre * CFrame.new(0, 17, 0))
			for side = 0, 3 do
				local wall = centre * CFrame.Angles(0, side * math.pi / 2, 0)
				if side % 2 == 0 then
					part(geometry, "Wall", Vector3.new(24, 16, 2), wall * CFrame.new(-18, 8, 29))
					part(geometry, "Wall", Vector3.new(24, 16, 2), wall * CFrame.new(18, 8, 29))
				else
					part(geometry, "Wall", Vector3.new(60, 16, 2), wall * CFrame.new(0, 8, 29))
				end
			end
			local zone = part(zones, "Zone", Vector3.new(76, 24, 76), centre * CFrame.new(0, 12, 0))
			if x == 0 and z == 0 then
				zone:SetAttribute("Bias", "Hot")
			end

			part(mutants, "MutantSpawn", Vector3.new(4, 1, 4), centre * CFrame.new(0, 0.5, 10))
			part(mutants, "MutantSpawn", Vector3.new(4, 1, 4), centre * CFrame.new(0, 0.5, 48))

			-- A door in one of the two doorways, hinged on its left edge
			local door = Instance.new("Model")
			door.Name = "Door"
			door.PrimaryPart = part(door, "Leaf", Vector3.new(6, 9, 0.4), centre * CFrame.new(-3, 4.5, 29), Color3.fromRGB(110, 78, 50))
			door:SetAttribute("Swing", 100)
			door.Parent = doors

			for corner = 0, 3 do
				index += 1
				local type = CONTAINERS[1 + index % #CONTAINERS]
				local at = centre * CFrame.Angles(0, corner * math.pi / 2, 0) * CFrame.new(22, 2, 22)
				local model = Instance.new("Model")
				model.Name = type
				model.PrimaryPart = part(model, "Body", Vector3.new(4, 4, 4), at, Color3.fromRGB(150, 110, 60))
				model:SetAttribute("Type", type)
				model.Parent = containers
			end
		end
	end

	for _, at in { Vector3.new(65, 1, 65), Vector3.new(-65, 1, 65), Vector3.new(65, 1, -65), Vector3.new(-65, 1, -65) } do
		part(anomalies, "Anomaly", Vector3.new(4, 2, 4), CFrame.new(at))
	end
	return block
end
