--!strict
-- Where the squad mates of this raid are, for the maps. Sent by the server: far characters are not streamed in.
local NetService = require(script.Parent.Parent.Services.NetService)
local Runs = require(script.Parent.Runs)

local MateService = {}

function MateService.send()
	for player, run in Runs.all() do
		if run.squad and run.spawned and run.open then
			local mates = {}
			for other, theirs in Runs.all() do
				if other ~= player and theirs.squad == run.squad and theirs.spawned and theirs.open and theirs.humanoid.Health > 0 then
					table.insert(mates, { userId = other.UserId, position = theirs.root.Position, look = theirs.root.CFrame.LookVector })
				end
			end
			NetService.send(player, "MateSync", mates)
		end
	end
end

return MateService
