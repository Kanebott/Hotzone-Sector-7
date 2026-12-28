--!strict
-- The only door for client input: argument checks and rate limits run before any handler.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Net = require(Shared.Net)
local Remotes = require(Shared.Net.Remotes)
local Guard = require(Shared.Logic.Guard)

local NetService = {}

local limiters: { [Player]: { [string]: (number) -> boolean } } = {}

local function allowed(player: Player, name: string, ...: any): boolean
	local def = Remotes[name]
	local own = limiters[player]
	if not own then
		if player.Parent ~= Players then
			return false
		end
		own = {}
		limiters[player] = own
	end
	if not own[name] then
		local limit = def.limit :: { calls: number, per: number }
		own[name] = Guard.limiter(limit.calls, limit.per)
	end
	return own[name](os.clock()) and Guard.args(def.args :: { string }, ...)
end

-- A handler for a RemoteFunction returns (ok, code). Handlers for events return nothing.
function NetService.on(name: string, handler: (player: Player, ...any) -> ...any)
	if Remotes[name].class == "RemoteFunction" then
		Net.func(name).OnServerInvoke = function(player: Player, ...: any): ...any
			if not allowed(player, name, ...) then
				return false, "Busy"
			end
			return handler(player, ...)
		end
	else
		Net.event(name).OnServerEvent:Connect(function(player: Player, ...: any)
			if allowed(player, name, ...) then
				handler(player, ...)
			end
		end)
	end
end

function NetService.send(player: Player, name: string, payload: any)
	Net.event(name):FireClient(player, payload)
end

function NetService.sendAll(name: string, payload: any)
	Net.event(name):FireAllClients(payload)
end

Players.PlayerRemoving:Connect(function(player)
	limiters[player] = nil
end)

return NetService
