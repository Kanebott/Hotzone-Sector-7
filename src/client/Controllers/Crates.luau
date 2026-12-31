--!strict
-- Swings up the lid of a loot crate somebody has searched. The server only tags the crate; its lid is looks and blocks nothing.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Rigs = require(ReplicatedStorage.Shared.Config.CrateRigs)

local TAG = "OpenCrate"
local SECONDS = 0.7
local TURN = Vector3.new(-78, 0, 0) -- degrees
local HINGE = Vector3.new(0, 0.86, -1.42) -- from the middle of the crate's box; assets/source/map/lootcrate.py

type Moving = { hinge: CFrame, turn: Vector3, parts: { [BasePart]: CFrame }, passed: number }

local Crates = {}

local moving: { [Instance]: Moving } = {}

local function open(crate: Instance)
	local box = if crate:IsA("Model") then crate.PrimaryPart else nil
	local lid = crate:FindFirstChild("Lid")
	if not box or not lid or moving[crate] then
		return
	end
	local rig = Rigs[crate:GetAttribute("Type") :: string] -- one of the special crates
	local hinge = box.CFrame * CFrame.new(if rig then rig.hinge - rig.middle else HINGE)
	local parts = {}
	for _, part in lid:GetDescendants() do
		if part:IsA("BasePart") then
			parts[part] = hinge:ToObjectSpace(part.CFrame)
		end
	end
	moving[crate] = { hinge = hinge, turn = if rig then rig.turn else TURN, parts = parts, passed = 0 }
end

function Crates.start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(open)
	for _, crate in CollectionService:GetTagged(TAG) do
		open(crate)
	end
end

function Crates.update(dt: number)
	for crate, lid in moving do
		lid.passed += dt
		local t = math.min(1, lid.passed / SECONDS)
		local turn = lid.turn * math.rad(1 - (1 - t) ^ 3)
		local turned = lid.hinge * CFrame.Angles(turn.X, turn.Y, turn.Z)
		for part, offset in lid.parts do
			part.CFrame = turned * offset
		end
		if t >= 1 then
			moving[crate] = nil
		end
	end
end

return Crates
