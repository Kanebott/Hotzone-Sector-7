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
| Factory (`block_works.py`, buildings in `places_works.py`) | done; import `HZ_70.glb`, `HZ_71.glb`, `HZ_72.glb`, the four Factory minimap PNGs and `HZ_Full_Factory.jpg` |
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

## Notes for whoever goes on
Resumed the same day: the new main is merged into this branch and Factory is finished.
1. `tests/client.test.luau` can fail when it runs beside exports; run it alone before looking for a fault.
2. Next: School, Station, Military, Sewers.
3. School: training copies it. Keep the flat corner round the truck and update the crate names in `TrainingBlock.luau`.
4. `foot` of a building cuts the lawn out below it, `keep` only keeps trees away. Porches and passages need `keep`.
5. Floor plates thinner than 1.1 can be missed by the walk check.

## School: half done (stopped at the usage limit, 2026-12-31)
Factory passed the big map test (375,080 checks). `places_school.py` holds ten new buildings; `arch.py` got `drum`, `disc` and `dome` for round houses. The map itself still uses the old `block_school.py`; nothing in the game changed yet.
Helper commands (`places`, `looks`, `fin`, `bigmap`, `w`) are in `tools/maps/env.sh`; its paths point at a scratch folder and must be adapted.

Walk check: SportsHall, MusicSchool, BoardingHouse, Library, Planetarium, ScienceHouse, Grandstand are fine. Open:
1. MainSchool: the two boxes on the balcony of the assembly hall (z 13) cannot be reached. On the first floor the room x -22..22, y 3.4..17 is cut off too, so look at the way into it from the corridor (`floor(z)`, gap at x 0) and at the door at y 17.
2. Nursery: the loft at z 11 in the blue house cannot be reached (stairs at x -32, probably too little head room under the gable).
3. GhostTrain: the door in the east wall at y -1 is blocked by the crate at (20.8, -3).
4. None of the ten has been rendered yet: run `looks` and look at them.

Layout planned (Blender x, y, rot), in a new `block_learn.py` with Id School, Site('Schl', 23, ...), taking streets, canal, exits and spawns from `block_school.py`:
MainSchool (0,-116,0), ScienceHouse (0,10,180), MusicSchool (100,-60,90), SportsHall about (-150,-30), Library (270,-130,0), BoardingHouse (270,100,180), Nursery (-400,-150,90), Planetarium about (-430,180), Grandstand (-350,-352,0) facing the pitch, GhostTrain (-118,262,0) with the swing boats moved to (-110,215) and the carousels to (-120,120) and (-120,160). Keep `town.pool` and the Ferris wheel. Ideas for yards: hedge maze, skate park.
Keep (70,-200) to (20,-195) free: the arrival camera flies there.
Tutorial: leave x 380..560, y 380..560 as it is, then put the new names of the crate and ammo box at the truck into `TrainingBlock.luau` and `tests/tutorial.test.luau` (now `Crate72`, `AmmoBox71`).
Then `fin <module> School 73`, bigmap, pictures, table above, commit. After that Station, Military, Sewers, and one import list for Joseph.
Nothing goes to main or the local HotZone folder before Joseph has imported and said so.
