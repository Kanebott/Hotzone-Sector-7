# Handoff: stash, buying, quests, repairs, skin equip

Joseph's points 8, 9, 10, 11 and 13. Branch `claude/project-thread-xto0aq`. Do not push to main or to the local
HotZone folder until Joseph has given all asset IDs and imports and said to. No new assets or IDs are needed here.

State: finished, all tests pass, build in `build/`. Not tried in Roblox Studio (the screens were checked with the
test renderer only).

- 65 slots: `Game.StashBonusSlots`; the Stash pass still adds 40. What is packed in the backpack takes no slot
  (`Inventory.stored`); putting something back on a full shelf is refused.
- Buying: only what must go to the shelves needs room (`NoRoom` otherwise), see `HideoutService` BuyItems.
- Season quests: all reset every `Season.ResetHours` (12). Points per quest were not changed, so the season can
  now be finished much faster (about 320 points per 12 h against 4,500 for tier 15). Open question for Joseph.
- Repair in the depot: `RepairGun` remote, `Logic/Repair.luau`, REPAIR button and right click.
- Skins: EQUIP / UNEQUIP on the shop's skin cards.
