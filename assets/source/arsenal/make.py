"""python make.py <Attachments|SniperParts|Bench|Kit> [size]: builds and bakes one set into baked/<set>.blend, with one set of pictures (HZ_OUT, default out/).
Attachments = the first 12 parts on one sheet; SniperParts = the 7 that came with the sniper rifles; Bench = the work bench; Kit = the red gun stand, tool case, lamp, loose things and hanging tools."""
import os
import sys
import time
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import bpy
import bench
import parts
from bench import kit

OUT = os.environ.get('HZ_OUT', os.path.join(H, 'out'))
NEW = parts.sniperparts.SNIPER
SETS = dict(Attachments=[v[0] for n, v in parts.ALL.items() if n not in NEW], SniperParts=[v[0] for v in NEW.values()], Bench=[bench.bench], Kit=[bench.stand, bench.case, bench.clutter, bench.lamp, bench.tools, bench.hooks])


def cpu():
    s = bpy.context.scene
    s.render.engine, s.cycles.device = 'CYCLES', 'CPU'


def main(name, size=2048):
    if 'gpu' not in os.environ.get('HZ_BAKE', ''):
        kit.gpu = cpu                                        # the cloud machine has no graphics card
    t = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles')
    os.makedirs(OUT, exist_ok=True), os.makedirs(os.path.join(H, 'baked'), exist_ok=True)
    objs = []
    for f in SETS[name]:
        k = f()
        for o in k.finish().values():
            o.name = k.name
            objs.append(o)
    print({o.name: len(o.data.polygons) for o in objs}, round(time.time() - t), flush=True)
    kit.unwrap(objs, .003)
    print('unwrapped', round(time.time() - t), flush=True)
    for i, o in enumerate(objs):                             # apart, or they darken each other
        o.location.x = i * 5000
    kit.bake(name, objs, OUT, int(size), 12)
    for o in objs:
        o.location.x = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, 'baked', name + '.blend'), compress=True)
    print('baked', round(time.time() - t), flush=True)


if __name__ == '__main__':
    main(*(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]))
