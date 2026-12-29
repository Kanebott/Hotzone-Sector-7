--!strict
-- Breath for sprinting. Empty means exhausted: no sprinting until some of it is back.
local Game = require("../Config/Game")

local RULES = Game.Stamina

export type Stamina = { left: number, rest: number, exhausted: boolean }

local Stamina = {}

function Stamina.new(): Stamina
	return { left = 1, rest = 0, exhausted = false }
end

function Stamina.step(stamina: Stamina, sprinting: boolean, moving: boolean, dt: number)
	if sprinting then
		stamina.rest = 0
		stamina.left = math.max(0, stamina.left - dt / RULES.SprintSeconds)
		stamina.exhausted = stamina.exhausted or stamina.left == 0
		return
	end
	stamina.rest += dt
	local pause = if stamina.exhausted then RULES.ExhaustedPause else RULES.Pause
	if stamina.rest >= pause then
		stamina.left = math.min(1, stamina.left + dt / RULES.RecoverSeconds * (if moving then RULES.WalkingShare else 1))
	end
	if stamina.left >= RULES.BackAt then
		stamina.exhausted = false
	end
end

return Stamina
