# How the game code fits together

The server decides everything. The client shows state and sends requests.

## A run

1. `MatchService` loads a block (`BlockLoader`) and sets it up: rad zones, then loot, anomalies, extraction points.
2. The player walks through the depot (docs/LOBBY.md) and picks gear in its menu. `JoinGate` puts them at a gate. When the countdown ends,
   `MatchService.deploy` moves the gear out of the stash into `data.run` and spawns the character.
   The 15 minute clock starts with the first deployment. Others can join while at least 6 minutes are left.
3. Four times a second each run is stepped: `MovementGuard`, `AnomalyService`, `RadiationService`, timed actions, `ExtractionService`.
   Mutants think ten times a second in `MutantService`.
4. `RunEnd` settles the run exactly once:
   - extracted: everything except free rookie gear goes to the stash, XP is paid
   - died, left the game, or out of time: gear drops as remains other players can loot; the secure pouch item is kept
   - server shutdown or crash: the gear that was taken in comes back, without loot
5. When nobody is left inside, the block resets.

Bodies: `Bodies` copies the dead character, lays it on the floor (`Models/DeadBody` has the poses) and `LootService.remains` makes it a
container. It stays until the block resets, also when it is empty or its player left the game, and shows only the gun and mask that are
still on it. `Controllers/Bodies` lets it fall on the clients. `assets/source/character/dead.py` renders the poses.

The alarm: while somebody extracts, `ExtractionService.signal` sends `ExtractionAlarm` to every player who does not stand in that exit.
It is no noise for `NoiseService`: mutants do not hear it. Numbers: `Config/Extraction`.

## The starter tutorial

A new player (`data.tutorial == 0`) meets Flare in the depot and has to play one training run before a gate opens. It starts once: whoever
leaves the game in the middle of it is not sent again. The owner of the game (of the group, if a group owns it) gets one replay per number in `Tutorial.OwnerReplay`. It is a
normal run on gate 0, alone, on the block `Training`: a copy of School No. 7 with the few markers of `TrainingBlock`.
`Config/Tutorial` has the 13 steps and all texts, `TutorialService` decides when a step is done, `UI/Guide` shows the pop-up.
Only free gear goes in, health stops at 30, and falling out of the world starts it over. The loot found (271 rubles) is kept; statistics and
season goals do not count it. The attribute `SkipTutorial` on the workspace turns the tutorial off, for tests in Studio.

## Combat and mutants

- The client sends only the point it aims at (`Attack`). `CombatService` checks the weapon, timing, ammo, walls and PvP rules,
  then rolls spread and damage. `Hit` does the geometry on plain positions.
- Mutants are data on the server, not models. `MutantCodec` sends them to nearby players; the client draws pooled
  models and animates them. `Models/MutantModels` takes the skinned model from `ReplicatedStorage.Mutants`, or rough
  pieces from `Models/MutantRigs` while it is missing. `Models/MutantPoses` says how the joints turn,
  `Models/MutantBody` turns that into places. The models are made in `assets/source/mutants` (`build.sh`, `rigs.py`).
- Abilities: Blind One screams and hears whoever moves (state Shriek), Pack Hunter leaps (Pounce), Burrower rears up
  (Shriek) and sends a wave through the ground (Pounce), Ripper warns (Shriek), sprints (Sprint) and is out of breath
  (Tired). Times, ranges and damage: `Abilities` in `Config/Mutants`. Effects: `BEATS` in `Controllers/Mutants`.
