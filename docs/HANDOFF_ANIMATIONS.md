Handoff: animations thread (sprint, crouch, attacks)

Done: shift/L3 sprint in the depot (Movement.luau, Input.luau).
Left: (1) natural crouch + gun hold for other players: two-bone IK in client/Controllers/WeaponFx.luau pose(). (2) better mutant attack poses in client/Models/MutantPoses.luau, let strikes finish after state leaves Attack (client/Controllers/Mutants.luau), and a camera head kick per attack via a new server->client remote.
Test: tools/check.sh (baseline has pre-existing luau-lsp type errors with the latest luau-lsp; all lune tests pass).
Do not push to main until Joseph says so. Do not edit WeaponParts, BenchGun, Viewmodel, Workbench.
