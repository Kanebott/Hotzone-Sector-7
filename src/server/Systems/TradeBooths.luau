--!strict
-- The two trading booths: plain parts, so there is nothing to upload.
local TradeBooths = {}

local WOOD = Color3.fromRGB(96, 72, 50)
local METAL = Color3.fromRGB(58, 62, 60)
local CANVAS = Color3.fromRGB(72, 82, 56)
local SIGN = Color3.fromRGB(17, 18, 18)
local AMBER = Color3.fromRGB(217, 144, 47)
local SIDES = { Color3.fromRGB(70, 110, 140), Color3.fromRGB(110, 140, 70) }

local function part(parent: Instance, name: string, size: Vector3, cframe: CFrame, color: Color3, material: Enum.Material): Part
	local made = Instance.new("Part")
	made.Name = name
	made.Anchored = true
	made.Size = size
	made.CFrame = cframe
	made.Color = color
	made.Material = material
	made.TopSurface = Enum.SurfaceType.Smooth
	made.BottomSurface = Enum.SurfaceType.Smooth
	made.Parent = parent
	return made
end

local function write(on: BasePart, face: Enum.NormalId, text: string)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.FontFace = Font.new("rbxasset://fonts/families/RobotoCondensed.json", Enum.FontWeight.Bold)
	label.Text = text
	label.TextColor3 = AMBER
	label.TextScaled = true
	label.Parent = gui
	gui.Parent = on
end

-- `at` is the middle of the booth on the floor. Returns the booth and the two spots, A on -Z and B on +Z.
function TradeBooths.build(parent: Instance, number: number, at: CFrame, side: number): (Model, { BasePart })
	local model = Instance.new("Model")
	model.Name = `TradeBooth{number}`
	local function piece(name: string, x: number, y: number, z: number, w: number, h: number, d: number, color: Color3, material: Enum.Material): Part
		return part(model, name, Vector3.new(w, h, d), at * CFrame.new(x, y, z), color, material)
	end
	-- The counter, with a thick top and a metal band.
	piece("Counter", 0, 1.45, 0, 8, 2.9, 1.8, WOOD, Enum.Material.WoodPlanks)
	piece("Top", 0, 3.05, 0, 8.6, 0.3, 2.6, WOOD, Enum.Material.Wood)
	for _, z in { -0.95, 0.95 } do
		piece("Band", 0, 0.5, z, 8.1, 0.3, 0.12, METAL, Enum.Material.CorrodedMetal)
		piece("Band", 0, 2.4, z, 8.1, 0.3, 0.12, METAL, Enum.Material.CorrodedMetal)
	end
	piece("Ledger", -2.2, 3.3, 0, 1.6, 0.2, 1.1, SIGN, Enum.Material.Fabric)
	-- Four posts and a canvas roof.
	for _, x in { -4.6, 4.6 } do
		for _, z in { -3, 3 } do
			piece("Post", x, 4.6, z, 0.4, 9.2, 0.4, METAL, Enum.Material.CorrodedMetal)
		end
		piece("Rail", x, 9.2, 0, 0.3, 0.3, 6.4, METAL, Enum.Material.CorrodedMetal)
	end
	piece("Roof", 0, 9.55, 0, 10.4, 0.3, 7.4, CANVAS, Enum.Material.Fabric)
	local lamp = piece("Lamp", 0, 9.15, 0, 1.4, 0.4, 0.7, Color3.fromRGB(255, 214, 150), Enum.Material.Neon)
	lamp.CanCollide = false
	local light = Instance.new("PointLight")
	light.Color = lamp.Color
	light.Range = 12
	light.Brightness = 0.9
	light.Parent = lamp
	-- A sign over each side, read from where that trader stands.
	for index, z in { -3.75, 3.75 } do
		local sign = piece("Sign", 0, 8.6, z, 7, 1.5, 0.2, SIGN, Enum.Material.Metal)
		write(sign, if index == 1 then Enum.NormalId.Front else Enum.NormalId.Back, `TRADE BOOTH {number}`)
	end
	local spots: { BasePart } = {}
	for index, z in { -side, side } do
		local pad = piece("Pad", 0, 0.06, z, 4, 0.12, 3, SIDES[index], Enum.Material.DiamondPlate)
		pad.CanCollide = false
		local spot = piece(if index == 1 then "SpotA" else "SpotB", 0, 2.5, z, 1, 1, 1, SIGN, Enum.Material.Plastic)
		spot.Transparency = 1
		spot.CanCollide = false
		spot.CanQuery = false
		spot.CanTouch = false
		spots[index] = spot
	end
	model.Parent = parent
	return model, spots
end

return TradeBooths
