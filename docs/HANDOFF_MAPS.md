# Handoff: new buildings for every map

Branch `claude/map-redesign`, started from main 6f4d4be. Joseph's wish: a bank must look and work like a bank, no building printed again and again,
maps made for PvPvE extraction. **Waiting for import: `HZ_83.glb`, `HZ_84.glb` (repairs, 254 meshes of all maps, folder UPLOAD NOW 7).** Then read the ids from the saved .rbxm files, export all maps, test, merge to main together with `claude/hub-redesign`. Build 4 (`NEW BUILD IMPORT NOW 4`) only when both are in.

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

## Nothing may float
- `check_loose.py -- block_x`: every bit of mesh must touch something that stands on the ground; prints LOOSE 0 when all is well, `ONE` lines are wide parts held in one place (lamps and parasols are fine).
- `fix_loose.py -- <folder> block_x` for all eight maps, then Blender's python `fixes.py <folder>` (needs `pre.json`: module -> prefix of the map, such as `{"block_market": "Mark"}`): writes `fixes.json`, which `Site.done()` applies.
  Run it again after changing a building or prop that is in there; "FIXES ARE OLD for X" says so.
- `fix_pics.py`: one picture of every repaired place.
- Merging with a branch that also changed meshes.json: keep both sets of entries; HZ_90 and HZ_91 belong to the hub.

## State
| Map | State |
|---|---|
| Market | done: bank, town hall, police, hotel, department store, pharmacy, bakery, bookshop, cafe, fuel station, parking deck, six yards |
| Residential (`block_home.py`; `block_north.py` stays as the library for all maps) | done: pub, laundromat, kindergarten, bathhouse, post office, family house, farmhouse, villa, building site, tower, heating plant, cinema, brick tenement; the panel house, grocery and garages stay |
| Hospital (`block_med.py`; `block_hospital.py` still gives the boiler house to others) | done: main hospital, clinic, medical depot, maternity house, ambulance station, closed ward, morgue, quarantine lab, chapel, winter garden, boiler house |
| Factory (`block_works.py`, buildings in `places_works.py`) | done; import `HZ_70.glb`, `HZ_71.glb`, `HZ_72.glb`, the four Factory minimap PNGs and `HZ_Full_Factory.jpg` |
| School (`block_learn.py`, buildings in `places_school.py`) | done; import `HZ_73.glb`, `HZ_74.glb`, `HZ_75.glb`, the four School minimap PNGs and `HZ_Full_School.jpg` |
| Station (`block_rail.py`, buildings in `places_rail.py`) | done; import `HZ_76.glb`, `HZ_77.glb`, the four Station minimap PNGs and `HZ_Full_Station.jpg` |
| Military (`block_camp.py`, buildings in `places_base.py`; `block_military.py` stays as the library) | done; import `HZ_78.glb`, `HZ_79.glb`, `HZ_80.glb`, the four Military minimap PNGs and `HZ_Full_Military.jpg` |
| Sewers (`block_water.py`, buildings in `places_water.py`, new halls in `places_deep.py`, old halls in `under.py`) | done; import `HZ_81.glb`, `HZ_82.glb`, the four Sewers minimap PNGs and `HZ_Full_Sewers.jpg` |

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
2. All eight maps are built, imported and in main (2027-01-01); every mesh and picture has its id (`Saved back/upload5.csv`, `HZ_60` to `HZ_82`). Builds go to the HotZone folder as `NEW BUILD IMPORT NOW <n>`, one higher each time; this one is 3. Open: Joseph plays them in Studio and says what to change.
3. School: training copies it. Keep the flat corner round the truck and update the crate names in `TrainingBlock.luau`.
4. `foot` of a building cuts the lawn out below it, `keep` only keeps trees away. Porches and passages need `keep`.
5. Floor plates thinner than 1.1 can be missed by the walk check.

## Crates and helpers (2027-01-01)
- Joseph asked (2027-01-01) for clearly more crates and at least 2 of every kind, old and new, on every map. `Site.crates()` in `blockkit.py` nearly doubles the plain crates, 60 or more per map, and stops when fewer than 4 of its own stand under open sky (air drops need that). It runs in `done()`, so every map gets them. They come last, so other containers keep their names.
- `MapCrates.luau` first places `SpecialCrates.Least` (2) of each of the ten special kinds, then rolls the rest by the weights of the map. `tests/crates.test.luau` checks both, and that every map file holds 2 or more of each original kind.
- Training takes `Crate153` and `AmmoBox152` from School (`TrainingBlock.luau`, `tests/tutorial.test.luau`). When a box is added before them in `block_learn.py`, these numbers change.
- A gable roof is solid inside: no lofts under it.
- Helper commands (`places`, `looks`, `fin`, `bigmap`, `w`) are in `tools/maps/env.sh`; its paths point at a scratch folder and must be adapted.
- The enemy spawn fix is on `claude/project-thread-8xtw7l` and goes into the same build as the maps. Nothing goes to main or the local HotZone folder before all maps are done and Joseph has imported and said so.
