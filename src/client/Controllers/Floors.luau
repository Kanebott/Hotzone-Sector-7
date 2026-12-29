--!strict
-- What the player walks on. The solid shapes of the maps are plain invisible boxes, so the floor is read from the
-- visible meshes instead: the flat ones are remembered with their size as they stream in, and looked up by position.
local CELL = 24 -- studs
local THICKEST = 1.6 -- studs; a floor mesh is flat, walls and furniture are not
local SMALLEST = 1.5
local STEP = 0.7 -- how far the feet may be above or below it

export type Surface = "Hard" | "Wood" | "Soft" | "Ground" | "Metal" | "Water"
type Floor = { cframe: CFrame, x: number, z: number, thick: number, surface: Surface, detail: boolean }

-- By the first word of the mesh name, which is the picture on it (assets/source/map/export.py).
local SURFACES: { [string]: Surface } = {
	Parquet = "Wood", Wood = "Wood", Sheet = "Soft", Ground = "Ground", Leaf = "Ground", Rust = "Metal", Water = "Water", Puddle = "Water",
	Tiles = "Hard", Concrete = "Hard", Asphalt = "Hard", Walk = "Hard", Stone = "Hard", Felt = "Hard",
}
-- These also make skirting boards, rails and pipes, whose size covers a whole room. They only count without a real floor.
local DETAIL = { Wood = true, Rust = true, Puddle = true, Leaf = true }

local MATERIALS: { [string]: Surface } = {
	Wood = "Wood", WoodPlanks = "Wood", Fabric = "Soft", Carpet = "Soft", Leather = "Soft",
	Grass = "Ground", LeafyGrass = "Ground", Ground = "Ground", Mud = "Ground", Sand = "Ground", Snow = "Ground",
	Metal = "Metal", CorrodedMetal = "Metal", DiamondPlate = "Metal", Foil = "Metal", Water = "Water",
}

local Floors = {}

local cells: { [number]: { Floor } } = {}

local function key(x: number, z: number): number
	return (x // CELL) * 4096 + z // CELL
end

function Floors.clear()
	table.clear(cells)
end

function Floors.add(name: string, cframe: CFrame, size: Vector3)
	local picture = string.match(name, "^%a+") or ""
	local surface = SURFACES[picture]
	if not surface or size.Y > THICKEST or size.X < SMALLEST or size.Z < SMALLEST or math.abs(cframe.UpVector.Y) < 0.98 then
		return
	end
	local floor: Floor =
		{ cframe = cframe, x = size.X / 2, z = size.Z / 2, thick = size.Y / 2, surface = surface :: Surface, detail = DETAIL[picture] == true }
	local right, look = cframe.RightVector, cframe.LookVector
	local reachX = math.abs(right.X) * floor.x + math.abs(look.X) * floor.z
	local reachZ = math.abs(right.Z) * floor.x + math.abs(look.Z) * floor.z
	for x = (cframe.X - reachX) // CELL, (cframe.X + reachX) // CELL do
		for z = (cframe.Z - reachZ) // CELL, (cframe.Z + reachZ) // CELL do
			local index = x * 4096 + z
			cells[index] = cells[index] or {}
			table.insert(cells[index], floor)
		end
	end
end

-- The smallest floor under the feet: a rug before the parquet it lies on.
function Floors.at(feet: Vector3): Surface?
	local best: Floor?
	local near: { Floor } = cells[key(feet.X, feet.Z)] or {}
	for _, floor in near do
		local at = floor.cframe:PointToObjectSpace(feet)
		if math.abs(at.X) <= floor.x and math.abs(at.Z) <= floor.z and math.abs(at.Y) <= floor.thick + STEP then
			if
				not best
				or best.detail and not floor.detail
				or best.detail == floor.detail and floor.x * floor.z < best.x * best.z
			then
				best = floor
			end
		end
	end
	return if best then best.surface else nil
end

function Floors.under(root: BasePart, humanoid: Humanoid): Surface
	local feet = root.Position - Vector3.new(0, root.Size.Y / 2 + (humanoid.HipHeight or 2), 0)
	local material = humanoid.FloorMaterial
	return Floors.at(feet) or (material and MATERIALS[material.Name]) or "Hard"
end

-- Follows one map while its pieces stream in.
local watching: { RBXScriptConnection } = {}
function Floors.watch(block: Instance?)
	for _, connection in watching do
		connection:Disconnect()
	end
	table.clear(watching)
	Floors.clear()
	if not block then
		return
	end
	local seen: { [Instance]: boolean } = setmetatable({}, { __mode = "k" }) :: any
	local function see(object: Instance)
		if object:IsA("MeshPart") and not seen[object] then
			seen[object] = true
			Floors.add(object.Name, object.CFrame, object.Size)
		end
	end
	table.insert(watching, block.DescendantAdded:Connect(see))
	for index, object in block:GetDescendants() do
		see(object)
		if index % 2000 == 0 then
			task.wait()
		end
	end
end

return Floors
