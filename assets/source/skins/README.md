# Weapon skins

85 skins, 5 for each of the 17 weapons. Pictures: `docs/skins/all.jpg` (the first 60), and one sheet per weapon.
A skin is a set of pictures for the weapon meshes that are already uploaded (same UVs), so there are no new models.

## State
- Done: all 85 painted, rendered and checked by eye. Entries (name, rarity, text) in `src/shared/Config/Skins.luau`.
- Waiting: the upload of `UPLOAD TO ROBLOX/Skin pictures` (372 pictures). Until a skin's pictures have ids it is left
  out of the shop, the crates and the arsenal table (`Config/SkinArt.luau`), so nobody can win an empty skin.
- Not checked yet: how they look in Roblox itself, above all the 32 glowing ones (`EmissiveMaskContent`).

## When the ids arrive
1. `python assets/source/skins/export.py list.csv` (set `ROJO` to rojo 7.6.1 if it is not on the PATH). It updates
   `ids.json`, `assets/weapons/Skins.rbxm` and `SkinArt.luau`.
2. Run the tests (`tools/check.sh shop`, `client`, `arsenal`, `bench`, `logic`, ...), then build the place.
3. Nothing goes into main or the local HotZone folder before Joseph has given all ids and imports.

## Changing or adding a skin (Windows, Blender 5.3, Git Bash)
Folders `geo`, `art_png`, `out` and `look` are made here and are not in git.
1. Once: `mkdir geo`, then `blender -b --factory-startup --python geo.py -- <full path>/assets/source/weapons <full path>/geo`
   and Blender's python: `guide.py <full path of this folder>`. This writes where every texel lies on the weapon.
2. `art/<Weapon>.js`: flat drawings in millimetres on the side view. `defs/<Weapon>.py`: the layers of each skin.
3. `bash run.sh Axe "AX_HotRod AX_HotRodPins" AX_HotRod` draws, paints and renders. Results in `out/` and `look/`.
   `bash sheet.sh sheet.png gun "Fire Axe" "AX_HotRod=Hot Rod" ...` makes a contact sheet.
4. Copy the pictures from `out/` to `UPLOAD TO ROBLOX/Skin pictures`, add the entry to `Skins.luau` with
   `surface = true`, upload, and run `export.py`.
