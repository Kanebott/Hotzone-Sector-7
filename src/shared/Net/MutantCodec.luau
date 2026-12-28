--!strict
-- Packs the mutants near a player into 12 bytes each, because unreliable remotes are limited to about 1000 bytes.
local Mutants = require("../Config/Mutants")

export type View = { id: number, type: string, state: string, health: number, position: Vector3, yaw: number }

local SIZE = 12
local MAX = 60
local TAU = 2 * math.pi

local Codec = {}

function Codec.pack(list: { View }): buffer
	local count = math.min(#list, MAX)
	local data = buffer.create(count * SIZE)
	for index = 1, count do
		local view = list[index]
		local at = (index - 1) * SIZE
		buffer.writeu16(data, at, view.id % 65536)
		buffer.writeu8(data, at + 2, table.find(Mutants.Order, view.type) :: number)
		buffer.writeu8(data, at + 3, table.find(Mutants.States, view.state) :: number)
		-- 0.1 stud steps reach 3200 studs from the origin.
		buffer.writei16(data, at + 4, math.clamp(math.round(view.position.X * 10), -32768, 32767))
		buffer.writei16(data, at + 6, math.clamp(math.round(view.position.Y * 10), -32768, 32767))
		buffer.writei16(data, at + 8, math.clamp(math.round(view.position.Z * 10), -32768, 32767))
		buffer.writeu8(data, at + 10, math.floor(view.yaw % TAU / TAU * 255 + 0.5))
		buffer.writeu8(data, at + 11, math.ceil(math.clamp(view.health, 0, 1) * 255))
	end
	return data
end

function Codec.unpack(data: buffer): { View }
	local list = {}
	for index = 1, buffer.len(data) // SIZE do
		local at = (index - 1) * SIZE
		list[index] = {
			id = buffer.readu16(data, at),
			type = Mutants.Order[buffer.readu8(data, at + 2)],
			state = Mutants.States[buffer.readu8(data, at + 3)],
			position = Vector3.new(
				buffer.readi16(data, at + 4) / 10,
				buffer.readi16(data, at + 6) / 10,
				buffer.readi16(data, at + 8) / 10
			),
			yaw = buffer.readu8(data, at + 10) / 255 * TAU,
			health = buffer.readu8(data, at + 11) / 255,
		}
	end
	return list
end

return Codec
