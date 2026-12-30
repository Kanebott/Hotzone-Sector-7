# Handoff: quests tab

Task (Joseph): fill the inventory's QUESTS tab with simple quests that pay money, guns or attachments by difficulty.
Item value is core to the game. Do not push to main or to the local HotZone folder until Joseph has given all
asset IDs and imports and said to.

State: finished on this branch, all tests pass, build in `build/`. No new assets or asset IDs.
- Quests and rewards: `src/shared/Config/Quests.luau` (change numbers there), rules in `src/shared/Logic/Quests.luau`.
- Tab: `src/client/UI/Menu/Quests.luau`. Claiming: `ClaimQuest` in `server/Services/HideoutService.luau`.
- Test: `tests/quests.test.luau`; pictures via `PREVIEW_DIR=... lune run tests/client.test.luau <sourcemap>`.
Left: merge with the other threads' branches (expect a conflict in `build/`: rebuild with rojo after merging).
The stud-ui skill was not available, so the tab uses the game's existing menu style.
