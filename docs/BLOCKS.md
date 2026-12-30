# How a city block plugs into the game

A block is one `Model`. The game loads it at the start of a run, reads its markers, and places radiation,
loot, anomalies and extraction points by itself. A block contains no scripts.

## Where it lives

Put the block in `assets/blocks/`. Rojo syncs that folder to `ServerStorage.Blocks`.

| File | Result |
|---|---|
| `assets/blocks/ResidentialNorth.rbxm` | a finished model |
| `assets/blocks/ResidentialNorth.luau` | a ModuleScript that returns `function(): Model` and builds the block |

The name must be an id from `src/shared/Config/Blocks.luau`: `ResidentialNorth`, `Hospital`, `Factory`, `School`,
`Station`, `Market`, `Military`, `Sewers`. No code change is needed. As soon as one real block exists,
the `Placeholder` test block is no longer picked.

## Structure

```
ResidentialNorth (Model)
├── Geometry            everything visible, in any structure you like
├── Lighting (Folder)   optional: Sky, Atmosphere, Bloom ... applied by the client of every player inside (Controllers/Look).
│                       Attributes on the folder set Lighting properties (ClockTime, Brightness, Ambient ...)
└── Markers (Folder)
    ├── PlayerSpawns    Parts
    ├── Containers      Parts or Models
    ├── RadZones        Parts
    ├── Anomalies       Parts
    ├── Extractions     Parts
    ├── MutantSpawns    Parts
    ├── Entrances       Parts
    └── Doors           Models
```

Marker **Parts** are made invisible, non-colliding and anchored when the block loads, so give them any colour
that helps you in Studio. Container **Models** stay visible.

| Folder | Minimum | Meaning of the part | Attributes |
|---|---|---|---|
| `PlayerSpawns` | 6 (better 12+) | Player stands on it, facing its front. Place them on the edge of the block. | none |
| `Containers` | 10 (better 40 to 80) | The thing you open. Either the visible container itself as a Model with a `PrimaryPart`, or an invisible Part around a piece of furniture. | `Type` (required): `Wardrobe`, `Crate`, `Corpse`, `Safe`, `Toolbox`, `MedCabinet`, `AmmoBox`, or a kind of furniture from `Config/Containers.luau` (`Locker`, `Desk`, `Toilet` ...) |
| `RadZones` | 4 (better 8 to 15) | A box volume, any rotation. Include the full height of the rooms. The level (green, yellow, red) is rolled every run. | `Bias` (optional): `Hot` is usually red, `Cold` is never red |
| `Anomalies` | 4 (better 6+) | Centre of a possible anomaly; 2 to 4 are used per run. Keep 14 studs around it reachable on foot. | `Type` (optional): `Gravity`, `Electric`, `Thermal`, `Chemical`. `Radius` (optional, studs) |
| `Extractions` | 2 (better 4) | A box volume the player stands in for 30 seconds. All of them are active. `Config/Extraction.luau` (`Reach`) widens the box per kind, so that the truck, the sign or the whole pad counts. | `Kind` (required): `Truck`, `Sewer`, `Helipad`, `Metro` |
| `MutantSpawns` | 0 (better 12 to 24) | Ground position where a group may appear, spread over streets, yards and houses. Without a `Type` the zone decides who comes: Blind Ones in green and yellow, Burrowers and Rippers in yellow and red, Pack Hunters in red. Without any markers they appear in the rad zones. | `Type` (optional): `BlindOne`, `Burrower`, `PackHunter`, `Ripper` |
| `Entrances` | 0 (one per way down) | The street side of stairs that lead underground. Map pins of exits on the other level point here. | none |
| `Doors` | 0 | A door that can be opened, standing closed. A Model whose `PrimaryPart` is a box as big as the leaf, with the hinge at its local -X edge; visible meshes lie beside it without collision. | `Swing` (optional): degrees it turns, 100 or -100 |

Everything outside a rad zone counts as green. Where zones overlap, the higher level wins.

## Rules

- Scale: 1 metre = 3.57 studs. A character is about 5 studs tall; doors need at least 4 x 7.5 studs.
- Footprint: 400 m x 400 m is 1430 x 1430 studs at most. Centre the block on the origin, with the street at Y = 0.
- Anchor everything. Interact distance is 8 studs, so a container must be reachable within that range.
- Budget: below 150k triangles and 80 draw calls in view. Reuse meshes and use streaming-friendly small models.
- Set `ModelStreamingMode` to `Atomic` on container models. Do not use `Persistent` for buildings.
- Lighting belongs in the block's `Lighting` folder. The game only adds its own radiation effects on top.

## Check it

`tools/check.sh` runs the block validator on every block and names each marker that breaks a rule.
The same validator runs in the game when a block loads, and prints to the output window.
`assets/blocks/Placeholder.luau` is a small working example.
