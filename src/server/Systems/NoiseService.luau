--!strict
-- Everything that can be heard goes through here. Mutants listen.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Game = require(ReplicatedStorage.Shared.Config.Game)

type Listener = (position: Vector3, studs: number) -> ()

local NoiseService = {}

local listeners: { Listener } = {}

function NoiseService.listen(fn: Listener)
	table.insert(listeners, fn)
end

function NoiseService.emit(position: Vector3, metres: number)
	for _, fn in listeners do
		fn(position, metres * Game.StudsPerMeter)
	end
end

return NoiseService
