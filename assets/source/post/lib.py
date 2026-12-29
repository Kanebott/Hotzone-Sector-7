"""python lib.py <folder> name [name ...]: builds single pieces of the post and saves each as <folder>/<name>.blend (a collection of that name)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import goods
import traders

KITS = dict(Scale=goods.scale_, Till=goods.till, Ledger=goods.ledger, Small=goods.small, Lantern=goods.lamp_, Hubcap=goods.hub, Clock=goods.clock)
GUNS = 'AssaultRifle BoltRifle Carbine DoubleBarrel LightMachineGun MachinePistol Revolver ServicePistol Shotgun'.split()
ITEMS = 'VestHeavy VestLight MaskT1 MaskT2 MaskT3 Helmet Headset Balaclava Medkit DoctorsKit Bandage Ammo MRE RadAway Filter ScrapMetal Toolset Can OldBanknotes SilverWatch SealedDossier GoldIcon Cloth BackpackSmall BackpackT1 BackpackT2 BackpackT3 EmberCore SparkShard IronHeart'.split()
TRADERS = ('magpie', 'anvil')


def build(name, folder):
    import close
    goods.LIB.clear()
    goods._env = None
    close.STOCK.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if name in KITS:
        L = list(KITS[name]().finish().values())
    elif name in GUNS or name in TRADERS:
        traders.guns()
        L = list(close.gun(name, close.FLIP).children) if name in GUNS else getattr(traders, name)()
        L = [c for o in L for c in (o.children if o.type == 'EMPTY' else [o])]
    else:
        L = [bpy.data.objects.new(name, goods.item(name))]
    bpy.context.view_layer.update()
    c = bpy.data.collections.new(name)
    for o in L:
        w = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = w
        c.objects.link(o)
    bpy.data.libraries.write(os.path.join(folder, name + '.blend'), {c}, path_remap='ABSOLUTE', compress=False)
    print(name, sum(len(o.data.polygons) for o in L), flush=True)


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in sys.argv[2:]:
        build(n, sys.argv[1])
