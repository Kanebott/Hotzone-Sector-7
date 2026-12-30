"""FLARE, the guide of the starter run, in millimetres, looking to -y. Same kit, cloth and wear as the two traders (../post/traders.py).
blender -b --factory-startup -P flare.py -- <out.png> <pose> <view> [w] [h] [samples] [clear]
pose: talk, point, warn, good.  view: full, bust, back, portrait.  clear = transparent background, for the speech panel."""
import math
import os
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, 'shim')] + [os.path.join(H, '..', q) for q in ('post', 'mutants', 'weapons', 'arsenal', 'map')]
import bpy
import numpy as np
import traders as tr
from traders import T, Rm, buckle, disc, glow, look, place, rows, sag
from soft import Cloth, V, ball, chain, cone, folds, hand, loft, ring, slab
import kit
from kit import Kit

kit.KINDS.update(
    signal=((.46, .115, .020), (.30, .066, .014), 0, .9, (.50, .24, .11), 0, .9, .7, 'cloth'),
    signal2=((.20, .050, .014), (.14, .036, .012), 0, .93, (.30, .12, .06), 0, .9, .5, 'cloth'),
    shine=((.62, .62, .55), (.46, .46, .41), 0, .38, (.30, .29, .26), 0, .7, .8, 'cloth'),
    padded=((.060, .048, .034), (.040, .032, .024), 0, .68, (.20, .14, .09), 0, .6, .7, 'leather'),
    mask=((.040, .046, .038), (.026, .030, .026), 0, .55, (.10, .10, .085), 0, .5, .6, 'grain'),
)
AMBER = (1., .42, .05)

# her left arm (viewer's right): elbow, wrist, fingers, palm, curl, thumb
POSES = dict(
    talk=((338, -36, 1130), (300, -262, 1218), (.38, -.74, .42), (-.1, .35, 1), (.10, .16, .24, .34), .1),
    point=((348, -30, 1150), (352, -262, 1300), (.62, -.55, .56), (.1, .1, -1), (0, .96, 1, 1), .75),
    warn=((352, -40, 1170), (322, -232, 1392), (.10, -.12, 1), (0, -1, -.1), (.02, .0, .02, .06), .0),
    good=((346, -46, 1160), (300, -262, 1322), (-.80, -.52, .06), (-.52, .80, 0), (.98, 1, 1, 1), None),
)


