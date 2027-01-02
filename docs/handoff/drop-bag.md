# Handoff: the bag dropped items lie in
Branch `claude/drop-bag`, design approved by Joseph on 2 Jan 2027. Code and tests are done.

| Part | Where |
|---|---|
| Model, bake, export | `assets/source/bag` (`make.py`, `export.py -- files`, `ids.py`, `look.py`), same kit and scale as the crates |
| Measures | `Config/BagRig.luau` (written by `export.py`) |
| The bag in the world | `Systems/DropBag.luau` |
| Rules | `LootService.drop`: what a player drops. Lies on the floor, stays until `LootService.clear()` at the end of the match, "(empty)" and without the `Gear` part once emptied |

What the game leaves itself (a dead Snatcher's loot) uses the same bag through `LootService.spawn`, and is gone once emptied. Bags are only shared close by, on the same floor and not
through a wall.

Model and pictures are uploaded (2 Jan 2027) and their ids are in. Do not run `make.py` again: the uploaded mesh has to stay the same.
Still to do: look at it in Studio.

`MapCrates` had the same need: the meshes of the special crates now keep their turn too.

Build 6 is assembled on `claude/project-thread-uk8h4v` ("Fix loadout weight and second flashlight"). Its `packed` field is dropped by `Inventory.take` and `add` on purpose, so gear
picked up from a bag weighs full.
