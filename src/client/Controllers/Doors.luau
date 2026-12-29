--!strict
-- Swings doors in front of the player's eyes. The server puts them in the same place when the time is over.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Noise = require(ReplicatedStorage.Shared.Config.Noise)
local Types = require(ReplicatedStorage.Shared.Types)
local Sfx = require("./Sfx")

type Moving = {
	leaf: BasePart,
	closed: CFrame,
	parts: { { part: BasePart, offset: CFrame } },
	from: number,
	to: number,
	passed: number,
	seconds: number,
	quiet: boolean,
}

local Doors = {}

local moving: { [Instance]: Moving } = {}

local function sound(leaf: BasePart, view: Types.DoorView)
	if view.quiet then
		Sfx.play(if view.open then "DoorSlow" else "DoorShut", { at = leaf, metres = Noise.DoorSlow, volume = 1.6 })
	else
		Sfx.play(if view.open then "DoorFast" else "DoorSlam", { at = leaf, metres = Noise.DoorFast })
	end
end

function Doors.start()
	Net.event("DoorMove").OnClientEvent:Connect(function(view: Types.DoorView)
		local model = view.model
		local leaf = model and model.PrimaryPart
		if not model or not leaf then
			return -- not streamed in
		end
		local old = if view.open then 0 else math.rad(view.swing)
		local hinge = leaf.CFrame * CFrame.new(-leaf.Size.X / 2, 0, 0)
		local parts = {}
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				table.insert(parts, { part = part, offset = hinge:ToObjectSpace(part.CFrame) })
			end
		end
		leaf.CanCollide = false -- the server turns it on again
		moving[model] = {
			leaf = leaf,
			closed = hinge * CFrame.Angles(0, -old, 0),
			parts = parts,
			from = old,
			to = if view.open then math.rad(view.swing) else 0,
			passed = 0,
			seconds = view.seconds,
			quiet = view.quiet,
		}
		sound(leaf, view)
	end)
end

function Doors.update(dt: number)
	for model, door in moving do
		door.passed += dt
		local t = math.clamp(door.passed / door.seconds, 0, 1)
		-- Slowly it starts and ends gently, thrown open it flies and brakes at the end.
		local eased = if door.quiet then t * t * (3 - 2 * t) else 1 - (1 - t) ^ 3
		local hinge = door.closed * CFrame.Angles(0, door.from + (door.to - door.from) * eased, 0)
		for _, entry in door.parts do
			entry.part.CFrame = hinge * entry.offset
		end
		if t >= 1 then
			moving[model] = nil
		end
	end
end

return Doors