def flare(pose='talk'):
    k, out = Kit('Flare'), []
    A = lambda c, n, m, h=6., **q: out.append(c.mesh('Flare' + n, m, h, **q))
    shR, elR, wrR = V(-204, 26, 1392), V(-352, -34, 1190), V(-322, -200, 1408)          # viewer's left: holds the burning flare up
    e, w, way, palm, curl, thumb = POSES[pose]
    shL, elL, wrL = V(204, 26, 1392), V(*e), V(*w)
    legs = Cloth(folds(9, (1, 1, .9), .013, 2.5, 5))
    for s in (-1, 1):
        legs.add(chain([(s * 88, 30, 880), (s * 106, 4, 520), (s * 112, 30, 240)], [108, 82, 76]), k=30)
    A(legs, 'Legs', 'pants', 8)
    out += tr.boots('Flare', 112, 26)
    for s in (-1, 1):
        A(Cloth().add(ball((s * 107, -76, 540), (60, 36, 80)), k=5).keep(slab((s * 107, -110, 540), (80, 64, 86), 18), 10), 'Knee%d' % s, 'rubber', 6)
    # signal jacket with reflecting bands
    F = folds(8., (1, 1, .42), .0118, 2.4, 11., [(elR, 95, 8), (elL, 95, 8), ((0, 0, 960), 200, 5)])
    j = Cloth(F).add(loft([(800, 0, 20, 224, 168), (930, 0, 18, 204, 152), (1060, 0, 16, 200, 150), (1220, 0, 20, 214, 152), (1370, 0, 26, 212, 138), (1450, 0, 26, 144, 108), (1490, 0, 24, 108, 92)], 2.2), k=10)
    j.add(chain([shR, elR, wrR], [90, 78, 58]), chain([shL, elL, wrL], [90, 78, 58]), k=34)
    solid = Cloth(F)
    solid.L = list(j.L)
    for a, b in ((elR, wrR), (elL, wrL)):
        u = (b - a) / np.linalg.norm(b - a)
        j.cut(cone(b - u * 30, b + u * 90, 45, 45), k=5)
    A(j, 'Jacket', 'signal', 5)

    def on(name, mat, box, up=5., thick=16, h=4.5):
        A(Cloth(F).add(solid.shell(thick, up), k=1).keep(box, 4), name, mat, h, smooth=1)

    def band(name, a, b, t, half, mat, up=5.):                                          # round a limb
        c, u = a + (b - a) * t, (b - a) / np.linalg.norm(b - a)
        on(name, mat, cone(c - u * half, c + u * half, 112, 112).__class__(lambda P: np.maximum(np.abs((P - c) @ u) - half, np.linalg.norm(P - c, axis=-1) - 124), c - 126, c + 126), up)
    on('Hem', 'signal2', slab((0, 0, 822), (400, 400, 22), 5), 7)
    on('Shine', 'shine', slab((0, 0, 905), (400, 400, 17), 3), 5)
    for n, a, b in (('R', elR, wrR), ('L', elL, wrL)):
        band('Shine' + n, a, b, .46, 15, 'shine')
        band('Cuff' + n, a, b, .84, 20, 'signal2', 7)
    band('Arm', shL, elL, .52, 40, 'white', 7), band('ArmA', shL, elL, .37, 5, 'red', 9), band('ArmB', shL, elL, .68, 5, 'red', 9)
    on('PatchA', 'patchA', slab(elR + V(-20, -60, 0), (90, 80, 44), 10, (0, 30, 0)), 6)
    on('PatchB', 'patchB', slab((150, -140, 1000), (46, 120, 40), 8, (0, 12, 0)), 6)
    on('Belt', 'leather', slab((0, 0, 962), (400, 400, 24), 4), 10, 20), buckle(k, (0, -166, 962), (0, -1, 0), 32, 24, 'brass')
    # chest rig
    torso = Cloth().add(loft([(1030, 0, 16, 206, 154), (1220, 0, 20, 218, 156), (1390, 0, 26, 200, 138)], 2.4), k=10)
    v = Cloth(folds(2, (1, 1, 1), .02, 1)).add(torso.shell(28, 13), k=1).keep(slab((0, -60, 1180), (196, 240, 128), 22), 12)
    A(v, 'Rig', 'olive2', 5)
    for s in (-1, 1):
        k.wire([(s * 118, -168, 1290), (s * 124, -128, 1412), (s * 128, -30, 1482), (s * 132, 90, 1470), (s * 140, 176, 1380)], 5, 'strap', w=22, n=8, smooth=70)
        buckle(k, (s * 121, -158, 1352), (0, -1, .25), 19, 15, 'steel')
    for i, x in enumerate((-138, -46, 46, 138)):                                        # pouches
        o = rows(k, lambda: (k.box(-38, 38, 0, 104, 48, 'cloth', r=9, bevel=7), k.box(-41, 41, 66, 112, 56, 'cloth', r=9, bevel=7), k.box(-8, 8, 50, 84, 61, 'strap', r=3, bevel=2)))
        place(o, T(x, -186 + abs(x) * .17, 1062) @ Rm(-x * .12, 'Z') @ Rm(180, 'Z'))
    for i in range(7):                                                                  # signal flares in loops
        x = -126 + 42 * i
        c = V(x, -186 + abs(x) * .18, 1202)
        disc(k, c, (0, 0, 1), 14.5, 92, 'red', 18, [(0, 14.5), (78, 14.5), (84, 12), (92, 12)])
        disc(k, c + V(0, 0, 78), (0, 0, 1), 15.6, 20, 'brass' if i % 3 else 'white', 18)
    P = [(x, -205 + abs(x) * .18, 1236) for x in np.linspace(-156, 156, 13)]
    k.wire(P, 4, 'strap', w=13, n=8, smooth=70)
    # scarf
    sc = Cloth(folds(8, (.6, .6, 1.4), .021, 2.5, 8))
    sc.add(ring((0, 0, 1462), 116, 42, (12, 0, 0), .95), ring((3, -8, 1500), 102, 36, (16, 7, 0), .98), chain([(58, -100, 1470), (84, -156, 1400), (82, -178, 1336)], [34, 30, 24]), k=20)
    A(sc, 'Scarf', 'check', 5)
    # head: rubber face, respirator, goggles, padded tanker helmet with earphones
    hd = V(0, -30, 1640)
    A(Cloth().add(ball(hd + (0, -8, 0), (92, 104, 116)), cone(hd + (0, 24, -80), hd + (0, 34, -160), 76, 86), k=26), 'Face', 'mask', 4.5)
    A(Cloth(folds(1.2, (1, 1, 1), .04, .6)).add(ball(hd + (0, -92, -54), (56, 50, 46)), ball(hd + (0, -66, -78), (70, 56, 38)), k=24), 'Respirator', 'rubber', 3.5)
    disc(k, hd + V(0, -134, -56), (0, -1, -.16), 25, 16, 'dark', 28, [(0, 25), (10, 25), (14, 22), (16, 15)])
    for q in range(3):
        disc(k, hd + V(0, -149, -46 - 10 * q), (0, -1, -.16), 2.6, 3, 'steel', 8)
    for s in (-1, 1):
        at, d = hd + V(s * 48, -108, -72), (s * .74, -.62, -.26)
        disc(k, at, d, 35, 40, 'olive', 30, [(0, 24), (6, 33), (12, 35), (30, 35), (35, 32), (35, 26), (31, 24)])
        for r in (9, 17):
            disc(k, at + V(*d) * 30, d, r, 2.6, 'steel', 22)
        k.wire([hd + V(s * 56, -98, -50), hd + V(s * 92, -52, -34), hd + V(s * 112, 8, -30)], 4, 'leather', w=11, n=8, smooth=60)
    helm = Cloth(folds(1., (1, 1, 1), .02, .5, 3)).add(ball(hd + (0, 10, 18), (114, 126, 122)), k=6)
    for x in (-74, -38, 0, 38, 74):                                                     # padded ribs, brow to nape
        r = math.sqrt(1 - (x / 122) ** 2)
        helm.add(chain([hd + V(x, 10 - 122 * r * math.cos(a), 18 + 120 * r * math.sin(a)) for a in np.radians(np.linspace(20, 176, 34))], 15.5), k=5)
    helm.add(chain([hd + V(118 * math.sin(a), 8 - 126 * math.cos(a), 60 + 4 * math.cos(a)) for a in np.radians(np.linspace(-104, 104, 30))], 17), k=6)
    for s in (-1, 1):
        helm.add(chain([hd + V(s * 104, 0, 30), hd + V(s * 104, -8, -40), hd + V(s * 82, -22, -92)], [44, 44, 26]), k=22)
    helm.cut(ball(hd + (0, -112, -14), (84, 88, 74)), ball(hd + (0, -100, -84), (72, 86, 70)), k=12)
    A(helm, 'Helmet', 'padded', 4)
    for s in (-1, 1):
        disc(k, hd + V(s * 128, 0, -4), (s, 0, 0), 47, 30, 'olive', 34, [(0, 44), (5, 48), (17, 48), (24, 42), (27, 30), (27, 24)])
        disc(k, hd + V(s * 154, 0, -4), (s, 0, 0), 25, 6, 'steel', 28)
        disc(k, hd + V(s * 158, 0, -4), (s, 0, 0), 9, 6, 'brass', 16)
    g0 = hd + V(0, -112, 16)
    for s in (-1, 1):
        d, c = V(s * .20, -1, .0), g0 + V(s * 44, 0, 0)
        disc(k, c, d, 41, 26, 'dark', 34, [(-18, 36), (0, 40), (18, 40), (24, 36), (24, 31), (14, 30), (-18, 36)])
        disc(k, c + d * 17, d, 42, 7, 'brass', 34, [(0, 41), (0, 43), (7, 43), (7, 34), (0, 41)])
        o = rows(k, lambda: k.turn([(0, 33), (3, 31), (7, 20), (9, 3)], 'lens', axis='z', n=30))
        place(o, T(*(c + d * 17)) @ look(d))
        o[0].data.materials[0] = glow('FlareEyes', (1., .26, .0), .32)
        k.wire([c + V(s * 34, 10, 0), hd + V(s * 112, -46, 20), hd + V(s * 128, 34, 30), hd + V(s * 70, 142, 34)], 5, 'leather', w=15, n=8, smooth=60)
    k.wire([g0 + V(-9, -14, 4), g0 + V(9, -14, 4)], 5.5, 'brass', n=8)
    # radio on the back: box, dials, whip aerial with a rag, cable to the earphone
    y0 = 178
    o = rows(k, lambda: (k.box(-158, 158, 1080, 1520, 150, 'olive', y=y0 + 82, r=16, bevel=7), k.box(-164, 164, 1500, 1532, 160, 'teal', y=y0 + 82, r=8, bevel=4), k.box(-164, 164, 1090, 1116, 160, 'park', y=y0 + 82, r=6, bevel=4)))
    for i, (x, r, m) in enumerate(((-112, 21, 'dark'), (-58, 15, 'brass'), (-12, 15, 'dark'))):
        disc(k, (x, y0 + 60, 1532), (0, 0, 1), r, 24, m, 18)
    k.wire([(30, y0 + 40, 1532), (30, y0 + 40, 1572), (96, y0 + 40, 1572), (96, y0 + 40, 1532)], 5, 'steel', n=8)
    disc(k, (136, y0 + 70, 1530), (0, 0, 1), 20, 40, 'rubber', 18, [(0, 20), (26, 16), (40, 9)])
    top = [(136, y0 + 70, 1560), (150, y0 + 78, 1900), (186, y0 + 96, 2230), (232, y0 + 120, 2420)]
    k.wire(top, 3.6, 'steel', n=8), disc(k, top[-1], (.3, .1, 1), 8, 14, 'red', 12)
    rag = Cloth(folds(6, (.5, 1, 1), .03, 2, 4)).add(slab((226, y0 + 96, 2130), (62, 3.4, 34), 3, (0, 12, 0)), k=3)
    A(rag, 'Pennant', 'signal', 4)
    c = [hd + V(-152, 12, -36), hd + V(-196, 60, -110), hd + V(-150, 120, -190), V(-120, y0 + 60, 1470)]
    k.wire([tuple(p) for p in c], 5, 'dark', n=8)
    # hands, gloves; the flare
    A(Cloth(folds(1.4, (1, 1, 1), .05, .6)).add(*hand(wrR + V(6, -14, 16), (.55, -.80, .10), (.80, .55, 0), (.90, .92, .95, .98), .8, 1, 1.04), k=7), 'HandR', 'glove', 3)
    fingers = hand(wrL + (wrL - elL) * .05, way, palm, curl, thumb or 0, -1, 1.04, spread=.20)
    if thumb is None:                                                                   # thumb up
        o = wrL + V(*way) * 34 + V(0, 0, 26)
        fingers = fingers[:-3] + chain([o, o + V(-10, -8, 40), o + V(-12, -10, 78), o + V(-2, -4, 104)], [17, 15, 13.5, 12])
    A(Cloth(folds(1.4, (1, 1, 1), .05, .6)).add(*fingers, k=7), 'HandL', 'glove', 3)
    for n, a, b in (('R', elR, wrR), ('L', elL, wrL)):
        u = (b - a) / np.linalg.norm(b - a)
        A(Cloth(folds(2, (1, 1, 1), .03, 1.5, 3)).add(cone(b - u * 30, b + u * 16, 56, 50), k=8), 'Glove' + n, 'leather', 4)
    g, u = wrR + V(6, -14, 16) + V(.55, -.80, .10) * 72 + V(.80, .55, 0) * 30, V(-.10, -.06, 1)
    u /= np.linalg.norm(u)
    disc(k, g - u * 86, u, 16, 250, 'red', 22, [(0, 15), (4, 17), (236, 17), (250, 14)])
    disc(k, g - u * 90, u, 18, 26, 'brass', 22), disc(k, g + u * 128, u, 18.4, 12, 'white', 22)
    k.finish()
    out += list(k.done.values())
    tip = g + u * 170
    g_ = np.random.default_rng(5)
    side = np.cross(u, (0, 1, 0))
    for name, r, h, col, pw, n in (('Fire', 34, 128, (1., .070, .008), 3.4, 11), ('Heat', 17, 66, (1., .34, .06), 9., 5)):      # tongues of fire that spit to all sides
        f = Cloth().add(ball(tip + u * r * .5, r * .95), k=8)
        for i in range(n):
            q = g_.uniform(-1, 1)
            d = u * (1.25 - abs(q) * .75) + side * q * .85 + V(0, g_.uniform(-.5, .3), 0)
            f.add(cone(tip + u * 6, tip + d * h * g_.uniform(.7, 1.1), r * .62, 1.5), k=9)
        o = f.mesh('Flare' + name, 'red', 3, smooth=1)
        o.data.materials[0] = glow(name, col, pw)
        if name == 'Heat':
            o.data.transform(T(0, -30, 0))
        out.append(o)
    for i in range(26):                                                                 # sparks
        q = g_.uniform(-1, 1)
        d = u * g_.uniform(.35, 1.5) + side * q + V(0, g_.uniform(-.6, .2), 0)
        c, l = tip + d * g_.uniform(95, 210), g_.uniform(5, 15)
        o = rows(k, lambda: k.wire([tuple(c), tuple(c + d * l)], g_.uniform(1.4, 2.8), 'red', n=6))[0]
        k.parts[k.now].remove(o)
        o.data.materials[0] = glow('Heat', AMBER, 9.)
        out.append(o)
    L = bpy.data.lights.new('FlareLight', 'POINT')
    L.energy, L.color, L.shadow_soft_size = 1.9e7, (1, .22, .06), 26
    q = bpy.data.objects.new('FlareLight', L)
    q.location = tip + u * 40 + V(0, -40, 0)
    bpy.context.scene.collection.objects.link(q)
    return out


VIEW = dict(tr.VIEW, portrait=((-160, -2500, 1560), (6, -40, 1492), 80), full=((-760, -4900, 1500), (0, 40, 1170), 62), back=((2300, 3900, 1900), (0, 100, 1170), 62))


def main(path, pose='talk', view='bust', w=600, h=700, n=24, clear=''):
    import close
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tr.stage([])
    if clear:
        bpy.data.objects.remove(bpy.data.objects['Floor_Body'])
    if pose == 'cast':                                                                  # next to Magpie, to compare
        flare('good')
        close.group('m', tr.magpie(), T(900))
    else:
        flare(pose)
    s = bpy.context.scene
    close.cpu(int(n))
    eye, to, lens = VIEW[view]
    close.cam(eye, to, lens, (int(w), int(h)), .1)
    s.render.film_transparent = bool(clear)
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA' if clear else 'RGB'
    s.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
