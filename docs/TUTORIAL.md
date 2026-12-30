# Starter tutorial: hand-off note

**Goal.** A new player plays one short, extra easy match before the normal gates open. The guide, Flare, pops up with a
speech bubble and has the player do one of everything a match needs. How it works: `SYSTEMS.md`, "The starter tutorial".

## Done
- Flare: `assets/source/guide/flare.py` (Blender, command in the file) and the portrait atlas
  `UPLOAD TO ROBLOX/Guide pictures/HZ_Guide_Flare.png`, 1024 x 1024, four cells of 512: talk, point / warn, good.
- Pop-up design: `assets/source/guide/HZ_Guide_Popup.svg`. Drag it into Figma; texts and panels stay editable.
- The training run, the pop-up in the game, and `tests/tutorial.test.luau`, which plays all of it.
  Pictures of every step: `PREVIEW_DIR=/some/folder tools/check.sh tutorial` (`PREVIEW_TOUCH=1` for a phone).

## Left, in this order
1. Joseph uploads the atlas. Put its id into `ATLAS` in `src/shared/Config/GuideArt.luau`. Until then a name plate shows.
2. Play it once in Studio on a new save: the test has no physics, pathfinding or rendering.
3. Rebuild, merge into `main`, copy the build and `Guide pictures` into the local HotZone folder. Not before step 1.
