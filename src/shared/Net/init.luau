--!strict
-- Every remote in the game. The server creates them at start (NetService); the client only looks them up here.
-- Client -> server remotes list their argument checks and a rate limit (calls per seconds).
local RunService = game:GetService("RunService")
local Remotes = require("@self/Remotes")

local Net = {}

local FOLDER = "Remotes"

local function folder(): Folder
	local parent = script.Parent :: Instance
	if RunService:IsServer() then
		local existing = parent:FindFirstChild(FOLDER)
		if existing then
			return existing :: Folder
		end
		local created = Instance.new("Folder")
		created.Name = FOLDER
		for name, def in Remotes do
			local remote = Instance.new(def.class)
			remote.Name = name
			remote.Parent = created
		end
		created.Parent = parent
		return created
	end
	return parent:WaitForChild(FOLDER) :: Folder
end

function Net.event(name: string): RemoteEvent
	assert(Remotes[name] and Remotes[name].class ~= "RemoteFunction", name)
	return folder():WaitForChild(name) :: any
end

function Net.func(name: string): RemoteFunction
	assert(Remotes[name] and Remotes[name].class == "RemoteFunction", name)
	return folder():WaitForChild(name) :: any
end

return Net
