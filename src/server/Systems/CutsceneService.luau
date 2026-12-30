--!strict
-- Times the journey's cutscenes (Config/Cutscenes). The client moves its own camera; the server only says which one
-- and holds the departure or the deployment until it is over. Both functions yield.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Cutscenes = require(ReplicatedStorage.Shared.Config.Cutscenes)
local NetService = require(script.Parent.Parent.Services.NetService)

local CutsceneService = {}

-- The way out of the hall through a gate.
function CutsceneService.leave(players: { Player }, gate: number)
	local scene = Cutscenes.Leave[gate]
	if not scene then
		return
	end
	for _, player in players do
		NetService.send(player, "Cutscene", { kind = "Leave", gate = gate })
	end
	task.wait(Cutscenes.seconds(scene))
end

-- Over the loaded block, before the players are deployed into it. Without a character nothing streams, so the block
-- is streamed around the first view for as long as the camera looks at it.
function CutsceneService.map(players: { Player }, block: string?)
	local scene = block and Cutscenes.Maps[block]
	if not scene then
		return
	end
	local focus = Instance.new("Part")
	focus.Name = "CutsceneFocus"
	focus.Anchored = true
	focus.CanCollide = false
	focus.CanQuery = false
	focus.CanTouch = false
	focus.Transparency = 1
	focus.Position = scene.shots[1].look
	focus.Parent = workspace
	for _, player in players do
		if player.Parent == Players then
			player.ReplicationFocus = focus
			NetService.send(player, "Cutscene", { kind = "Map", block = block })
		end
	end
	task.wait(Cutscenes.seconds(scene))
	for _, player in players do
		if player.Parent == Players then
			player.ReplicationFocus = nil :: any
		end
	end
	focus:Destroy()
end

return CutsceneService
