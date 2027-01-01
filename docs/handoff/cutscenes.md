# Handoff: hub cutscenes (branch claude/project-thread-39rxgk)

Asked: a cutscene for coming back to the hub, and a different one for leaving it depending on the map loaded into.
Do not push to main or the user's HotZone folder until they have given asset ids/imports and said so.

## Done
- `shared/Config/Cutscenes` (all camera shots), `client/Controllers/Cinematic`, `server/Systems/CutsceneService`.
- Leaving: the ride of the map, then 6 s over the real map before deployment. The 3.5 s gate shot was removed on request. Return: extracted or woke up in ward.
- LocalPlayer attribute `Cutscene` is true while one plays (the extracted-loot panel on claude/project-thread-h2c2iy waits for it).
- All 15 test suites pass; `build/` rebuilt. No new assets or ids needed.

## Left
- Shots were checked against Blender renders (start and end of each, straight paths ray-cast for walls).
- Not tried in Roblox Studio (streaming, own body visibility, teleport in the published game).

## Rides per map (branch claude/characters-travel)
- `shared/Config/Travel`: one ride per map, both ways (spots, routes, seats, keys, doors, lamps, dust, sounds, shots).
  `client/Controllers/TravelStage` builds it at (0, 3000, 0) and runs it; `TravelStage.pose(map, mode, t, pivot?, count?)` is pure maths
  for tests and renders. Cinematic plays it when leaving (8 to 9 s, not skippable) and of
  `Extracted` (home, 5 to 6 s, skippable). Unknown map coming home: the old shot.
- Separate servers: a new run's map is only known there, so the run server shows the ride
  (`ticket.ride` stops it playing twice). The way home carries `block` in the teleport data.
- Model: `assets/travel/Travel.rbxm`, one Model per map with `Set` and `Ride` (`Pivot`; `Spin*` and `Door*` models with
  `Axis`). Doors are modelled shut. Names the config knows: DoorTail, DoorFront, DoorLeft, DoorRight, DoorSide,
  SpinRotor, SpinTail, SpinPropeller; other `Spin*` turn like wheels. Missing maps get a stand-in from parts.
- Coming home only the own character is shown. Not tried in Roblox Studio.
- Test: `tests/travelscenes.test.luau`.

## Skip vote
The way out (ride and flyover) is skipped only when everybody travelling together has voted (`CutsceneService`,
remote `SkipCutscene`). Those who saw it to the end or left count no more. The way home is each player's own, as before.
Test: `tests/skipvote.test.luau`.
