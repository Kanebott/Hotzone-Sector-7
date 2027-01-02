--!strict
-- The bag dropped items lie in: one plain invisible box that players search, with the model inside it.
-- The model is assets/crates/DropBag.rbxm, its measures are in Config/BagRig.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Rig = require(ReplicatedStorage.Shared.Config.BagRig)

local DropBag = {}

local function still(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
end

-- `floor`: the spot on the ground, its up is the way the ground faces. Not in the world yet.
function DropBag.make(floor: CFrame): BasePart
	local hit = Instance.new("Part")
	hit.Name = "Bag"
	hit.Size = Rig.body.size
	hit.CFrame = floor * CFrame.new(Rig.body.at)
	hit.Transparency = 1
	hit.CastShadow = false
	still(hit)
	local art = ReplicatedStorage:FindFirstChild("DropBag")
	local pieces: { [string]: { size: Vector3, at: Vector3 } } = { Body = Rig.body, Gear = Rig.gear, Glow = Rig.glow }
	for name, piece in pieces do
		local mesh = art and art:FindFirstChild(name)
		local part: BasePart
		local turn = CFrame.identity
		if mesh then
			part = mesh:Clone() :: BasePart
			turn = part.CFrame.Rotation -- Studio turns imported meshes half round; the file turns them back
		else
			-- Plain shapes until the model is uploaded.
			part = Instance.new("Part")
			part.Size = piece.size
			part.Color = Color3.fromRGB(106, 102, 76)
			part.Material = Enum.Material.Fabric
		end
		part.Name = name
		still(part)
		part.CFrame = floor * CFrame.new(piece.at) * turn
		if name == "Glow" then
			part.Material = Enum.Material.Neon
			part.Color = Rig.light
			part.CastShadow = false
			local light = Instance.new("PointLight") -- so it is found again in the dark
			light.Color = Rig.light
			light.Range = 7
			light.Brightness = 0.9
			light.Shadows = false
			light.Parent = part
		end
		part.Parent = hit
	end
	return hit
end

-- Gear sticks out of the opening as long as something is in the bag.
function DropBag.show(bag: BasePart, full: boolean)
	local gear = bag:FindFirstChild("Gear")
	if gear and gear:IsA("BasePart") then
		gear.Transparency = if full then 0 else 1
		gear.CastShadow = full
	end
end

return DropBag
