# Trading post (design sources)

Design only until Joseph approves it. Nothing here is loaded by the game yet.

- `traders.py`: Magpie (buys loot) and Anvil (sells equipment). Cloth comes from `soft.py`.
- `post.py`, `goods.py`: the bay, both counters and what stands on them.
- `lib_all.sh`: builds every piece into its own .blend; `look.py` puts them in the hub and renders.
- `menu_spec.js`: the four screens. `svg.js` writes them as SVG, which Figma imports as editable layers.

Rules agreed with the menu and arsenal work:

- Selling happens only at Magpie, and only from the backpack (`profile.loadout`), never from the stash.
- Buying happens only at Anvil and goes to the stash. Weapon parts (category `attachment`) are bought only at the arsenal workbench.
- The post replaces DepotCounter, DepotTrader and DepotSignTrader. The Trader tab in the hideout and the Trader button in the lobby HUD go away.
- Map meshes export as `HZ_32.glb` (`first=32` in `run_depot.py`). Upload groups start at J.
