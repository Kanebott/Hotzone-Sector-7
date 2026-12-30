--!strict
-- The block pool. A block joins the pool as soon as assets/blocks contains a child with this id.
-- "Placeholder" is only used while no real block exists.
export type Block = { name: string, weight: number, danger: number } -- danger: level in Danger.luau

local Pool: { [string]: Block } = {
	ResidentialNorth = { name = "Residential Block North", weight = 1, danger = 1 },
	Hospital = { name = "Hospital", weight = 1, danger = 4 },
	Factory = { name = "Red Star Factory", weight = 1, danger = 3 },
	School = { name = "School No. 7", weight = 1, danger = 1 },
	Station = { name = "Train Station", weight = 1, danger = 2 },
	Market = { name = "Market Square", weight = 1, danger = 2 },
	Military = { name = "Military Camp", weight = 1, danger = 4 },
	Sewers = { name = "Sewers", weight = 1, danger = 3 },
	Training = { name = "Training Ground", weight = 0, danger = 1 }, -- a corner of the school, only for the tutorial
	Placeholder = { name = "Test Block", weight = 0, danger = 1 },
}

-- The danger level of the block that this instance is part of.
local function dangerOf(instance: Instance?): number
	local current = instance
	while current do
		local block = Pool[current.Name]
		if block then
			return block.danger
		end
		current = current.Parent
	end
	return 1
end

return table.freeze({ Pool = Pool, Fallback = "Placeholder", dangerOf = dangerOf })
