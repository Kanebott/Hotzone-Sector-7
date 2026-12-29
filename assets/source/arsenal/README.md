# Arsenal
The weapon workbench in Depot 7 and the 12 weapon parts.

| File | What |
|---|---|
| `parts.py` | the 12 parts and where they sit on each gun (`MOUNT`) |
| `bench.py` | bench, red gun stand, tool case, lamp, tools (weapon kit, millimetres) |
| `make.py <Attachments, Bench or Kit>` | builds and bakes one set into `baked/`; pictures go to `HZ_OUT` |
| `export.py [files]` | writes `Config/AttachmentRigs.luau`, `assets/weapons/Attachments.rbxm`, `meshes.json`; with `files` also what has to be uploaded |
| `ids.py HZ_Arsenal.rbxm arsenal.csv` | reads the numbers of the uploaded models and pictures into `ids.json` |
| `place.py` | puts bench, stand and tools into Depot 7; called by `../map/run_depot.py` |
| `close.py`, `hall.py`, `thumbs.py` | renders. Need `pip install bpy` |

The room itself is `arsenal()` in `../map/depot.py`; its meshes are in `HZ_31.glb` and its perforated wall is the picture set `HZ_Pegboard`.

After the upload: `ids.py` here, `../map/ids.py` for `HZ_31.rbxm` and the three `HZ_Pegboard` pictures, then `export.py` and
`../map/run_depot.py models`, then `tools/pack_icons.py` ids in `Config/Icons`, tests, Rojo build.
Until then plain shapes stand in for the models, and everything can be played.
