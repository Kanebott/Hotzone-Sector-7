-- The outfit every player wears: 15 limbs whose joints meet, one face per mask. Without the uploaded models there is nothing to check yet.
-- OUTFIT=<file.rbxm> checks another file.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Check = require("./check")

local path = process.env.OUTFIT or "assets/character/StarterCharacter.rbxm"
if not fs.isFile(path) then
	print("outfit: waits for the uploaded models")
	return
end
local model = roblox.deserializeModel(fs.readFile(path))[1]
Check.equal(model.Name, "StarterCharacter", "name")
Check.equal(model.PrimaryPart and model.PrimaryPart.Name, "HumanoidRootPart", "primary part")
local humanoid = model:FindFirstChildOfClass("Humanoid")
Check.that(humanoid and humanoid.RigType.Name == "R15", "R15")
local floor = model.HumanoidRootPart.CFrame.Position.Y - model.HumanoidRootPart.Size.Y / 2 - humanoid.HipHeight
local limbs, lowest = 0, math.huge
for _, joint in model:GetDescendants() do
	if joint:IsA("Motor6D") then
		limbs += 1
		local a, b = joint.Part0, joint.Part1
		Check.that(b == joint.Parent, `{joint.Name} lies in its limb`)
		local pa, pb = (a.CFrame * joint.C0).Position, (b.CFrame * joint.C1).Position
		Check.that((pa - pb).Magnitude < 0.01, `{joint.Name} meets`)
		local name = joint.Name .. "RigAttachment"
		for _, part in { a, b } do
			local spot = part:FindFirstChild(name)
			Check.that(spot and ((part.CFrame * spot.CFrame).Position - pa).Magnitude < 0.01, `{name} of {part.Name} stands in the joint`)
		end
		lowest = math.min(lowest, b.CFrame.Position.Y - b.Size.Y / 2)
	end
end
Check.equal(limbs, 15, "limbs")
Check.that(math.abs(lowest - floor) < 0.12, `the soles touch the floor ({lowest - floor})`)
Check.that(model.RightHand.CFrame.Position.X > 0 and model.LeftHand.CFrame.Position.X < 0, "right is right for somebody who looks to -Z")
Check.that(model.RightFoot.CFrame.Position.Z - model.RightLowerLeg.CFrame.Position.Z < 0, "the toes point forward")
for _, name in { "FaceRag", "FaceT1", "FaceT2", "FaceT3" } do
	local face = model:FindFirstChild(name)
	Check.that(face ~= nil, name)
	Check.equal(face and face.Transparency, if name == "FaceRag" then 0 else 1, `{name} is shown or hidden`)
	Check.that(face and face:FindFirstChildOfClass("Weld").Part0 == model.Head, `{name} hangs on the head`)
end
Check.finish("outfit")
