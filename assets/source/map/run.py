"""Builds one block in a background Blender: blender -b --factory-startup --python run.py -- <module> <Id> [export] [models[=first]] [shot=name:ex,ey,ez:tx,ty,tz:lens[:exposure] ...]
Shots go to the folder in HZ_SHOTS. Several can run side by side; the open Blender window is not needed."""
import importlib
import os
import sys
import time
import traceback
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import export
import furniture
import look_block
import scene


def main(mod, bid, *do):
    t = time.time()
    M = importlib.import_module(mod)
    shots = [d[5:].split(':') for d in do if d.startswith('shot=')]
    if shots:
        B = look_block.load(M)
    else:
        B = M.build()
        for p in M.ground(B['foot']):
            B['P'][p.name] = p
            B['puts'].append((p.name, 0., 0., 0., 0., 'Ground'))
        export.finish(B)
    print('built', round(time.time() - t, 1))
    if 'export' in do:
        B['furniture'] = furniture.reachable(B, bid, furniture.spots(B))
        print('furniture', len(B['furniture']), dict(sorted(Counter(t[0] for t in B['furniture']).items())))
        print(export.block(B, bid))
        print(look_block.stats(B))
    for d in [d for d in do if d.startswith('models')]:             # models=60: new files start at HZ_60, when other branches took the numbers before
        print(export.models(B, int(d[7:] or 0)))
    sky = bpy.context.scene.world.node_tree.nodes['Background'].inputs[1] if shots else None
    for n, e, to, lens, *x in shots:
        sky.default_value = .85 if float(e.split(',')[2]) > -4 else .10
        scene.shot(os.path.join(os.environ['HZ_SHOTS'], n + '.jpg'), tuple(map(float, e.split(','))), tuple(map(float, to.split(','))), float(lens), **({'exposure': float(x[0])} if x else {}))
    print('done', round(time.time() - t, 1))


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)
