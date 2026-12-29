# Trading post (design sources)

Joseph approved the design on 29 December 2026.

- `traders.py`: Magpie (buys loot) and Anvil (sells equipment). Cloth comes from `soft.py`.
- `post.py`, `goods.py`: the bay, both counters and what stands on them.
- `lib_all.sh`: builds every piece into its own .blend; `look.py` puts them in the hub and renders.
- `layout.py`: where everything stands, for the renders and for the game alike.
- `bake.py <Magpie, Anvil, Goods or Wares>`: brings the pieces of `lib_all.sh` down to game size and bakes them into `baked/`; pictures go to `HZ_OUT`. `baked_look.py` shows the result.
- `export.py [files]`: writes `meshes.json`, and with `files` what has to be uploaded.
- `ids.py HZ_TradingPost.rbxm uploads.csv`: reads the numbers of the uploaded models and pictures into `ids.json`.
- `place.py`: puts traders, goods and guns into Depot 7; called by `../map/run_depot.py`.
- `menu_spec.js`: the four screens. `svg.js` writes them as SVG, which Figma imports as editable layers.

Rules agreed with the menu and arsenal work:

- Selling happens only at Magpie, and only from the backpack (`profile.loadout`), never from the stash.
- Buying happens only at Anvil and goes to the stash. Weapon parts (category `attachment`) are bought only at the arsenal workbench.
- There is no other trader: the old counter in the hall, the Trader tab in the hideout and the Trader button in the lobby HUD are gone.
- Map meshes export as `HZ_32.glb` (`first=32` in `run_depot.py`). The upload list is in `UPLOAD TO ROBLOX/HOW TO.txt`.

After the upload: `ids.py` here, `../map/ids.py` for `HZ_32.rbxm`, then `../map/run_depot.py models`, tests, Rojo build. Until then plain shapes stand in for
the models, and both counters can be used.
