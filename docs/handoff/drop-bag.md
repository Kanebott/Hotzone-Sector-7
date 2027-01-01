# Handoff: the bag dropped items lie in
Branch `claude/drop-bag`. Design shown to Joseph; nothing in the game is changed before he says yes.

Done: the model, `assets/source/bag/bag.py` (crate kit and scale), renders with `look.py`, pictures in `docs/loot/drop-bag*.jpg`.

After his yes:
1. Bake and export like the crates (`make.py`, `export.py`, `ids.py` there), then he uploads the model and its pictures.
2. `LootService.place`: kind `Bag` shows the model, turned at random, standing on the floor below the player (see `Bodies.floor`).
3. Bags stay when emptied (`stays`), prompt says "(empty)", the `Gear` part is hidden; only `LootService.clear()` at the end of the match removes them.
   `tests/run.test.luau` still expects an emptied bag to vanish.

Build 6: branch `claude/project-thread-uk8h4v` ("Fix loadout weight and second flashlight") assembles it. When the bag is done, send that thread the branch and
what has to be imported. Stacks have a `packed` field there; `Inventory.take` and `add` drop it on purpose, so gear picked up from a bag weighs full.
