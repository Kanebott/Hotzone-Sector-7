# Handoff: quests tab

Task (Joseph): fill the inventory's QUESTS tab with simple quests that pay money, guns or attachments by difficulty.
Item value is core to the game. Do not push to main or to the local HotZone folder until Joseph has given all
asset IDs and imports and said to.

Done: config (`src/shared/Config/Quests.luau`), rules (`src/shared/Logic/Quests.luau`), saved progress,
tracking of searches, kills, extractions and hauled loot, `ClaimQuest` request.
Left: the tab itself (`src/client/UI/Menu/Quests.luau`), tests (`tests/quests.test.luau`, `tests/client.test.luau`,
add to `tools/check.sh`), screenshots, `rojo build` into `build/`.
