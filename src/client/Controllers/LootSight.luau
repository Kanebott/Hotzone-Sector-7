--!strict
-- A container that cannot be seen has no prompt, so nothing gives it away through a wall.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sight = require(ReplicatedStorage.Shared.Logic.Sight)
local State = require("./State")

local TAG = "Loot"
local EVERY = 0.1
local MARGIN = 8 -- studs outside the reach of a prompt it is already looked at
local EYE = Vector3.new(0, 1.5, 0) -- above the root part, as on the server

local LootSight = {}

local elapsed = 0

local function hide(prompt: Instance)
	(prompt :: ProximityPrompt).Enabled = false
end

function LootSight.start()
	-- Hidden until it was seen: nothing flashes up as it streams in.
	CollectionService:GetInstanceAddedSignal(TAG):Connect(hide)
	for _, prompt in CollectionService:GetTagged(TAG) do
		hide(prompt)
	end
end

function LootSight.update(dt: number)
	elapsed += dt
	local root = State.root()
	if elapsed < EVERY or not root then
		return
	end
	elapsed = 0
	local characters: { Instance } = {}
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(characters, player.Character)
		end
	end
	for _, instance in CollectionService:GetTagged(TAG) do
		local prompt = instance :: ProximityPrompt
		local part = prompt.Parent
		if
			part
			and part:IsA("BasePart")
			and (part.Position - root.Position).Magnitude <= prompt.MaxActivationDistance + MARGIN
		then
			prompt.Enabled = Sight.sees(part, root.Position + EYE, characters)
		end
	end
end

return LootSight
