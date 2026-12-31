--!strict
-- The night vision goggles on a head, for everybody to see. The model is ReplicatedStorage.Gear.NightVision (PrimaryPart
-- "Mount" at the middle of the head, looking -Z); without it, simple parts stand in.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local NAME = "NightVisionGoggles"

local Goggles = {}

local function part(name: string, size: Vector3, at: Vector3, color: Color3, parent: Instance): Part
	local new = Instance.new("Part")
	new.Name = name
	new.Size = size
	new.CFrame = CFrame.new(at)
	new.Color = color
	new.Material = Enum.Material.SmoothPlastic
	new.Parent = parent
	return new
end

local function placeholder(width: number): Model
	local model = Instance.new("Model")
	local mount = part("Mount", Vector3.new(0.1, 0.1, 0.1), Vector3.zero, Color3.new(), model)
	mount.Transparency = 1
	model.PrimaryPart = mount
	local dark = Color3.fromRGB(34, 38, 30)
	part("Strap", Vector3.new(width * 1.06, 0.14, width * 1.06), Vector3.new(0, 0.18, 0), dark, model)
	part("Box", Vector3.new(width * 0.8, 0.34, 0.24), Vector3.new(0, 0.18, -width * 0.56), dark, model)
	for _, side in { -1, 1 } do
		part("Tube", Vector3.new(0.24, 0.24, 0.3), Vector3.new(side * 0.2, 0.18, -width * 0.56 - 0.24), dark, model)
		local lens = part("Lens", Vector3.new(0.18, 0.18, 0.04), Vector3.new(side * 0.2, 0.18, -width * 0.56 - 0.4), Color3.fromRGB(80, 255, 110), model)
		lens.Material = Enum.Material.Neon
	end
	return model
end

-- Puts the goggles on the character's head, or takes them off.
function Goggles.wear(character: Instance, worn: boolean)
	local old = character:FindFirstChild(NAME)
	if (old ~= nil) == worn then
		return
	end
	if old then
		old:Destroy()
		return
	end
	local head = character:FindFirstChild("Head")
	if not head or not head:IsA("BasePart") then
		return
	end
	local gear = ReplicatedStorage:FindFirstChild("Gear")
	local made = gear and gear:FindFirstChild("NightVision")
	local model = if made and made:IsA("Model") and made.PrimaryPart then made:Clone() else placeholder(head.Size.X)
	model.Name = NAME
	local mount = model.PrimaryPart :: BasePart
	local from = mount.CFrame
	for _, child in model:GetDescendants() do
		if child:IsA("BasePart") then
			local offset = from:ToObjectSpace(child.CFrame)
			child.Anchored = false
			child.Massless = true
			child.CanCollide, child.CanQuery, child.CanTouch = false, false, false
			child.CFrame = head.CFrame * offset
			local weld = Instance.new("Weld")
			weld.Part0 = head
			weld.Part1 = child
			weld.C0 = offset
			weld.Parent = child
		end
	end
	model.Parent = character
end

return Goggles
