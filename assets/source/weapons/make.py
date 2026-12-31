"""blender -b --factory-startup --python make.py -- Name [raw] [shots] : builds, bakes and renders one weapon.
raw = no bake (quick look at the shape). Output goes to HZ_OUT."""
import os
import sys
import time
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import kit
import guns

OUT = os.environ['HZ_OUT']
MAKE = dict(AssaultRifle='assault_rifle', LightMachineGun='machine_gun', BoltRifle='bolt_rifle', Carbine='carbine', Shotgun='shotgun', DoubleBarrel='double_barrel',
            ServicePistol='pistol', Revolver='revolver', MachinePistol='machine_pistol', Knife='knife', Crowbar='crowbar', Axe='axe')
NEW = dict(Submachine='submachine', Whisper='whisper', MarksmanRifle='marksman', DrumShotgun='drum_shotgun', HeavySniper='heavy_sniper')   # second set, own upload file
MAKE.update(NEW)


def main(names, *do):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles')
    for name in names.split(','):
        t = time.time()
        k = getattr(guns, MAKE[name])()
        P = k.finish()
        print(name, {n: len(o.data.polygons) for n, o in P.items()}, k.at, flush=True)
        objs = list(P.values())
        if 'raw' not in do:
            kit.unwrap(objs)
            kit.bake(name, objs, OUT)
            bpy.ops.wm.save_as_mainfile(filepath='%s/%s.blend' % (OUT, name), compress=True)
        print('made', round(time.time() - t, 1), flush=True)
        if not bpy.data.lights:
            kit.studio()
        box = [v.co for o in objs for v in o.data.vertices]
        lo, hi = [min(v[i] for v in box) for i in range(3)], [max(v[i] for v in box) for i in range(3)]
        c, s = [(a + b) / 2 for a, b in zip(lo, hi)], max(hi[0] - lo[0], (hi[2] - lo[2]) * 1.7)
        q = 48 if 'raw' in do else 128
        kit.shot('%s/%s_side.jpg' % (OUT, name), (c[0], -s * 1.75, c[2] + s * .05), c, 60, samples=q)
        if 'more' in do:
            kit.shot('%s/%s_left.jpg' % (OUT, name), (c[0] + s * .75, s * 1.0, c[2] + s * .5), c, 55, samples=q)
            kit.shot('%s/%s_near.jpg' % (OUT, name), (lo[0] * .1 + 60, -s * .42, c[2] + s * .2), (min(c[0], 130), 0, 30), 45, samples=q)
        for o in objs:
            bpy.data.objects.remove(o)
        print('done', round(time.time() - t, 1), flush=True)


if '--python' in sys.argv and sys.argv[sys.argv.index('--python') + 1].endswith('make.py'):
  try:
    main(*sys.argv[sys.argv.index('--') + 1:])
  except Exception:
    traceback.print_exc()
    os._exit(1)
