--!strict
-- Grey stand-in for the depot, used while assets/lobby has no Depot7. Also the example for docs/LOBBY.md.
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

return function(): Model
	local model = Instance.new("Model")
	model.Name = "Placeholder"
	local geometry = Instance.new("Folder")
	geometry.Name = "Geometry"
	geometry.Parent = model
	local markers = Instance.new("Folder")
	markers.Name = "Markers"
	markers.Parent = model
	local function marker(kind: string, name: string, size: Vector3, cframe: CFrame)
		local folder: Instance = markers:FindFirstChild(kind) or Instance.new("Folder")
		folder.Name = kind
		folder.Parent = markers
		part(folder :: Folder, name, size, cframe)
	end

	part(geometry, "Floor", Vector3.new(168, 2, 96), CFrame.new(0, -1, 0))
	part(geometry, "Front", Vector3.new(168, 30, 2), CFrame.new(0, 15, 49))
	part(geometry, "Back", Vector3.new(168, 30, 2), CFrame.new(0, 15, -49))
	part(geometry, "Left", Vector3.new(2, 30, 96), CFrame.new(-85, 15, 0))
	part(geometry, "Right", Vector3.new(2, 30, 96), CFrame.new(85, 15, 0))
	for gate = 1, 4 do
		local x = -100 + gate * 40
		marker("Gates", tostring(gate), Vector3.new(16, 1, 12), CFrame.new(x, 0.5, -39))
		-- The front of a sign faces the hall.
		marker("Signs", tostring(gate), Vector3.new(18, 5, 0.4), CFrame.new(x, 18, -46) * CFrame.Angles(0, math.pi, 0))
	end
	for index = 1, 6 do
		marker("Spawns", "Spawn", Vector3.new(4, 1, 4), CFrame.new(-21 + index * 6, 0.5, 36))
		marker("Beds", "Bed", Vector3.new(4, 1, 4), CFrame.new(-70, 0.5, 6 + index * 5))
	end
	marker("Crate", "Crate", Vector3.new(9, 6, 6), CFrame.new(0, 3, -4))
	marker("Sell", "Counter", Vector3.new(4, 4, 8), CFrame.new(-70, 3, -7))
	marker("SellView", "Eye", Vector3.one * 0.2, CFrame.new(-68, 6, -7))
	marker("SellView", "Aim", Vector3.one * 0.2, CFrame.new(-77, 5, -7))
	marker("Buy", "Counter", Vector3.new(4, 4, 8), CFrame.new(-70, 3, -21))
	marker("BuyView", "Eye", Vector3.one * 0.2, CFrame.new(-68, 6, -21))
	marker("BuyView", "Aim", Vector3.one * 0.2, CFrame.new(-77, 5, -21))
	marker("Medic", "Medic", Vector3.new(4, 5, 4), CFrame.new(-68, 3, 18))
	marker("Lockers", "Lockers", Vector3.new(4, 5, 20), CFrame.new(76, 3, -13))
	marker("Arsenal", "Bench", Vector3.new(4, 4, 9), CFrame.new(76, 3, 32))
	marker("ArsenalGun", "Grip", Vector3.new(0.2, 0.2, 0.2), CFrame.new(79.6, 4.5, 32))
	return model
end
