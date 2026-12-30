# Handoff: hub cutscenes (branch claude/project-thread-39rxgk)

Asked: a cutscene for coming back to the hub, and a different one for leaving it depending on the map loaded into.
Do not push to main or the user's HotZone folder until they have given asset ids/imports and said so.

## Done
- `shared/Config/Cutscenes` (all camera shots), `client/Controllers/Cinematic`, `server/Systems/CutsceneService`.
- Leaving: 3.5 s per gate in the hall, then 6 s over the real map before deployment. Return: extracted or woke up in ward.
- LocalPlayer attribute `Cutscene` is true while one plays (the extracted-loot panel on claude/project-thread-h2c2iy waits for it).
- All 15 test suites pass; `build/` rebuilt. No new assets or ids needed.

## Left
- Render the shots from the Blender models (assets/source/map) and adjust camera positions that clip into geometry.
- Not tried in Roblox Studio (streaming, own body visibility, teleport in the published game).
