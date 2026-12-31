# Waiting for uploads (31 Dec)

This branch (`claude/project-thread-8xtw7l`) has main plus `project-thread-xto0aq`, `guns-crates-loot` and
`characters-travel`. All tests pass. `claude/map-redesign` stays out on Joseph's request.

Do not push main or write a build to the HotZone folder until Joseph has sent the asset ids and the ten .rbxm files
(`HotZone\UPLOAD NOW 4\Saved back`, list in its CHECKLIST.txt). Then: apply the ids with the `export.py`/`ids.py`
of each area (`assets/source/{skins,arsenal,weapons,crates,icons,character,mutants,travel}`, see their READMEs),
run `tools/check.sh`, build with rojo, push main, and deliver the build and changed assets to `HotZone\NEW BUILD`.
