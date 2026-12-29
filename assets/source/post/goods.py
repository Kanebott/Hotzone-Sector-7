"""What lies and hangs in the trading post. Kit pieces in millimetres, item models from the menu icons (assets/source/icons/render.py)."""
import math
import os
import random
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import bpy
from mathutils import Matrix, Vector
import traders  # noqa: puts the other folders on the path
from kit import Kit
from traders import T, Rm, disc, glow, lantern, links, place, pocket_watch, rows

S = 3.57 / 1000                                               # millimetres to studs


def scale_():
    """big hanging dial scale with a brass pan; origin = the hook on top"""
    k = Kit('Scale')
    k.wire([(0, 0, 0), (0, 0, -60)], 8, 'steel'), k.wire([(16 * math.cos(t), 0, 10 + 16 * math.sin(t)) for t in np.linspace(0, 6.28, 17)[:-1]], 5, 'steel', close=True)
    k.turn([(-52, 150), (-46, 162), (40, 162), (46, 150)], 'red', axis='y', z=-230, n=48, smooth=30)
    for y, q in ((-52, -1), (46, 1)):
        k.turn([(y, 146), (y + q * 3, 146)], 'enamel', axis='y', z=-230, n=48)
        k.turn([(y + q * 0, 156), (y + q * 8, 156), (y + q * 8, 144), (y, 144), (y, 156)], 'brass', axis='y', z=-230, n=48)
    for i in range(40):
        a, l = math.radians(-140 + 280 * i / 39), 26 if i % 5 == 0 else 14
        k.wire([(r * math.sin(a), -56, -230 + r * math.cos(a)) for r in (136 - l, 136)], 2 if i % 5 else 3.4, 'dark', n=4)
    a = math.radians(-62)
    k.wire([(-26 * math.sin(a), -60, -230 - 26 * math.cos(a)), (112 * math.sin(a), -60, -230 + 112 * math.cos(a))], 4, 'red', n=6), k.pin(0, -230, 13, -68, -54, 'brass')
    k.box(-34, 34, -412, -388, 60, 'dark', r=6, bevel=4), k.wire([(0, 0, -412), (0, 0, -470)], 7, 'steel')
    for i in range(3):
        b = math.radians(90 + 120 * i)
        links(k, [(0, 0, -470), (205 * math.cos(b), 205 * math.sin(b), -760)], 'steel', 16, 2.6)
    k.turn([(-846, 60), (-838, 120), (-800, 190), (-764, 216), (-758, 220), (-758, 212), (-796, 184), (-832, 116), (-838, 58)], 'brass', axis='z', n=48, smooth=50)
    return k


def till():
    """old cash register, drawer open"""
    k = Kit('Till')
    k.box(-190, 190, 0, 90, 360, 'dark', y=180, r=6, bevel=5), k.box(-170, 170, 14, 76, 200, 'dark', y=-70, r=4, bevel=3)
    for i in range(4):
        k.box(-160 + i * 81, -88 + i * 81, 30, 78, 150, 'steel', y=-76, bevel=1)
        k.box(-154 + i * 81, -94 + i * 81, 60, 84 + 5 * (i % 2), 120, 'note', y=-76, bevel=1)
    k.side([(-0, 90, 6), (0, 90), (0, 91)], 1, 'dark') if False else None
    o = k.front([(40, 90, 10), (350, 90, 10), (350, 330, 40), (230, 340, 60), (60, 170, 20)], -180, 180, 'teal', bevel=6)
    for r in range(4):
        for c in range(7):
            q = (r + .5) / 4
            y, z = 62 + 150 * q, 172 + 150 * q
            k.pin(-132 + c * 44, z + 6, 12, y - 20, y - 6, 'enamel' if (r + c) % 4 else 'red', n=14)
    k.box(-150, 150, 330, 420, 50, 'brass', y=290, r=14, bevel=5), k.box(-134, 134, 346, 404, 8, 'enamel', y=262, r=6, bevel=1)
    k.wire([(186, 200, 200), (230, 190, 210), (236, 120, 330)], 8, 'steel'), k.turn([(320, 14), (326, 20), (350, 20), (356, 12)], 'red', at=236, y=118, axis='z')
    return k


def ledger():
    k = Kit('Ledger')
    for s in (-1, 1):
        k.front([(-110, 0), (110, 0), (110, 14), (-110, 14)], min(0, s * 150), max(0, s * 150), 'white', bevel=2)
        for i in range(9):
            k.wire([(s * 18, -86 + i * 20, 15), (s * (128 - 30 * (i % 3 == 1)), -86 + i * 20, 15)], 1.1, 'dark', n=4)
    k.box(-158, 158, -4, 1, 236, 'leather', bevel=1), k.wire([(60, -40, 20), (150, 60, 24)], 4, 'red', n=8)
    return k


