# Developer tools

Panel: **F4** or the DEV button. **T** teleports to where you look. While flying: Space up, Left Ctrl down.

Who: the UserIds in `src/server/Services/Admins.luau` (apex_minecraft, Kanebott10). The server checks every action.

| Page | Tools |
|---|---|
| Me | fly, noclip, god mode, invisible to monsters, x-ray (players and monsters), speed x1/2/4/8, heal |
| Players | go to, bring, heal, kill, kick, pick who gets spawned items |
| Teleport | where you look, exits, loot places (in a raid) |
| Items | any item into a raid backpack |
| Enemies | spawn any monster, remove all |
| World | day, night, automatic |

Value is loss or gain, so the tools cannot make any:
- A spawned item is bound: it never reaches a stash, a trade booth or the trader.
- A raid a tool touched is a **test raid** for that player. Their own gear comes home or is lost as usual; nothing
  found does, and it counts for no XP, quests, season or statistics. XP and quests stop from the moment it starts.
- Monsters spawned with the tools give nothing.
- There is deliberately no command for rubles or for putting items into a stash.
