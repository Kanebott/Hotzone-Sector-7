# Hand-off: new enemies, new player character, travel scenes per map

Branch `claude/characters-travel`, from main 6f4d4be. Nothing of this goes to main or to the owner's local HotZone folder before he has
imported the files, sent the asset ids and said so.

What was asked: (2) another loading scene per map: walk to the helicopter, get in, it flies off; a boat in the sewers. (3) a new R15 player
character that fits a combat game. (4) more enemies with one personality trait each, like "can only hear you".

## State
- **Enemies** Still One, Moth, Snatcher, Crier, Brute: rules (`src/server/Systems/MutantMinds.luau`, numbers in `Config/Mutants`), poses
  (`MutantPoses`), sculpts (`assets/source/mutants/<kind>.py`) and tests (`tests/minds.test.luau`) are done. Not tried in Studio.
  Waiting for: import of `UPLOAD TO ROBLOX/Models/HZM_{StillOne,Moth,Snatcher,Crier,Brute}.glb`, saved back as .rbxm. Then
  `assets/source/mutants/build.sh` (makes out/*.json) and `ids.py <saved.rbxm>` write `assets/mutants/<Kind>.rbxmx`. Until then the game draws rough bodies.
- **Travel scenes**: code and routes are done (`Config/Travel.luau`, `Controllers/TravelStage.luau`, `tests/travelscenes.test.luau`), with
  stand-in blocks for vehicles. To do: model the 8 stages as `assets/travel/Travel.rbxm` (Folder "Travel", a Model per map id with Models "Set" and
  "Ride"; "Ride" has a part "Pivot", and "Spin..."/"Door..." models with a part "Axis"; doors shut), then tune cameras and seats in Config/Travel.
- **Player character**: to do. New figure in `assets/source/character`, same 15 R15 parts, joints and four faces.

## Tools
Blender 5.3 in the background, rojo 7.6.1, luau-lsp, lune. `tools/check.sh <suite>` runs one suite. `skins` already fails on main under the
Windows lune (unknown KeyCode), not because of this branch. `LUAU="lune run" assets/source/mutants/pose.sh` and `preview.py` draw poses.
