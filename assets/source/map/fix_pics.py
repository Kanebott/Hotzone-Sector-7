"""Pictures of every place fix_loose.py touched: blender -b --factory-startup --python fix_pics.py -- <folder with seen_*.json> <module> <out folder> [HZ_NOFIX=1 for how it was]"""
import importlib, json, os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import look_block, scene
try:
    folder, mod, out, *only = sys.argv[sys.argv.index('--') + 1:]
    L = json.load(open(os.path.join(folder, 'seen_%s.json' % mod)))
    look_block.load(importlib.import_module(mod))
    S = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    seen = set()
    for k, (kind, n, size, g, _, mats, grp, c) in enumerate(L):
        big = max(size)
        if big < (2.5 if g < .5 else 1) or (n, tuple(size)) in seen or only and n not in only[0].split(','):
            continue
        seen.add((n, tuple(size)))
        c, best = Vector(c), None
        for d in ((-.7, -1, .35), (.7, -1, .35), (1, .7, .35), (-.7, 1, .35), (-1, -.5, -.3), (1, .5, -.3), (0, -1, -.5), (0, 1, -.5), (0, 0, -1), (-.6, .8, .9)):
            v = Vector(d).normalized()
            far = big * 1.25 + 4
            hit, p, *_ = S.ray_cast(dg, c + v * (big * .55 + .3), v, distance=far)
            r = (p - c).length if hit else far
            if best is None or r > best[0] * 1.1:
                best = r, v
        r, v = best
        scene.shot(os.path.join(out, '%s_%03d_%s.jpg' % (mod[6:], k, n)), tuple(c + v * max(r - .5, 1.2)), tuple(c), 24 if r < big * 1.1 else 30, (480, 320), .3)
except Exception:
    traceback.print_exc()
    os._exit(1)
