--!strict
-- Optics with an eyepiece, and their magnifications. Pure.
local Attachments = require("../Config/Attachments")

local HIP = 70 -- the field of view that counts as 1x, see Controllers/FirstPerson

local Scope = {}

function Scope.is(optic: string?): boolean
	local part = if optic then Attachments.Types[optic] else nil
	return part ~= nil and part.scope == true
end

-- The magnification at step `index`, which runs round the list. Nil for a fixed optic.
function Scope.magnification(optic: string?, index: number): number?
	local part = if optic then Attachments.Types[optic] else nil
	local zooms = if part then part.zooms else nil
	return if zooms then zooms[(index - 1) % #zooms + 1] else nil
end

-- The next step, up or down, stopping at the ends.
function Scope.step(optic: string?, index: number, by: number): number
	local part = if optic then Attachments.Types[optic] else nil
	local zooms = if part then part.zooms else nil
	return if zooms then math.clamp(index + by, 1, #zooms) else index
end

-- The field of view that shows things this many times bigger.
function Scope.fov(magnification: number): number
	return 2 * math.deg(math.atan(math.tan(math.rad(HIP / 2)) / magnification))
end

return Scope