- Kinds with one rule to learn (`Systems/MutantMinds`, numbers in `Config/Mutants` under the kind's name):
- Still One: moves only while no player looks at it (state Still otherwise, and it takes 0.4 of the damage).
- Moth: sees only torches and shots without a silencer (`MutantService.flash`); torch off and it loses you.
- Snatcher: its hit takes one stack from the bag (never bound, pouch, insured gun, gun in hand or gear worn) and it
  flees. Killing it drops the stack as a bag; after 30 s with nobody within 25 m it is gone with it.
- Crier: never attacks. It wails for 1.4 s and then everything near hunts that player; kill it before that.
- Brute: sleeps until someone enters its ground; armoured in front (0.3), weak behind (1.6), goes home when they leave.
  The director keeps at most two, apart from each other.
- Attacks take turns between two swings (`variant` in `MutantPoses`), drawn to their end by `Controllers/Mutants`.
  Whoever is hit gets `Struck`, and `Controllers/FirstPerson` (`BLOWS`) knocks the head about to match.
- Other players hold their gun and duck by `Models/SurvivorPose`, which works from the rig's own joints.
- Everything audible goes through `NoiseService.emit(position, metres)`. Blind Ones follow only that; packs react to it too.
- `StealthService` gives every noise to the player next to it. It fills that player's alert meter (`Config/Noise`), and a
  full meter calls a rush: mutants nearby know where the player is for some seconds and a new group joins in.
  `run.crouch` (remote `SetCrouch`) makes steps and searches quiet and shortens how far mutants see. The client gets `StealthSync`.
- The director also puts Blind Ones into houses, next to containers. Mutants only appear where no player can see them.
- `MutantAbilities.step` runs before a mutant's normal behaviour and can take over the tick. Kinds without their own
  rules in `MutantService` hunt alone by sight and sound.
- The director (`Logic/Director` and `direct()` in `MutantService`) decides how many mutants there are. Tuning: `Config/Mutants`.
- There are three kinds of ammunition, light, medium and heavy, and every gun takes one (`ammo` in `Config/Weapons`,
  priced in `Config/Items`). Saves with older kinds are converted at the same ruble value (`Logic/AmmoConvert`). When
  this is published, restart all servers: an old server would drop the new items.
- A stack can be split (`SplitStack` in a run, `SplitStash` in the depot; `UI/Menu/Split`).
- Rookie ammo is `bound`. Magazines count free and real rounds apart, so free rounds never become real ones.
- `WeaponModels` puts the weapon into the character's hand for the others; `Controllers/Viewmodel` shows the own one. Both take the parts
  from `Models/WeaponParts`: `assets/weapons/Weapons.rbxm`, or simple stand-ins while a weapon has no asset ids yet.

## First person

- `Controllers/Movement` decides what sprinting, ducking and aiming are possible and sends `SetSprint`, `SetCrouch` and `SetAim`.
  `Logic/Stamina` counts the breath (numbers in `Config/Game`). The server does not check stamina, only speed.
- `Controllers/FirstPerson` moves the camera: steps, breath, landing, leaning, recoil. Shots always go through the middle of the picture.
- Aiming: `Logic/Aim` has the times, the path from the hip to the eye and how far each optic sits from it. `FirstPerson` runs it and sets
  `motion.aim` (0 to 1) and `motion.through` (0 to 1, inside the scope); `Viewmodel` moves the gun, `UI/Sights` draws the dot and the eyepiece.
  The aimed gun is drawn 1.9 times bigger and farther away, so the near plane of the camera does not cut it.
  A scope zooms the whole screen and the eyepiece covers the rest, because Roblox cannot magnify only what is inside a lens.
- `State.changed`: "step" (one per footfall), "land" (fall speed), "crouch", "aim", "exhausted", "shot".
- First person locks the mouse. A new window has to be added to the `Components.menu` list in `Main`, which frees it while the window is open.
  V frees it without a window (`State.freeMouse`). Every button on the screen shows its key (`Components.key`), in the depot M, I, T, P, X, Y and N.
- A hit shakes the view through `State.shake`, a rotation in `FirstPerson`. Do not use `Humanoid.CameraOffset`: it takes the eyes out of the head.
- `Controllers/BodyCheck` runs only in Studio. For four seconds after a hit it looks for bodies that should not be there and prints `[BodyCheck]`.
- `Controllers/Viewmodel` holds all poses. `assets/source/weapons/view.py` renders them without Studio.
- Weapons: `guns.py` (shapes), `make.py` (build and bake), `look_hands.py -- bake` (gloves), `export.py` (model file, pictures, `Config/WeaponRigs`,
  `Weapons.rbxm`). After an upload: `ids.py`, then `export.py` again.

## Sounds

- `assets/source/sfx/build.py` cuts and mixes free recordings into the `HZ_SFX_` files in `UPLOAD TO ROBLOX/Sounds` and writes `Config/SfxRegions`,
  where each sound sits in its file. After a change, upload the file again. The asset ids go into `Config/Sfx`; with 0 a file is silent
  and guns and the Geiger counter fall back to built-in sounds.
- `Controllers/Sfx` plays one sound by name. Give it `metres` from `Config/Noise` and it is as loud, and carries as far, as mutants hear it.
- Every gun has its own shot, `Shot<gun>`, and another for every muzzle part it takes, `Shot<gun><part>` (`OWN` and `FITS` in `build.py`): loud ones
  in the file Shots, silenced ones in Hushed. A new gun or muzzle part needs a line there. Until they are uploaded, `Shot<class>` from Guns plays.
  The bolt and the pump are in the shot, timed as in `ACTIONS` of `Controllers/Viewmodel`.
- `Controllers/Sounds` decides when: footsteps, breath (from `State.stamina` and `State.exhausted`), heartbeat, searching, mutant voices, wind.
  Before the first person camera sends `State.changed("step")`, the own footsteps are counted from the distance walked.
- `Controllers/Floors` finds the floor from the names of the visible meshes, because the solid boxes of the maps have no material.
- Doors (`DoorService`, `Controllers/Doors`): crouched slow and quiet, standing fast and loud. Hunting mutants break them open.
  Maps without `Markers/Doors` simply have none.

## Where things are

| Path | What |
|---|---|
| `src/shared/Config` | every number: zones, items, containers, anomalies, extraction, levels, blocks, danger (loot per map difficulty) |
| `src/shared/Logic` | pure rules without Roblox services: loot rolls, radiation, inventory, loadout, input checks |
| `src/shared/Net/Remotes.luau` | every remote with its argument checks and rate limit |
| `src/shared/Types.luau` | saved data and all payloads |
| `src/server/Services` | saved data (ProfileStore), rubles, XP, hideout trading, analytics, network guard |
| `src/server/Systems` | everything that happens inside a run |
| `src/client` | `Controllers` (state, input, Geiger, effects) and `UI` |

New remote: add it to `Remotes.luau` and register it with `NetService.on`. Checks and limits then apply by themselves.
Rubles only change through `EconomyService.change`. A new saved field goes into the template in `DataService`;
a changed one needs a new `VERSION` and a migration.

## Tests

`tools/check.sh` runs the type check, the rules, the block validator, whole runs against the real server scripts,
one run through the real client, and the build. `tests/world.luau` stands in for the engine: there is no physics,
streaming, rendering or real DataStore in it, so those need a test in Studio.
`SHOW_LOOT=1 tools/check.sh logic` (or `maps`) prints the loot odds and the average value per map.
`PREVIEW_DIR=/some/folder tools/check.sh client` writes every screen as HTML.

## Not built yet

Contracts, crafting, artifact slots,
hideout upgrades, offline production, shop.
