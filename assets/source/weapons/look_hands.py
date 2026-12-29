"""blender -b --factory-startup --python look_hands.py -- [bake] : builds the hands and shows them on their weapons"""
import os
import sys
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import kit
import guns
import hands
from make import MAKE, OUT


def main(*do):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    k = hands.hands()
    H = k.finish()
    print({n: len(o.data.polygons) for n, o in H.items()}, flush=True)
    if 'bake' in do:
        for i, o in enumerate(H.values()):
            o.location.x = i * 1500
        kit.unwrap(list(H.values()))
        kit.bake('Hands', list(H.values()), OUT)
        for o in H.values():
            o.location.x = 0
        bpy.ops.wm.save_as_mainfile(filepath=OUT + '/Hands.blend', compress=True)
    kit.studio()
    for gun, right in (('AssaultRifle', 'Pistol'), ('BoltRifle', 'Stock'), ('ServicePistol', 'Pistol'), ('Axe', 'Fist')):
        g = getattr(guns, MAKE[gun])()
        P = g.finish()
        left = g.at['left']
        for n, o in H.items():
            o.hide_render = n not in (right, left and left[3])
        if left:
            H[left[3]].location = left[:3]
        f = 1. if gun in ('AssaultRifle', 'BoltRifle') else .62
        kit.shot('%s/H_%s_r.jpg' % (OUT, gun), (150 * f, -900 * f, 160 * f), (110 * f, 0, 0), 50, samples=40)
        kit.shot('%s/H_%s_l.jpg' % (OUT, gun), (320 * f, 800 * f, 260 * f), (110 * f, 0, 0), 50, samples=40)
        for o in P.values():
            bpy.data.objects.remove(o)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)
