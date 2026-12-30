# Handoff: squad bonus, invite board, event "Dead Signal"

Branch `claude/squad-event`. Never merge into main before Joseph has uploaded the models and given the ids.

- Models: `assets/source/map/event.py` (stage and squad board), placed by `depot.py`. Export with `run_depot.py models` in Blender's python; new meshes are in `UPLOAD TO ROBLOX/Models/HZ_40.glb`.
- Ids: Joseph imports HZ_40.glb in Studio and saves it as `HZ_40.rbxm` into `UPLOAD TO ROBLOX/Saved back`. Then `python ids.py "<that file>"` in `assets/source/map` and `python run_depot.py` again. Until then the lobby shows plain boxes for the new pieces.
- Markers the game uses: `Invite`, `InviteSign`, `Event`, `EventSign`, `EventDoors` (1 to 26), `EventCore`.
- Code: `FriendService`, `EventService`, `Config/Friends`, `Config/Event`, `Logic/Friends`, `Logic/Event`, `EventStage`, `EventScreen`, `Invites`.
