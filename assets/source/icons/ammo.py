"""blender -b --factory-startup --python ammo.py -- [name...] : ammunition of the sniper rifles, a box with loose rounds in front (HZ_OUT)"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as r
import face


def round_(m, tip, x, y, z, h, rad, lying=None):
    """one cartridge: rim, case with a shoulder, pointed bullet; lying = its direction on the ground"""
    p = [(.92, 0), (1, .02), (1, .05), (.86, .06), (.86, .085), (1, .10), (.95, .60), (.62, .68), (.60, .76)]
    b = [(.56, .75), (.57, .82), (.44, .90), (.24, .96), (.05, 1)]
    a = (math.cos(math.radians(lying)), math.sin(math.radians(lying)), 0) if lying is not None else (0, 0, 1)
    face.lathe(m.brass, [(q * rad, t * h) for q, t in p], (x, y, z), a, 40, bev=0)
    face.lathe(tip, [(q * rad, t * h) for q, t in b], (x, y, z), a, 40, bev=0)


def crate(m, body, lid, lines, size=(1.9, 1.0, .95)):
    w, d, h = size
    r.box(body, size, (0, .45, h / 2), bev=.06)
    r.box(lid, (w + .08, d + .08, .22), (0, .45, h + .02), bev=.05)
    for x in (-w * .34, w * .34):
        r.box(m.steel, (.12, d + .12, .3), (x, .45, h - .02), bev=.02)
    for i, (t, s) in enumerate(lines):
        r.text(m.ink, t, s, (0, -.062, .52 - i * .27))


def marksman():
    m = r.M()
    crate(m, m.olive, m.olive2, [('7.62x54', .3), ('MARKSMAN', .17)])
    for i, x in enumerate((-.62, -.28, .06)):
        round_(m, m.copper, x, -.42 - .05 * (i % 2), 0, 1.02, .125)
    round_(m, m.copper, .30, -.62, .125, 1.02, .125, 14)


def sniper():
    m = r.M()
    crate(m, m.sand, m.sand2, [('.338 LM', .32), ('MATCH', .18)])
    for i, x in enumerate((-.60, -.20, .20)):
        round_(m, m.black, x, -.46 - .05 * (i % 2), 0, 1.22, .15)
    round_(m, m.black, .44, -.70, .15, 1.0, .15, 16)


def heavy():
    m = r.M()
    crate(m, m.steelbox, m.steelbox2, [('.50 AP', .36), ('ANTI MATERIEL', .13)], (2.0, 1.0, 1.0))
    for i, x in enumerate((-.66, -.06)):
        round_(m, m.redtip, x, -.56, 0, 1.75, .225)
    round_(m, m.redtip, .32, -.86, .225, 1.25, .225, 14)


JOBS = dict(AmmoMarksmanRifle=marksman, AmmoSniperRifle=sniper, AmmoHeavySniper=heavy)
M0 = r.M


def M():
    m = M0()
    m.copper = r.mat('copper', '7a3c1c', 'b8683a', .3, .95, 6, .1)
    m.black = r.mat('blacktip', '141416', '2a2a2c', .35, .8, 6, .1)
    m.redtip = r.mat('redtip', '7d1712', 'b32a1e', .35, .5, 6, .1)
    m.sand, m.sand2 = r.mat('sand', '7c6a4a', 'a18d66', .7), r.mat('sand2', '665638', '8b7851', .7)
    m.steelbox, m.steelbox2 = r.mat('grey', '34393c', '565d60', .55, .4), r.mat('grey2', '26292b', '43494c', .55, .4)
    return m


r.M = M
if '--' in sys.argv:
    for name in sys.argv[sys.argv.index('--') + 1:] or JOBS:
        r.reset()
        JOBS[name]()
        r.shoot(name, 384, 384, az=22, el=17)
        print('@@', name, flush=True)
