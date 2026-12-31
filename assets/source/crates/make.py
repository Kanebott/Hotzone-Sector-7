"""blender -b --factory-startup --python make.py -- CratesA|CratesB : builds and bakes five crates onto one set of pictures.
baked/<sheet>.blend, pictures to HZ_OUT (default out/). The Glow parts are not baked: they are neon in the game."""
import os
import sys
import time
import traceback
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import bpy
import crates
from crates import kit

OUT = os.environ.get('HZ_OUT', os.path.join(H, 'out'))


def main(sheet):
    t = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles')
    os.makedirs(OUT, exist_ok=True), os.makedirs(os.path.join(H, 'baked'), exist_ok=True)
    objs = []
    for i, (n, f) in enumerate(crates.SHEETS[sheet].items()):
        P = f().finish()
        for j, (part, o) in enumerate(P.items()):
            assert len(o.data.polygons) < 20000, (o.name, len(o.data.polygons))
            o.location.x = (i * 3 + j) * 500               # apart, or they darken each other
            if part != 'Glow':
                objs.append(o)
    kit.unwrap(objs, .0022, 'CONVEX' if sheet == 'CratesB' else 'CONCAVE')          # concave islands overlapped here
    print('unwrapped', round(time.time() - t), flush=True)
    kit.bake_joined(sheet, objs, OUT, 2048, 24)
    for o in bpy.data.objects:
        o.location.x = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, 'baked', sheet + '.blend'), compress=True)
    print('baked', round(time.time() - t), flush=True)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)
