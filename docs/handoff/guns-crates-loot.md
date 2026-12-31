# Handoff: 5 guns, 5 attachments, 10 crates, loot buff
Branch `claude/guns-crates-loot`. Nothing goes to main or the local HotZone folder before Joseph has given all ids and imports.

| Part | Where | State |
|---|---|---|
| Guns: Submachine, Whisper, MarksmanRifle, DrumShotgun, HeavySniper | `assets/source/weapons` (second half of `guns.py`, `baked/`), upload `HZ_Weapons2.glb` + `Weapon pictures` | models and pictures done |
| Attachments: HoloSight, Choke, Bipod, DrumMagazine, CheekRest | `assets/source/arsenal` (`parts.MORE`, sheet `Attachments2`), upload `HZ_Arsenal2.glb` + `Arsenal pictures/HZ_Attachments2_*` | models and pictures done |
| Crates (10) | `assets/source/crates`, `Config/CrateRigs.luau`, upload `HZ_Crates.glb` + `Crate pictures` | models and pictures done |
| 25 skins | `assets/source/skins` | see its README |
| Game code, loot numbers | `src` | see the git log |

After the upload: `ids.py <saved>.rbxm <pictures>.csv`, then `export.py`, in each of the three source folders; skins: `skins/export.py`.
