# Handoff: bodies stay, extraction alarm

Branch `claude/project-thread-8fvtcl`. Points 7 and 8 of Joseph's list of 30 December. Delete this file when it is merged.

Done
- Dead players stay as bodies for the whole match and can be searched any number of times (docs/SYSTEMS.md, "Bodies").
- Extracting plays an alarm for the other players and no longer makes a noise for mutants or the alert meter.
- Tests in tests/run.test.luau and tests/sound.test.luau.

Left
- Joseph uploads `UPLOAD TO ROBLOX/Sounds/HZ_SFX_Alarm.ogg`; put the id into `Alarm` in `src/shared/Config/Sfx.luau` (0 = silent).
- A look in Studio with two players: the fall, bodies on stairs and next to walls, how loud the alarm is (`AlarmMetres`, `AlarmNear`).
- After Joseph's yes: merge into main, rebuild `build/Hotzone-Sector-7.rbxl`, copy the build and the sound to the HotZone folder.

Tools: rojo 7.6+, luau-lsp, lune 0.10.4 for the tests (0.11 stops in the screen tests), lune 0.11 for `dead.py`.
