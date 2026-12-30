--!strict
-- Name tags over squad mates, visible through walls.
local Players = game:GetService("Players")

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Squads = require(ReplicatedStorage.Shared.Config.Squads)
local Theme = require("../UI/Theme")

local EVERY = 0.5

local Mates = {}

local me = Players.LocalPlayer
local tags: { [Player]: BillboardGui } = {}
local elapsed = 0

-- The colour of a mate's arrow, tag and name.
function Mates.color(player: Player?): Color3
	local index = player and player:GetAttribute("SquadColor") :: number?
	return Squads.Colors[index or 1] or Squads.Colors[1]
end

function Mates.name(player: Player?): string
	return if player then player.DisplayName else ""
end

local function tag(player: Player, head: BasePart)
	local old = tags[player]
	if old then
		old.Adornee = head
		local label = old:FindFirstChildOfClass("TextLabel") :: TextLabel
		label.TextColor3 = Mates.color(player)
	else
		local gui = Instance.new("BillboardGui")
		gui.Name = "SquadTag"
		gui.Size = UDim2.fromOffset(120, 20)
		gui.StudsOffsetWorldSpace = Vector3.new(0, 2.4, 0)
		gui.AlwaysOnTop = true
		gui.ResetOnSpawn = false
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.fromScale(1, 1)
		label.Font = Theme.Bold
		label.TextSize = 13
		label.TextColor3 = Mates.color(player)
		label.TextStrokeTransparency = 0.3
		label.Text = `▼ {player.DisplayName}`
		label.Parent = gui
		gui.Parent = me:WaitForChild("PlayerGui")
		gui.Adornee = head
		tags[player] = gui
	end
end

function Mates.update(dt: number)
	elapsed += dt
	if elapsed < EVERY then
		return
	end
	elapsed = 0
	local squad = me:GetAttribute("Squad")
	for player, gui in table.clone(tags) do
		if not squad or player.Parent ~= Players or player:GetAttribute("Squad") ~= squad then
			gui:Destroy()
			tags[player] = nil
		end
	end
	if squad then
		for _, player in Players:GetPlayers() do
			local head = player.Character and player.Character:FindFirstChild("Head") :: BasePart?
			if player ~= me and head and player:GetAttribute("Squad") == squad then
				tag(player, head)
			end
		end
	end
end

return Mates
