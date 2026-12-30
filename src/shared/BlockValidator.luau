--!strict
-- Checks a block model against docs/BLOCKS.md. Returns the problems as text; an empty list means it is fine.
local Blocks = require("./Config/Blocks")
local Containers = require("./Config/Containers")
local Anomalies = require("./Config/Anomalies")
local Extraction = require("./Config/Extraction")
local Mutants = require("./Config/Mutants")

local MINIMUM: { [string]: number } = { PlayerSpawns = 6, Containers = 10, RadZones = 4, Anomalies = 4, Extractions = 2 }

return function(block: Instance): { string }
	local problems = {}
	local function check(ok: any, text: string)
		if not ok then
			table.insert(problems, `{block.Name}: {text}`)
		end
	end

	check(Blocks.Pool[block.Name], "name is not an id from Config/Blocks")
	local markers = block:FindFirstChild("Markers")
	if not markers then
		check(false, "folder Markers is missing")
		return problems
	end

	for name, minimum in if block.Name == "Training" then {} else MINIMUM do
		local folder = markers:FindFirstChild(name)
		local count = if folder then #folder:GetChildren() else 0
		check(count >= minimum, `Markers/{name} has {count} markers, needs at least {minimum}`)
	end

	for _, folder in markers:GetChildren() do
		for index, marker in folder:GetChildren() do
			local where = `Markers/{folder.Name}/{marker.Name} (#{index})`
			local isModel = (folder.Name == "Containers" or folder.Name == "Doors") and marker:IsA("Model")
			check(isModel or folder.Name ~= "Doors" and marker:IsA("BasePart"), `{where} must be a {if folder.Name == "Doors" then "Model" else "Part"}`)
			if isModel then
				check((marker :: Model).PrimaryPart, `{where} needs a PrimaryPart`)
			end
			local type = marker:GetAttribute("Type")
			if folder.Name == "Containers" then
				check(type and Containers.Types[type :: string], `{where} has unknown Type "{type}"`)
			elseif folder.Name == "Anomalies" then
				check(type == nil or Anomalies.Types[type :: string], `{where} has unknown Type "{type}"`)
			elseif folder.Name == "MutantSpawns" then
				check(type == nil or Mutants.Types[type :: string], `{where} has unknown Type "{type}"`)
			elseif folder.Name == "Extractions" then
				local kind = marker:GetAttribute("Kind")
				check(kind and (Extraction.Kinds :: any)[kind], `{where} has unknown Kind "{kind}"`)
			elseif folder.Name == "RadZones" then
				local bias = marker:GetAttribute("Bias")
				check(bias == nil or bias == "Hot" or bias == "Cold", `{where} has unknown Bias "{bias}"`)
			end
		end
	end
	return problems
end
