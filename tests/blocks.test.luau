-- Validates every block in assets/blocks against docs/BLOCKS.md.
local fs = require("@lune/fs")
local process = require("@lune/process")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Check = require("./check")
local World = require("./world")

World.mount(process.args[1])
local validate = World.side(true)(World.game:GetService("ReplicatedStorage").Shared.BlockValidator)

for _, file in fs.readDir("assets/blocks") do
	local path = `assets/blocks/{file}`
	local id = file:match("^(.+)%.rbxmx?$")
	local block
	if id then
		block = roblox.deserializeModel(fs.readFile(path))[1]
		block.Name = id
	elseif file:match("%.luau$") then
		local source = luau.load(fs.readFile(path), { debugName = file, environment = roblox })
		block = source()()
	end
	if block then
		local problems = validate(block)
		for _, problem in problems do
			print(`  {problem}`)
		end
		Check.equal(#problems, 0, `{file} problems`)
	end
end
Check.finish("blocks")
