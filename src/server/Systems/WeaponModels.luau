--!strict
-- Puts the weapon into a character's right hand, where everybody else sees it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Cosmetics = require(ReplicatedStorage.Shared.Models.Cosmetics)
local Rigs = require(ReplicatedStorage.Shared.Config.WeaponRigs)
local WeaponParts = require(ReplicatedStorage.Shared.Models.WeaponParts)

local NAME = "HeldWeapon"
local LEAN = math.rad(-35) -- a hand weapon leans forward in the raised hand

local WeaponModels = {}

-- Switches the torch on the held weapon, as everybody else sees it.
function WeaponModels.light(character: Instance, on: boolean)
	if not on then
		character:SetAttribute("Laser", nil)
	end
	local held = character:FindFirstChild(NAME)
	for _, child in (if held then held:GetDescendants() else {}) :: { Instance } do
		if child:IsA("SpotLight") then
			child.Enabled = on
		end
	end
end

function WeaponModels.hold(character: Instance, id: string?, mods: { [string]: string }?, lightOff: boolean?, charm: string?, skin: string?)
	character:SetAttribute("Laser", nil) -- the next gun may have none
	local old = character:FindFirstChild(NAME)
	if old then
		old:Destroy()
	end
	local hand = character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm")
	local rig = if id then Rigs[id] else nil
	if not id or not rig or not hand or not hand:IsA("BasePart") then
		return
	end
	local model = Instance.new("Model")
	model.Name = NAME
	model:SetAttribute("Weapon", id) -- other clients hold it by its rig
	-- The weapon points along the hand, so the client turns the wrist to aim it (see Models/SurvivorPose).
	local palm = hand:GetAttribute("Palm") -- the outfit's hand has fingers and says where a grip goes
	local grip = CFrame.new(if typeof(palm) == "Vector3" then palm else Vector3.new(0, -hand.Size.Y / 2, -0.1)) * CFrame.Angles(-math.pi / 2, 0, 0)
	if rig.grip == "Fist" then
		grip *= CFrame.Angles(LEAN, 0, 0)
	end
	local first: BasePart?
	for _, placed in WeaponParts.build(id, mods, false, skin) do
		local offset = grip * placed.at
		placed.part.Anchored = false
		placed.part.CFrame = hand.CFrame * offset
		local weld = Instance.new("Weld")
		weld.Part0 = hand
		weld.Part1 = placed.part
		weld.C0 = offset
		weld.Parent = placed.part
		placed.part.Parent = model
		first = first or placed.part
	end
	if first then
		local attachment = Instance.new("Attachment")
		attachment.Name = "Muzzle"
		attachment.Parent = first
		attachment.WorldCFrame = hand.CFrame * grip * CFrame.new(WeaponParts.muzzle(id, mods))
	end
	local beam = WeaponParts.point(id, mods, "beam")
	if beam and first and mods and mods.Tactical == "Flashlight" then
		WeaponParts.light(first, hand.CFrame * grip * CFrame.new(beam)).Enabled = not lightOff
	end
	if charm and first then
		for _, placed in Cosmetics.charm(charm, id) do
			local offset = grip * placed.at
			placed.part.Anchored = false
			placed.part.CFrame = hand.CFrame * offset
			local weld = Instance.new("Weld")
			weld.Part0 = hand
			weld.Part1 = placed.part
			weld.C0 = offset
			weld.Parent = placed.part
			placed.part.Parent = model
		end
	end
	model.Parent = character
end

return WeaponModels
