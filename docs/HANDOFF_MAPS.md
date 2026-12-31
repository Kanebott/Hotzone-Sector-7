# Handoff: new buildings for every map

Branch `claude/map-redesign`, started from main 6f4d4be. Joseph's wish: a bank must look and work like a bank, no building printed again and again,
maps made for PvPvE extraction. **Nothing goes to main or the local Hotzone folder before Joseph has imported the files and given the ids.**

## How a map is made now
- `assets/source/map/arch.py`: building kit (`Arch`: walls with openings, slabs, roofs, stairs, loot). `place(site, building, x, y, rot)` puts one into a block.
- `assets/source/map/places_<theme>.py`: one function per building, floors, rooms and loot included. Front looks to -y.
- `assets/source/map/yards.py`: outdoor places for the corners (containers, gardens, scrapyard, cemetery, orchard, crash, camp, court).
- `assets/source/map/fittings.py`: furniture for these buildings; `furniture.py` TYPE says what can be searched.
- `block_<map>.py` places everything, plus zones, spawns, anomalies, mutants, ways out.

## Steps for one map (Blender 5.3 in the background, from assets/source/map)
1. `blender -b --factory-startup --python walk_place.py -- places_x all`: every loot spot reached on foot, no blocked door (about 1 minute).
2. `look_place.py -- places_x Func,Func <folder> 11,23`: pictures of single buildings with floor plans.
3. `run.py -- block_x <Id> export models=<number> shot=...`; `models=` is the first number for new GLB files (this branch: 60 and up).
   To rebuild models that are not uploaded yet: take meshes.json from before the map, delete those GLBs, run again.
4. `check_block.py <Id>`, `check_floors.py -- block_x`, `check_names.py -- block_x block_y`.
5. `topview.py -- block_x <Id> "UPLOAD TO ROBLOX/Minimap" -9` (grey versions come with it), `mapshot.py -- block_x <Id> "UPLOAD TO ROBLOX/Full map"`.
6. `tools/check.sh`, one test at a time also works (`tools/check.sh maps` takes 4 minutes).

New meshes without an id show as plain shapes, and `sound.test` says too few floors are known, until the GLBs are imported and `ids.py` has the numbers.
`skins.test` stops with lune builds that lack `KeyCode.Unknown`; that has nothing to do with the maps.

## State
| Map | State |
|---|---|
| Market | done: bank, town hall, police, hotel, department store, pharmacy, bakery, bookshop, cafe, fuel station, parking deck, six yards |
| Residential (`block_home.py`; `block_north.py` stays as the library for all maps) | done: pub, laundromat, kindergarten, bathhouse, post office, family house, farmhouse, villa, building site, tower, heating plant, cinema, brick tenement; the panel house, grocery and garages stay |
| Hospital (`block_med.py`; `block_hospital.py` still gives the boiler house to others) | done: main hospital, clinic, medical depot, maternity house, ambulance station, closed ward, morgue, quarantine lab, chapel, winter garden, boiler house |
| Factory (`block_works.py`, buildings in `places_works.py`) | half done: nine new buildings and the layout stand, `check_block.py Factory` finds no problems. Still open: model files (`run.py ... export models=70`), map pictures, floor and name checks, tests, rojo build |
| School (also Training), Station, Military, Sewers | open |

## To import for Market
- Models: `HZ_60.glb` to `HZ_63.glb`
- Pictures: `Minimap/HZ_Map_Market*.png` (4), `Full map/HZ_Full_Market.jpg`

## To import for Residential
- Models: `HZ_64.glb` to `HZ_66.glb`
- Pictures: `Minimap/HZ_Map_ResidentialNorth*.png` (4), `Full map/HZ_Full_ResidentialNorth.jpg`

## To import for Hospital
- Models: `HZ_67.glb` to `HZ_69.glb`
- Pictures: `Minimap/HZ_Map_Hospital*.png` (4), `Full map/HZ_Full_Hospital.jpg`

## Paused on 2026-12-31
Joseph asked to hold this work until the new build of main is done. Go on only when he or the coordinator says so. Then:
1. Bring the new main into this branch first. Other branches changed Containers, Zones, Items and Cutscenes, and may have taken GLB numbers from HZ_60 on: compare `UPLOAD TO ROBLOX/Models` and `meshes.json` before writing new files.
2. Finish Factory (row above), then School, Station, Military, Sewers.
3. School: training copies it. Keep the flat corner round the truck and update the crate names in `TrainingBlock.luau`.
4. `foot` of a building cuts the lawn out below it, `keep` only keeps trees away. Porches and passages need `keep`.
5. Floor plates thinner than 1.1 can be missed by the walk check.
