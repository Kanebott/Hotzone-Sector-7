--!strict
-- The own microphone of Roblox voice chat. The engine does the proximity part (voices come from the characters and
-- fade with distance, see VoiceChatService in default.project.json); this only mutes and unmutes and says which it is.
local Players = game:GetService("Players")

local State = require("./State")

local player = Players.LocalPlayer

local Voice = {}

-- The engine makes one under the player, for those who may use voice chat.
local device: AudioDeviceInput? = nil
local watching: RBXScriptConnection? = nil

local function publish()
	State.set("voice", if not device then "off" elseif device.Muted then "muted" else "live")
end

local function watch()
	local found = player:FindFirstChildOfClass("AudioDeviceInput")
	if found ~= device then
		if watching then
			watching:Disconnect()
			watching = nil
		end
		device = found
		if found then
			-- Also follows the microphone button of Roblox's own top bar.
			watching = found:GetPropertyChangedSignal("Muted"):Connect(publish)
		end
	end
	publish()
end

function Voice.toggle()
	if device then
		device.Muted = not device.Muted
		publish()
	end
end

function Voice.start()
	player.ChildAdded:Connect(watch)
	player.ChildRemoved:Connect(watch)
	watch()
end

return Voice
