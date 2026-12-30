# Map quality standard

The panel and brick houses of Residential Block North are the approved standard. Every new map model is measured against them.

## What a building needs
- Walls with real depth: recessed windows, sills, lintels, cornices, corner stones, a plinth and a roof edge.
- Openings are real. Doors stand open or have a frame and a leaf, broken windows show the room behind.
- Every floor a player can see into can be entered. Rooms are furnished and have loot places.
- Layered pictures: weathered brick, concrete, stone, plaster, rust, tiles, wood. No flat colours, no studs, no visible small tiling. Use `Rust:*` for painted metal, not `Panel:*`.
- Wear: stains, ivy, rubble, litter, missing panes, dead lamps next to working ones.
- Golden hour outside, warm lamps inside.
- All names and signs are English.

## What a block needs
- 6 to 10 buildings with interiors, streets, yards and an underground part.
- 2 to 4 ways out, at least 6 player spawns, 12 to 24 mutant spawns, 4 or more radiation zones and anomalies.
- `check_block.py <Id>` says "no problems": the rules of the game's block validator and a walking test from the spawns to every container, exit, anomaly and mutant spawn.
- `check_names.py` says "clashes: 0" for all blocks together.

## How to build one
Copy `assets/source/map/block_station.py` (city) or `block_sewers.py` (underground), then run in background Blender:

    blender -b --factory-startup --python run.py -- block_station Station export models shot=name:ex,ey,ez:tx,ty,tz:lens

`export` writes `assets/blocks/<Id>.rbxm`, `models` writes the upload files. Build the game with `rojo build default.project.json -o build/Hotzone-Sector-7.rbxl`.

## Upload
The files are in `UPLOAD TO ROBLOX`, see `HOW TO.txt` there. When the ids are back, run `ids.py` and export every block again.

| Files | Block |
| --- | --- |
| HZ_01 to HZ_04 | Residential Block North |
| HZ_05 to HZ_10 | Hospital |
| HZ_11 to HZ_13 | Red Star Factory |
| HZ_14 to HZ_17 | School No. 7 |
| HZ_18 to HZ_19 | Train Station |
| HZ_20 to HZ_22 | Market Square |
| HZ_23 to HZ_25 | Military Camp |
| HZ_26 to HZ_27 | Sewers |
| HZ_28 | Lobby (Depot 7), see LOBBY.md |
| HZ_29 | Doors that open, and the pieces of houses they were cut out of (all blocks) |
| HZ_30 | Closed floor plates, stairs, roof edges, doorways and sewer entrances (all blocks) |
| HZ_33 | Metro entrance, exit shafts, exit signs and posts, closed wall ends of garages and other small buildings (all blocks) |
| HZ_34 | The new ammo box (all blocks and the lobby) and the stash with its chest lid (lobby) |

Blocks share pieces, so all files are needed for all blocks to look right.

## Exits
An underground exit needs something to see on both levels: `ExitPost` beside the door on the street, `ExitShaft` or `ExitSign` where the player waits (`exits.py`). Every door between street and underground gets a `Markers/Entrances` part; the map pins lead there until the player is on the level of the exit (`MapIntel.guide`).

## Holes
`check_holes.py <module> <Id>` looks from everywhere a player can stand for back faces and gaps. Thin sheets go into `double.json` (drawn from both sides, no upload), buildings that stand alone into `export.CLOSED` (their wall ends are closed). `export.finish` also lays a dark base under every building.

## Loot in furniture
`furniture.py` puts an invisible container around furniture and vehicles that already stand in a block, also inside furnished rooms, and drops what nobody can reach. A new piece that could hold something goes into `TYPE` there and, if it is a new kind, into `src/shared/Config/Containers.luau` with `furniture = true`.

## Doors
`facade.door(..., real=True)` keeps the frame in the house and makes the leaf a model of its own in `Markers/Doors`, closed, with `Swing` and `Kind`. Used for building entrances, flat doors, corridor rooms, sewer stairs and transformer houses. Inner doors of flats and roof doors stay part of the house, standing open.

An uploaded mesh never changes. When a piece does, `export.live` gives its mesh a new name (`_v2`) and the old one stays unused. `models_all.py` writes the new meshes of all blocks into one new file; `models_all.py -- look` only lists them. Until that file is imported, the changed pieces show as plain shapes.

## Not tested yet
Nothing has been opened in Roblox or on a phone. Draw calls and frame rate on an iPhone SE 2 or Galaxy A32 are unknown.

## Minimap pictures
`topview.py` renders a block from above, and its tunnels as a second picture: `blender -b --factory-startup --python topview.py -- block_station Station <folder> -9`. The 16 pictures are in `UPLOAD TO ROBLOX/Minimap`. After the upload, `ids.py --csv <table>` writes the numbers into `src/shared/Config/MapPictures.luau`. Render a block again when its buildings or streets move.
