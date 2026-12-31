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
- **Travel scenes**: code, routes, vehicles and stages are done (`Config/Travel.luau`, `Controllers/TravelStage.luau`, `assets/source/travel`).
  Until the import the game shows stand-in blocks. Waiting for: import of `UPLOAD TO ROBLOX/Models/HZ_Travel.glb` (221 meshes; 641 more are taken
  from the maps by their ids), saved back as .rbxm. Then with Blender's python `ids.py <saved.rbxm>` and `export.py` in `assets/source/travel`
  write `assets/travel/Travel.rbxm`; run `tests/travelscenes.test.luau`, which then checks that file too. `export.py test` writes a trial into out/.
  Pictures: `lune run assets/source/travel/shots.luau assets/source/travel/out/shots.json`, then `look.py <folder> [Map,Map] [lo|hi] [0,2,4]`.
- **Player character**: done (`survivor.py`, `make.py` bakes in 6 minutes, `export.py files`). The owner had it made taller at the stomach, then 15% shorter
  again: `UP` in `joints.py`. Waiting for: import of `HZ_Operator.glb` and the 8 pictures of `Operator pictures`. Then `ids.py <saved.rbxm> <pictures.csv>`
  and `export.py` write `assets/character/StarterCharacter.rbxm`. Until then the old figure stays in the game.
  The shop outfits in `Models/Cosmetics.luau` are fitted to the NEW body already, so they sit badly on the old one: land both together.
- Next: Joseph imports, sends ids, says go. Then the three steps above, all suites, rojo build, a try in Studio, main, his HotZone folder.

## Tools
Blender 5.3 in the background, rojo 7.6.1, luau-lsp, lune. `tools/check.sh <suite>` runs one suite. `skins` already fails on main under the
Windows lune (unknown KeyCode), not because of this branch. `LUAU="lune run" assets/source/mutants/pose.sh` and `preview.py` draw poses.
