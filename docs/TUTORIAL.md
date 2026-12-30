# Starter tutorial: hand-off note

**Goal.** A new player plays one short, extra easy match before the normal gates open. The guide, Flare, pops up with a
speech bubble and has the player do one of everything a match needs.

## Done
- `assets/source/guide/flare.py`: Flare, modelled in Blender (command in the file). `renders/HZ_Guide_Flare.png` is the
  portrait atlas, 1024 x 1024, four cells of 512: talk, point / warn, good.

## Left, in this order
1. Pop-up design (portrait, speech bubble, task line).
2. `Training` block: weight 0, reuses uploaded map art, fixed loot, no random hordes, one or two weak mutants.
3. Guided steps on the server, `UI/Guide.luau` on the client, a saved "tutorial done" flag, a check in `GateService`.
   Players who already have runs count as done. Nothing from the stash is at risk; the reward is fixed and paid once.
4. Tests, type check, Rojo build.
5. Joseph uploads the atlas and gives the asset id. Only then `main` and the local HotZone folder.
