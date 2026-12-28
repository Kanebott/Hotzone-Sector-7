# Hotzone: Sector 7

Extraction roguelite for Roblox. Go in, get loot, get out, and manage the radiation that is trying to kill you.
All text in the game is English.

| Folder | In Studio |
|---|---|
| `src/shared` | `ReplicatedStorage.Shared`: configs, pure game logic, remotes, types |
| `src/server` | `ServerScriptService.Server`: services and run systems (server-authoritative) |
| `src/client` | `StarterPlayerScripts.Client`: controllers and UI |
| `assets/blocks` | `ServerStorage.Blocks`: city blocks, see [docs/BLOCKS.md](docs/BLOCKS.md) |
| `tests`, `tools` | headless checks |
| `build` | the latest built place file |

`rojo serve` syncs into Studio. `tools/check.sh` runs every check and builds `build/Hotzone-Sector-7.rbxl`.
