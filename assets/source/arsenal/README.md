# Arsenal (design stage, not in the game yet)
Waiting for Joseph's approval. Nothing here is loaded by `src/` or written into `assets/lobby`.

| File | What |
|---|---|
| `bay.py` | the 29 x 20 stud bay for Depot 7: wall, shell with sign, gun lockers, ammunition rack, parts table |
| `bench.py` | bench, red gun stand, tool case, lamp, tools (weapon kit, millimetres) |
| `parts.py` | 12 attachments, their slots, and where they sit on the Assault Rifle (`MOUNT`; the other guns still need theirs) |
| `close.py`, `hall.py`, `thumbs.py` | renders: workbench view, bay in the hall, menu pictures. Needs `pip install bpy` |
| `menu_spec.js`, `menu_draw.js` | the five menu screens, the same ones as on the Figma page "Workbench" |

The bay takes the place of the old work bench, toolbox, generator and drums at the right wall; `hall.py` shows where those move.

Left to do after approval: fill `MOUNT` for the other guns, bake and export the pieces for upload, add the bay to `depot.py`,
`Config/Attachments`, `mods` on `Types.Stack`, a server service that fits and removes parts, the menu, and tests.
