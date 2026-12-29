--!strict
-- Special abilities of the mutants. MutantService asks once per tick and mutant, before its normal behaviour.
local MutantAbilities = {}

-- Returns true while an ability controls the mutant; it then does nothing else in this tick.
function MutantAbilities.step(_mutant: any, _target: any, _dt: number): boolean
	return false
end

return MutantAbilities
