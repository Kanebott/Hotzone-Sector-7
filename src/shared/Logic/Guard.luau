--!strict
-- Checks values that come from a client. Anything unexpected is rejected, never repaired.
local Items = require("../Config/Items")
local Attachments = require("../Config/Attachments")

local MAX_LOADOUT = 40

local function isInt(value: any): boolean
	return type(value) == "number" and value == value and value % 1 == 0 and value >= 0 and value <= 2 ^ 31
end

local Guard = {}

local checks: { [string]: (any) -> boolean } = {
	int = isInt,
	boolean = function(value)
		return type(value) == "boolean"
	end,
	id = function(value)
		return type(value) == "string" and Items[value] ~= nil
	end,
	-- a slot of a gun, or "All"
	slot = function(value)
		return value == "All" or table.find(Attachments.Slots, value) ~= nil
	end,
	part = function(value)
		return type(value) == "string" and Attachments.Types[value] ~= nil
	end,
	vector3 = function(value)
		if typeof(value) ~= "Vector3" then
			return false
		end
		local magnitude = value.Magnitude
		return magnitude == magnitude and magnitude > 0.01 and magnitude < 1e4
	end,
	-- { rookie: boolean, items: { { uid: int, n: int } } }
	loadout = function(value)
		if type(value) ~= "table" or type(value.rookie) ~= "boolean" or type(value.items) ~= "table" then
			return false
		end
		local count = 0
		for key, entry in value.items do
			count += 1
			if count > MAX_LOADOUT or type(key) ~= "number" or type(entry) ~= "table" then
				return false
			end
			if not isInt(entry.uid) or not isInt(entry.n) or entry.n < 1 then
				return false
			end
		end
		return count == #value.items
	end,
}

function Guard.args(spec: { string }, ...: any): boolean
	if select("#", ...) > #spec then
		return false
	end
	for index, kind in spec do
		local value = select(index, ...)
		if not checks[kind](value) then
			return false
		end
	end
	return true
end

-- Sliding budget: `calls` per `per` seconds.
function Guard.limiter(calls: number, per: number): (now: number) -> boolean
	local budget, last = calls, -math.huge
	return function(now)
		if last > -math.huge then
			budget = math.min(calls, budget + (now - last) * calls / per)
		end
		last = now
		if budget < 1 then
			return false
		end
		budget -= 1
		return true
	end
end

return Guard
