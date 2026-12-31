"""python textures.py : draws the pictures of the blood effect (needs numpy) into UPLOAD TO ROBLOX/Snipers/Pictures.
HZ_BloodSplash  4x4 flipbook, a burst of strings and drops that tears apart; white with grey shading, the emitter gives the colour
HZ_BloodDrop    one flying drop, its head at the top
HZ_BloodMist    4x4 flipbook, a fine spray cloud that thins out
HZ_BloodSpot    a drop that has hit the ground"""
import os
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import vfxtex as vt
vt.OUTPUT_DIR = os.path.join(H, '..', '..', '..', 'UPLOAD TO ROBLOX', 'Snipers', 'Pictures')

R = np.random.default_rng(11)
STRINGS = []                                                 # direction, reach, width, bend, when it lets go
for i in range(17):
    a = i / 17 * 2 * np.pi + R.uniform(-.28, .28)
    STRINGS.append((a, R.uniform(.42, .93) * (1.05 if np.cos(a - 1.1) > .2 else .8), R.uniform(.045, .12), R.uniform(-.22, .22), R.uniform(.0, .25)))
DROPS = [(R.uniform(0, 2 * np.pi), R.uniform(.35, .97), R.uniform(.012, .045), R.uniform(.7, 1.3)) for _ in range(46)]


def lit(field, size, depth=.05):
    """wet shading out of the shape itself: light from the upper left, dark lower rim"""
    h = np.sqrt(np.clip(field, 0, depth) / depth)
    gy, gx = np.gradient(h, 2 / size)
    return np.clip(.62 + (-gx - gy) * .016 * -1 + (h - .5) * .22, .25, 1) + np.clip((gx + gy) * .02 - .22, 0, .4)


def splash(t, size):
    x, y = vt.tex_coords(size)
    wx, wy = vt.tex_warp(x, y, .07, 4, 3)
    g = float(vt.tex_ease(min(t / .55, 1), 2.6))             # flies out
    gone = max(0., (t - .22) / .78)                          # and is torn from the middle
    f = np.full_like(x, -1.)
    core = .30 * (.5 + .5 * g) - gone * .62
    if core > .02:
        f = np.maximum(f, vt.tex_blob(wx, wy, core, 7, .75, 5))
    for a, reach, w, bend, free in STRINGS:
        r1 = .10 + (reach - .10) * g
        r0 = np.clip((gone - free * .5) * 1.25, 0, 1) * r1 * .97
        if r1 - r0 < .02:
            continue
        n = np.array((-np.sin(a), np.cos(a)))
        d = np.array((np.cos(a), np.sin(a)))
        P = [d * (r0 + (r1 - r0) * q) + n * bend * np.sin(q * 2.6) * r1 * .5 for q in (0, .33, .66, 1)]
        k = 1 - .55 * gone
        f = np.maximum(f, vt.tex_stroke(wx, wy, vt.tex_curve(P, 20), lambda u, w=w, k=k: w * k * (.95 - .72 * u + .5 * np.exp(-((u - .97) / .06) ** 2))))
    for a, reach, r, v in DROPS:
        q = reach * min(1.0, g * v * .95 + gone * .10)
        s = r * (1 - .75 * gone) * min(1, t * 8 + .3)
        ca, sa = np.cos(a), np.sin(a)
        u, w = x * ca + y * sa - q, -x * sa + y * ca
        f = np.maximum(f, s - np.hypot(u / (1.9 - .7 * t), w))
    hole = vt.tex_noise(size, 6, 3, 21)
    f = np.where(hole < gone * .62, np.minimum(f, (hole - gone * .62) * .5), f)
    f = np.minimum(f, .985 - np.hypot(x, y))
    return vt.tex_edge(f, 0, .010), lit(f, size)


def mist(t, size):
    x, y = vt.tex_coords(size)
    r = np.hypot(*vt.tex_warp(x, y, .22, 3, 8))
    n = vt.tex_noise(size, 5, 5, 31)
    grain = vt.tex_noise(size, 40, 2, 5)
    R_ = .34 + .58 * float(vt.tex_ease(t, 2.2))
    a = np.clip((R_ - r) / (R_ * .75), 0, 1) ** 1.1 * vt.tex_edge(n + grain * .12, .42 + .36 * t, .16)
    return a * (1 - t) ** .7 * np.clip((1 - np.hypot(x, y)) * 8, 0, 1), .55 + .5 * n


def drop(size):
    x, y = vt.tex_coords(size)
    f = np.maximum(vt.tex_stroke(x, y, vt.tex_curve([(0, .52), (.03, .1), (-.02, -.4), (0, -.92)], 30), lambda u: .50 * (1 - u) ** 1.25 + .012), .27 - np.hypot(x, (y - .55) / 1.15))
    return vt.tex_edge(f, 0, .02), lit(f, size, .2)


def spot(size):
    x, y = vt.tex_coords(size)
    wx, wy = vt.tex_warp(x, y, .10, 4, 12)
    f = vt.tex_blob(wx, wy, .40, 9, .55, 4)
    q = np.random.default_rng(4)
    for _ in range(15):
        a, r = q.uniform(0, 2 * np.pi), q.uniform(.50, .88)
        s = q.uniform(.018, .06)
        u, w = x * np.cos(a) + y * np.sin(a) - r, -x * np.sin(a) + y * np.cos(a)
        f = np.maximum(f, s - np.hypot(u / 1.8, w))
        if r < .72:
            f = np.maximum(f, vt.tex_stroke(wx, wy, [(np.cos(a) * .3, np.sin(a) * .3), (np.cos(a) * r, np.sin(a) * r)], [.10, .02]))
    n = vt.tex_noise(size, 6, 4, 3)
    return vt.tex_edge(f, 0, .012), np.clip(.55 + .35 * n + .35 * np.clip(.05 - f, 0, .05) / .05 * -1 + .12, .2, 1)


vt.draw_flipbook('HZ_BloodSplash', splash, fps=40)
vt.draw_flipbook('HZ_BloodMist', mist, fps=30)
vt.draw_texture('HZ_BloodDrop', drop, 256)
vt.draw_texture('HZ_BloodSpot', spot, 512)
for n in ('HZ_BloodSplash', 'HZ_BloodMist'):
    os.replace(os.path.join(vt.OUTPUT_DIR, n + '.flipbook.png'), os.path.join(vt.OUTPUT_DIR, n + '.png'))
for n in ('HZ_BloodSplash', 'HZ_BloodMist'):
    os.remove(os.path.join(vt.OUTPUT_DIR, n + '.flipbook.json'))
