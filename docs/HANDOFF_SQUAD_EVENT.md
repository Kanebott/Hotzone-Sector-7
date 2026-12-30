# Handoff: squad bonus, invite board, event "Dead Signal"

Branch `claude/squad-event`. Never merge into main before Joseph has uploaded the models and given the ids.

- Models: `assets/source/map/event.py` (stage and squad board), placed by `depot.py`. Export with `run_depot.py models` in Blender's python; new meshes are in `UPLOAD TO ROBLOX/Models/HZ_40.glb`.
- Ids: Joseph imports HZ_40.glb in Studio and saves it as `HZ_40.rbxm` into `UPLOAD TO ROBLOX/Saved back`. Then `python ids.py "<that file>"` in `assets/source/map` and `python run_depot.py` again. Until then the lobby shows plain boxes for the new pieces.
- Markers the game uses: `Invite`, `InviteSign`, `Event`, `EventSign`, `EventDoors` (1 to 26), `EventCore`.
- Code: `FriendService`, `EventService`, `Config/Friends`, `Config/Event`, `Logic/Friends`, `Logic/Event`, `EventStage`, `EventScreen`, `Invites`.

## State, 2026-12-30
Done: models, markers, code, claim screen, tests (friends, event, eventscreen and all older ones pass), build in `build/`.
Left: mesh ids from Joseph (see above), rebuild, a try in Roblox Studio and on a live server (invite window, friend checks, lamps and signs have only run
in the simulated tests), then copy build and changed assets to his HotZone folder and merge into main after his go-ahead.
Not guaranteed: that an invited friend lands in the same lobby server. Roblox decides that.
