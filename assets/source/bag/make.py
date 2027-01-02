"""blender -b --factory-startup --python make.py : builds the drop bag and bakes it onto one set of pictures.
baked/DropBag.blend, pictures to HZ_OUT (default out/). The Glow part is not baked: it is neon in the game."""
import os
import sys
import traceback
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import bpy
import bag
from bag import kit

OUT = os.environ.get('HZ_OUT', os.path.join(H, 'out'))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles')
    os.makedirs(OUT, exist_ok=True), os.makedirs(os.path.join(H, 'baked'), exist_ok=True)
    P = bag.drop_bag().finish()
    for o in P.values():
        assert len(o.data.polygons) < 20000, (o.name, len(o.data.polygons))
    P['Gear'].location.x = 600                               # apart, or the emptied bag keeps the shadow of the gear
    P['Glow'].location.x = 1200
    kit.unwrap([P['Body'], P['Gear']], .0022)
    kit.bake_joined('DropBag', [P['Body'], P['Gear']], OUT, 2048, 24)
    for o in P.values():
        o.location.x = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, 'baked', 'DropBag.blend'), compress=True)


try:
    main()
except Exception:
    traceback.print_exc()
    os._exit(1)
