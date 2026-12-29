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

## Combat and mutants

- The client sends only the point it aims at (`Attack`). `CombatService` checks the weapon, timing, ammo, walls and PvP rules,
  then rolls spread and damage. `Hit` does the geometry on plain positions.
- Mutants are data on the server, not models. `MutantCodec` sends them to nearby players; the client draws pooled
  models from `Models/MutantRigs` and animates them in `Models/MutantPoses`.
- Everything audible goes through `NoiseService.emit(position, metres)`. Blind Ones follow only that; packs react to it too.
- `StealthService` gives every noise to the player next to it. It fills that player's alert meter (`Config/Noise`), and a
  full meter calls a rush: mutants nearby know where the player is for some seconds and a new group joins in.
  `run.crouch` (remote `SetCrouch`) makes steps and searches quiet and shortens how far mutants see. The client gets `StealthSync`.
- The director also puts Blind Ones into houses, next to containers. Mutants only appear where no player can see them.
- `MutantAbilities.step` runs before a mutant's normal behaviour and can take over the tick. Kinds without their own
  rules in `MutantService` hunt alone by sight and sound.
- The director (`Logic/Director` and `direct()` in `MutantService`) decides how many mutants there are. Tuning: `Config/Mutants`.
- Rookie ammo is `bound`. Magazines count free and real rounds apart, so free rounds never become real ones.
- Weapon models (`WeaponModels`), creature bodies and all sounds are stand-ins made from built-in parts and files.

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

Final weapon and creature models, original sounds, squads, contracts, crafting, artifact slots,
hideout upgrades, offline production, shop.
