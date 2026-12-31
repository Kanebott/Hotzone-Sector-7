# Handoff: 5 guns, 5 attachments, 10 crates, 25 skins, loot buff
Branch `claude/guns-crates-loot`. Nothing goes to main or the local HotZone folder before Joseph has given all ids and imports and said to.

| Part | Source | Game |
|---|---|---|
| Guns: Submachine, Whisper, MarksmanRifle, DrumShotgun, HeavySniper | `assets/source/weapons` | `Config/Weapons`, `Items` |
| Attachments: HoloSight, Choke, Bipod, DrumMagazine, CheekRest | `assets/source/arsenal` (`parts.MORE`) | `Config/Attachments` |
| Crates (10) | `assets/source/crates` | `Config/CrateRigs`, `Containers`, `SpecialCrates`; `Systems/MapCrates` |
| 25 skins (SM, WH, MR, DS, HS) | `assets/source/skins` | `Config/Skins` |
| Menu pictures | `assets/source/icons/more.py` | `Config/IconRects`, `Icons.more` |

All of it is done and tested. It waits for the upload in `UPLOAD TO ROBLOX/HOW TO.txt`.

After the upload: `ids.py <saved>.rbxm <pictures>.csv`, then `export.py`, in weapons, arsenal and crates; skins: `skins/export.py <pictures>.csv`;
put the number of HZ_Menu_More.png into `Config/Icons.luau` (`more`). Then build, run `tools/check.sh`, and look at it in Studio.
Until then guns show stand-in shapes and the 25 skins stay out of shop and crates.

## Loot rules
- Contents fit the name. `Containers.Types[x].weights` takes categories and single items; `sure` is what the first item always is; `amounts` makes piles.
- `MapCrates` turns half of the plain "Crate" markers of a map into special crates when a match starts, so redesigned maps need no
  change: they only need markers of type `Crate`. A map can also place one itself by using the type name.
- `tests/crates.test.luau` checks the crates, `tests/logic.test.luau` that contents fit, `SHOW_LOOT=1 tools/check.sh maps` prints what a map is worth.