def small():
    """watches, rings, bullets, a loupe tray"""
    k = Kit('Small')
    g = np.random.default_rng(5)
    k.top([(-150, -100, 14), (150, -100, 14), (150, 100, 14), (-150, 100, 14)], 0, 8, 'walnut', bevel=2), k.top([(-140, -90, 10), (140, -90, 10), (140, 90, 10), (-140, 90, 10)], 7, 10, 'rag', bevel=1)
    for i in range(6):
        pocket_watch(k, (-100 + 100 * (i % 3), -42 + 84 * (i // 3), 16), (g.uniform(-.1, .1), g.uniform(-.1, .1), 1), 26 - 3 * (i % 2), ('gold', 'steel', 'brass')[i % 3])
    for i in range(3):
        links(k, [(-120 + 100 * i, 20, 13), (-80 + 90 * i, 0, 13), (-110 + 110 * i, -14, 13)], 'gold' if i % 2 else 'steel', 8, 1.6)
    return k


def lamp_():
    k = Kit('Lantern')
    lantern(k, (0, 0, 0), 1.5)
    return k


def hub():
    """hubcap"""
    k = Kit('Hubcap')
    k.turn([(0, 176), (10, 180), (22, 164), (30, 120), (22, 104), (40, 74), (58, 40), (62, 4)], 'steel', axis='z', n=40, smooth=50)
    for i in range(10):
        a = i * math.pi / 5
        k.wire([(112 * math.cos(a), 112 * math.sin(a), 30), (156 * math.cos(a), 156 * math.sin(a), 26)], 7, 'dark', n=8)
    return k


def clock():
    k = Kit('Clock')
    k.turn([(0, 150), (0, 170), (50, 170), (56, 150), (30, 146), (0, 150)], 'walnut', axis='z', n=40), k.turn([(10, 148), (26, 148)], 'enamel', axis='z', n=40)
    for i in range(12):
        a = i * math.pi / 6
        k.wire([(r * math.sin(a), r * math.cos(a), 28) for r in (112, 134)], 4, 'dark', n=5)
    for a, l, w in ((50, 78, 5), (-64, 112, 3.6)):
        k.wire([(0, 0, 31), (l * math.sin(math.radians(a)), l * math.cos(math.radians(a)), 31)], w, 'dark', n=5)
    return k


import kit
kit.KINDS['note'] = ((.105, .130, .070), (.150, .165, .095), 0, .9, (.2, .2, .14), 0, .9, .3, 'cloth')

# ---------- the game's own items ----------
_src, _env = None, None
LIB = {}


def item(name):
    """mesh of an inventory item, longest side 1, standing on z = 0, front to -y"""
    global _env
    if name in LIB:
        return LIB[name]
    if _env is None:
        f = os.path.join(H, '..', 'icons', 'render.py')
        f = f if os.path.exists(f) else os.environ.get('HZ_ITEMS', '/tmp/w/items_src.py')
        code = open(f).read().split('def mutant_or_none')[0]
        _env = {'__file__': f, '__name__': 'items'}
        exec(compile(code, f, 'exec'), _env)
        shared = _env['M']()
        _env['M'] = lambda: shared
        raw, cache = _env['mat'], {}

        def mat(n, *a, **q):
            if n not in cache:
                cache[n] = raw(n, *a, **q)
            return cache[n]
        _env['mat'] = mat
    E = _env
    jobs = dict(VestLight=lambda: E['vest'](False), VestHeavy=lambda: E['vest'](True), MaskT1=lambda: E['gasmask'](1), MaskT2=lambda: E['gasmask'](2), MaskT3=lambda: E['gasmask'](3), Helmet=E['helmet'], Headset=E['headset'], Balaclava=E['balaclava'],
                Medkit=E['medkit'], DoctorsKit=lambda: E['medkit'](True), Bandage=E['bandage'], Ammo=E['ammobox'], MRE=E['mre'], RadAway=E['radaway'], Filter=E['filt'], ScrapMetal=E['scrap'], Toolset=E['toolset'], RepairKit=E['repairkit'], Can=E['can'],
                OldBanknotes=E['banknotes'], SilverWatch=E['watch'], SealedDossier=E['dossier'], GoldIcon=E['goldicon'], Blueprint=E['blueprint'], Grenade=E['grenade'], Cloth=E['cloth'], **{'Backpack' + n: (lambda i=i: E['backpack'](i)) for i, n in enumerate(('Small', 'T1', 'T2', 'T3'))},
                **{a: (lambda a=a: E['artifact'](a)) for a in ('EmberCore', 'SparkShard', 'LifeVein', 'IronHeart', 'ShadowStone')})
    random.seed(7)
    old = set(bpy.data.objects)
    jobs[name]()
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in old]
    d = bpy.context.evaluated_depsgraph_get()
    V, F, I, mats = [], [], [], []
    for o in new:
        e = o.evaluated_get(d)
        me = e.to_mesh()
        n = len(V)
        V += [tuple(e.matrix_world @ v.co) for v in me.vertices]
        flip = e.matrix_world.determinant() < 0
        for p in me.polygons:
            q = [n + i for i in p.vertices]
            F.append(q[::-1] if flip else q)
            m = me.materials[p.material_index] if len(me.materials) else o.data.materials[0]
            m = m.original
            if m not in mats:
                mats.append(m)
            I.append(mats.index(m))
        e.to_mesh_clear()
    for o in new:
        bpy.data.objects.remove(o)
    A = np.array(V)
    lo, hi = A.min(0), A.max(0)
    k = 1 / (hi - lo).max()
    A = (A - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k
    me = bpy.data.meshes.new('Item' + name)
    me.from_pydata(A.tolist(), [], F)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', I)
    me.polygons.foreach_set('use_smooth', [True] * len(F))
    me.set_sharp_from_angle(angle=math.radians(40))
    LIB[name] = me
    return me
