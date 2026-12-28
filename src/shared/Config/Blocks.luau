--!strict
-- The block pool. A block joins the pool as soon as assets/blocks contains a child with this id.
-- "Placeholder" is only used while no real block exists.
export type Block = { name: string, weight: number }

local Pool: { [string]: Block } = {
	ResidentialNorth = { name = "Residential Block North", weight = 1 },
	Hospital = { name = "Hospital", weight = 1 },
	Factory = { name = "Red Star Factory", weight = 1 },
	School = { name = "School No. 7", weight = 1 },
	Station = { name = "Train Station", weight = 1 },
	Market = { name = "Market Square", weight = 1 },
	Military = { name = "Military Camp", weight = 1 },
	Sewers = { name = "Sewers", weight = 1 },
	Placeholder = { name = "Test Block", weight = 0 },
}

return table.freeze({ Pool = Pool, Fallback = "Placeholder" })
