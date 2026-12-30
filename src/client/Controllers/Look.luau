--!strict
-- Light and air of the place the player is in. The server only provides them (ReplicatedStorage.LookLobby and
-- LookBlock), because lobby and block can be in the same server and look different.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local State = require("./State")

local Look = {}

local objects: { Instance } = {}
local before: { [string]: any } = {}

local function clear()
	for _, object in objects do
		object:Destroy()
	end
	for name, value in before do
		(Lighting :: any)[name] = value
	end
	table.clear(objects)
	table.clear(before)
end

local function current(): string
	return State.scenery or if State.place == "Sector" then "LookBlock" else "LookLobby"
end

local function apply()
	clear()
	local folder = ReplicatedStorage:FindFirstChild(current())
	if not folder then
		return
	end
	for name, value in folder:GetAttributes() do
		local ok = pcall(function()
			before[name] = (Lighting :: any)[name];
			(Lighting :: any)[name] = value
		end)
		if not ok then
			warn(`[Look] Lighting has no property {name}, or the value has the wrong type`)
		end
	end
	for _, object in folder:GetChildren() do
		local copy = object:Clone()
		copy.Parent = Lighting
		table.insert(objects, copy)
	end
end

function Look.start()
	State.changed("place", apply)
	State.changed("scenery", apply)
	ReplicatedStorage.ChildAdded:Connect(function(child)
		if child.Name == current() then
			task.defer(apply) -- its children arrive with it
		end
	end)
	apply()
end

return Look
