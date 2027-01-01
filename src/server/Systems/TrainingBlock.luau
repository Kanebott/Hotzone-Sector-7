--!strict
-- Turns a copy of a normal map into the training ground: the same place, but only one corner of it is in use.
-- Everything stands in the flat south-east corner of School No. 7, around the truck. The crate is in the corner of a
-- small ruin that is open to the west, where the truck is, so the anomaly and the mutant are on that side.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Tutorial = require(ReplicatedStorage.Shared.Config.Tutorial)

-- Containers of the map that stay usable, and what is always in them ("id:count").
local LOOT: { [string]: string } = {
	Crate153 = "OldBanknotes:3,SilverWatch:1,ScrapMetal:2",
	AmmoBox152 = "AmmoBoltRifle:5,Bandage:2",
}

return function(block: Model)
	local markers = block:FindFirstChild("Markers") :: Instance
	local geometry = block:FindFirstChild("Geometry") or block

	local function clear(name: string): Instance
		local folder = markers:FindFirstChild(name)
		if not folder then
			folder = Instance.new("Folder");
			(folder :: Instance).Name = name;
			(folder :: Instance).Parent = markers
		end
		for _, child in (folder :: Instance):GetChildren() do
			child:Destroy()
		end
		return folder :: Instance
	end
	local function mark(folder: Instance, name: string, size: Vector3, at: CFrame): Part
		local part = Instance.new("Part")
		part.Name = name
		part.Anchored = true
		part.Size = size
		part.CFrame = at
		part.Parent = folder
		return part
	end

	-- The other containers stay where they are, as scenery.
	for _, container in (markers:FindFirstChild("Containers") :: Instance):GetChildren() do
		local loot = LOOT[container.Name]
		if loot then
			container:SetAttribute("Loot", loot)
		else
			container.Parent = geometry
		end
	end
	for _, exit in (markers:FindFirstChild("Extractions") :: Instance):GetChildren() do
		if exit:GetAttribute("Kind") ~= "Truck" then
			exit:Destroy()
		end
	end
	clear("MutantSpawns") -- TutorialService brings the only one
	clear("Entrances")

	local start = Vector3.new(472, 0.7, -395)
	mark(clear("PlayerSpawns"), "Start", Vector3.new(4, 1, 4), CFrame.lookAt(start, Vector3.new(462, 0.7, -470)))
	local zone = mark(clear("RadZones"), "Bus Stop", Vector3.new(44, 20, 44), CFrame.new(400, 8, -400))
	zone:SetAttribute("Level", "Yellow")
	local anomaly = mark(clear("Anomalies"), "Anomaly", Vector3.new(4, 4, 4), CFrame.new(428, 3, -480))
	anomaly:SetAttribute("Type", "Electric")
	anomaly:SetAttribute("Artifact", false)

	-- Places only TutorialService knows.
	local guide = clear("Guide")
	mark(guide, "Walk", Vector3.new(2, 2, 2), CFrame.new(462, 2, -470))
	mark(guide, "Mutant", Vector3.new(2, 2, 2), CFrame.new(404, 2, -462))
	block.Name = Tutorial.Block
end
