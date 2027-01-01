# The lobby: Depot 7

Players walk through an old factory hall between runs. It has four gates, one per danger level (`Config/Danger`).

| What | Where in the code |
|---|---|
| Building, spawning, waking up on a bed or at a gate | `server/Systems/LobbyService` |
| Waiting at a gate, 15 s countdown, departure | `server/Systems/GateService` |
| Relief Crate, once every 12 hours, never for sale | `server/Systems/CrateService`, `Config/Crate`, `Logic/Relief` |
| The stash: a place, opened at the `Lockers` marker. No button or key for it | `client/Controllers/Depot` (`atStash`), `client/UI/Menu` |
| Walking onto the gate a squad mate waits at joins them | `client/Controllers/Depot`, `Hideout.join` |
| Friend XP: x1.25 to x2 for 1 to 4+ friends in the server; XP only. A run server keeps counting friends who left | `server/Services/FriendService`, `Config/Friends`, `Logic/Friends`, `ProgressionService.addXp` |
| Invite board and Roblox's invite window (also in the Squad tab) | `client/Controllers/Invites`, `Depot` |
| Event "Dead Signal", 2 to 27 January 2027 (UTC): one reward a day, claimed in order | `server/Systems/EventService`, `Config/Event`, `Logic/Event`, `client/UI/EventScreen`, `client/Controllers/EventStage` |
| Trading between players at two booths; both accept, any change takes both acceptances back, 5 s countdown | `server/Services/TradeService`, `shared/Logic/Trade`, `client/UI/Trade`, `Config/Trade` |
| Squads of 2 to 3 | `server/Services/SquadService` (attribute `Squad` on the player) |
| Lobby servers and run servers | `server/Services/Role`, `server/Services/TravelService`, `Config/Places` |
| Signs, pads, counters, lid, sounds | `client/Controllers/Depot` |
| The ride to each map and home again, one cutscene per map | `Config/Travel`, `client/Controllers/TravelStage`, `Cinematic`, `server/Systems/CutsceneService` |
| Light of lobby and maps | `client/Controllers/Look` (folders `LookLobby` and `LookBlock` in ReplicatedStorage) |
| Buttons, countdown, invites, curtain | `client/UI/LobbyHud` |
| What the last extraction brought out: slides in from the right, leaves after 5 s untouched. Waits for windows and for the `Cutscene` attribute | `client/UI/Haul`, saved as `haul` until the depot has shown it |
| Menu: Deploy, Squad | `client/UI/Hideout` |
| Arsenal table: the menu, and the gun with its parts on the table | `client/UI/Workbench`, `client/Controllers/BenchGun` |
| Trading post: Magpie buys what is in the backpack, Anvil sells equipment | `client/UI/Post`, requests `SellItems` and `BuyItems` in `server/Services/HideoutService` |

The attribute `Place` on a player is `Lobby`, `Sector`, or empty while the character loads.
Keys: M opens the menu, X leaves a gate, Y and N answer a squad invite.

## One server or many
Always in Studio, and while `Config/Places` holds a 0, lobby and run share one server (`Role` = `Combined`). One map is loaded at a
time. While nobody is in a run every gate is open; the first player who waits at one decides, and its map loads during the countdown
(`MatchService.want`). The other gates stay closed until nobody waits or plays any more. A slow map holds the departure for up to 30 s. With both place ids set, every group travels to a run server of its own and all four gates are open.

1. A gate's countdown ends. The lobby server saves each player, blocks their stash, and writes a ticket (gate, chosen gear, squad) to MemoryStore.
2. It teleports the group to a reserved server, or to a run of that danger level that still has room and at least 6.5 minutes left.
3. The run server loads the save, reads the ticket, and only now takes the gear out of the stash. A failed journey costs nothing.
4. After the run the save is written first, then the player travels back.
The ride to the map (`Config/Travel`) plays at departure when the lobby knows the map (joining a running run); otherwise the
lobby shows the short gate shot and the run server the ride, before the flyover. The way home names the map next to the gate.
5. Players who left a gate together come back together: to the lobby server they left if it still runs and has room, otherwise to a reserved lobby of their own. The first one back decides (MemoryStore `Homes`).

### Publishing
The ids of "Lobby" and "Maps" are in `src/shared/Config/Places.luau`. Publish the same build to every place of the experience, the start
place included: "Maps" plays the runs, every other place is a lobby. The old and the new build must not run side by side, so restart
the servers afterwards. "Maps" needs a server size of 12 or more. Saves and MemoryStore belong to the experience, not to a place.

## The model
`assets/lobby/Depot7.rbxm` is written by `python run_depot.py models` in `assets/source/map` (`depot.py` holds the hall, `../post` the trading post).
The building itself (hall, gates, columns, crane, lamps, furniture) is in `hub.py`, its bevelled parts in
`hubkit.py`, its pictures in `hubtex.py`; `depot.py` places them and holds stash, arsenal and markers. Approved by Joseph on 2027-01-01. `HZ_90.glb`, `HZ_91.glb` and the 19 "Hub pictures"
have no ids yet: until `ids.py` has read them the hall shows plain shapes. Then run `run_depot.py` again. `unlit` in `depot.build()` names glowing parts that get no light of their own.
`check_loose.py -- depot` lists parts that float. `look_depot.py` takes pictures. Without the file the game uses the grey `Placeholder.luau`.

Folders in `Markers`, all invisible parts: `Spawns`, `Beds`, `Gates` and `Signs` (named 1 to 4; the front of a sign faces the reader), `Crate`,
`CrateHinge`, `CrateSign`, `Sell` and `Buy` (the two counters), `SellView` and `BuyView` (the camera: `Eye` looks at `Aim`), `Medic`, `Lockers` (the stash), `StashHinge`, `Arsenal` (the table in the middle of the arsenal), `ArsenalGun` (middle of its mat; -Z is the left of the screen, +X the far edge), `Walls` (solid), `SoundGenerator`, `SoundStove`, `SoundRadio`, `SoundDrip`, `SoundWind`.
Optional: `Invite` (the board's prompt), `InviteSign`, `Event` (the machine's prompt), `EventSign`, `EventDoors` (26 small lamps named 1 to 26, made visible per player), `EventCore` (middle of the glass tube).
The crate's lid is the model `Geometry/CrateLid`. The lid of the stash chest is `Geometry/StashLid`; modelled closed, it swings 55 degrees round `StashHinge` while the stash is open. Both are optional.

## Tests
`tests/travelscenes.test.luau`: the rides of all eight maps, both ways.
`tests/bench.test.luau`: every part of every gun goes from the arsenal table onto the gun and back.
`tests/lobby.test.luau`: gates, crate, squads, and a walk through the real hall. `tests/travel.test.luau`: lobby, run and way back as three
separate servers. Real teleports, MemoryStore and Roblox Studio have not been tried yet.
