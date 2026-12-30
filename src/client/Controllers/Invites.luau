--!strict
-- Roblox's own window for inviting friends into this server.
local Players = game:GetService("Players")
local SocialService = game:GetService("SocialService")

local Components = require("../UI/Components")
local Theme = require("../UI/Theme")

local Invites = {}

-- Yields: Roblox is asked first whether this player may invite at all.
function Invites.open()
	local me = Players.LocalPlayer
	local asked, can = pcall(function()
		return SocialService:CanSendGameInviteAsync(me)
	end)
	local shown = asked and can and pcall(function()
		SocialService:PromptGameInvite(me)
	end)
	if not shown then
		Components.toast("Inviting is not possible right now", Theme.Yellow)
	end
end

return Invites
