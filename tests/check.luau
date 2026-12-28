-- Minimal test runner shared by the test files.
local process = require("@lune/process")
local Check = { failed = 0, passed = 0 }

function Check.that(ok, text)
	if ok then
		Check.passed += 1
	else
		Check.failed += 1
		print(`  FAILED: {text}`)
	end
end
function Check.equal(actual, expected, text)
	Check.that(actual == expected, `{text}: expected {expected}, got {actual}`)
end
function Check.near(actual, expected, tolerance, text)
	Check.that(math.abs(actual - expected) <= tolerance, `{text}: expected about {expected}, got {actual}`)
end
function Check.finish(name)
	print(`{name}: {Check.passed} passed, {Check.failed} failed`)
	if Check.failed > 0 then
		process.exit(1)
	end
end
return Check
