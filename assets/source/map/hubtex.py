"""Surfaces of the hub building, drawn with the tools of tex.py: blender -b --factory-startup --python hubtex.py [-- name ...]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import tex
from tex import C, N, blur, cracks, grey, mix, save, spec, step

Y, X = np.mgrid[0:N, 0:N].astype(float)


def chips(amount, lo=.44, hi=.70):
    """small ragged chips that gather: 0..1, and their distance field"""
    f = .5 * spec(1.5, 8, 120) + .3 * spec(1.1, 30, 400) + .2 * spec(.8, 90, 500)
    f = (f - f.mean()) / f.std()
    return f - amount + 1.5 * step(spec(1.9, 1, 7), lo, hi)


def floor():
    """poured slabs 12 x 12 with saw-cut joints, rubbed smooth by boots and wheels; 24 studs"""
    j = N / 2
    d = np.minimum.reduce([X % j, j - X % j, Y % j, j - Y % j])
    joint, edge = 1 - step(d, 2.2, 3.8), 1 - step(d, 4, 16)
    v = tex.RN.random((2, 2))[(Y // j).astype(int), (X // j).astype(int)]
    big, mid, g, fine = spec(2.1, 1, 9), spec(1.6, 4, 60), spec(1., 30, 512), spec(.5, 120, 512)
    stones = step(spec(.9, 70, 260), .66, .76)
    worn = step(big + .5 * (mid - .5), .44, .66)             # polished paths
    oil = step(spec(2.2, 2, 24), .69, .80)
    cr = cracks(.0026, 1.5, 80, step(spec(2, 1, 6), .54, .66))
    f = chips(3.2) * 1.
    chip = step(f + 1.5 * edge, .2, .35)
    t = .50 + .05 * (v - .5) + .17 * (mid - .5) + .10 * (big - .5) + .09 * (g - .5) + .07 * (fine - .5) + .05 * stones + .05 * worn
    col = grey(t, .075) * (1 - .07 * oil - .46 * joint - .10 * edge - .42 * cr)[..., None]
    col = mix(col, grey(.47 + .2 * (g - .5), .09), chip * .8)
    h = .10 * g + .05 * fine - 1.1 * joint - .7 * cr - .55 * chip - .05 * worn + .08 * stones * (1 - worn)
    save('Floor', col, h, .66 - .24 * worn - .10 * oil + .22 * joint + .14 * chip + .12 * (g - .5), 2.4)


def plaster():
    """trowelled plaster under old paint, near white for tinting; few chips; 24 studs"""
    big, mid, g, fine = spec(2.1, 1, 9), spec(1.7, 3, 50), spec(1.1, 20, 400), spec(.6, 90, 512)
    trowel = spec(1.5, 8, 200, .5, 2.2)
    streak = spec(1.4, 6, 200, 1, 12)
    f = chips(3.5, .50, .74)
    off, ring = step(f, .10, .16), step(f, -.34, -.28)
    lip = step(f, -.55, -.34) - ring
    cr = cracks(.0024, 2, 90, step(spec(2, 1, 6), .55, .66))
    t = .87 + .07 * (big - .5) + .07 * (mid - .5) + .05 * (trowel - .5) + .03 * (fine - .5) + .03 * lip
    col = mix(mix(grey(t, .035), grey(t * .88, .09), ring), grey(.60 + .22 * (g - .5) + .1 * (fine - .5), .10), off)
    dirt = .10 * step(streak, .42, .18) + .10 * step(big, .55, .9)
    col = col * (1 - dirt[..., None] * C(.8, 1, 1.18)) * (1 - .38 * cr)[..., None]
    save('Plaster', col, .30 * trowel + .07 * g - .30 * ring - .5 * off + .25 * lip - .6 * cr, .70 + .18 * off - .08 * (mid - .5) + .06 * (fine - .5), 2.5)


def steel():
    """thick workshop paint on steel, near white for tinting: brushed on, scratched, small chips down to dark metal; 16 studs"""
    big, mid, g, fine = spec(2., 1, 9), spec(1.5, 5, 90), spec(1., 30, 480), spec(.6, 100, 512)
    brush = spec(1.2, 10, 400, 6, .6)
    f = chips(3.35, .46, .72)
    bare, halo = step(f, .12, .22), step(f, -.5, .12)
    scr = np.zeros((N, N))
    for a, b in ((3, 7), (-5, 4), (1, 9)):                   # long fine scratches in three directions
        n = spec(1., 40, 500, abs(a) * .5, abs(b) * .5)
        scr = np.maximum(scr, step(n, .79, .84))
    streak = spec(1.35, 8, 240, 1, 13)
    down = np.zeros((N, N))
    for i in range(1, 10):
        down = np.maximum(down, np.roll(bare, i * 7, 0) * (1 - i / 10))
    down = blur(down, 2.5) * step(streak, .45, .62) * (1 - bare)
    t = .87 + .08 * (big - .5) + .05 * (mid - .5) + .04 * (brush - .5) + .03 * (fine - .5)
    metal = mix(C(.19, .17, .16), C(.40, .25, .16), step(g, .48, .66))
    col = mix(mix(grey(t, .02), C(.66, .50, .37), np.clip(.30 * halo + .55 * down, 0, 1)), metal, bare)
    col = mix(col, grey(.97 * t, .0), .35 * scr * (1 - bare)) * (1 - .08 * step(streak, .44, .2))[..., None]
    save('Steel', col, .30 * (1 - bare) + .015 * brush + .10 * g * bare - .04 * scr, .46 + .34 * bare + .08 * halo + .10 * (mid - .5) + .10 * scr, 2.2)


def beton():
    """concrete cast against narrow boards (along u), tie holes, damp; 16 studs"""
    n = 12
    bh = N / n
    row = np.floor(Y / bh).astype(int) % n
    fy = Y % bh
    v, w = tex.RN.random(n)[row], tex.RN.random(n)[row]
    seam = 1 - step(np.minimum(fy, bh - fy), .5, 3.)
    grain = spec(1.1, 3, 500, 3., .22)
    grain = np.take_along_axis(grain, (X.astype(int) + (row * 237)) % N, 1)
    big, mid, g, fine = spec(2.1, 1, 9), spec(1.6, 4, 60), spec(1., 30, 500), spec(.6, 100, 512)
    pits = step(spec(.8, 90, 512), .76, .88)
    q = N / 4
    hole = np.hypot((X % q) - q / 2, (Y % (N / 2)) - bh * 1.5)
    cone, core = 1 - step(hole, 8, 10), 1 - step(hole, 3.5, 5)
    streak = spec(1.4, 5, 160, 1, 11)
    cr = cracks(.0026, 1.5, 70, step(big, .5, .64))
    t = .62 +   .05 * (v - .5) + .06 * (grain - .5) + .12 * (mid - .5) + .10 * (big - .5) + .05 * (fine - .5)
    col = grey(t, .055) * (1 - .22 * seam - .22 * pits - .24 * cone - .4 * core - .34 * cr)[..., None]
    col = col * (1 - (.13 * step(streak, .44, .16))[..., None] * C(.8, 1, 1.12))
    save('Beton', col, .30 * w + .32 * grain + .05 * g - .5 * seam - .4 * pits - .8 * cone - .6 * core - .5 * cr, .80 + .10 * (g - .5) - .12 * step(big, .6, .85), 2.6)


def fabric():
    """heavy canvas, near white for tinting; 4 studs"""
    n = 96
    u, v = X / N * n * np.pi, Y / N * n * np.pi
    over = (np.floor(X / N * n) + np.floor(Y / N * n)) % 2
    weave = np.where(over > 0, abs(np.sin(u)) ** .6 * (.75 + .25 * abs(np.sin(v))), abs(np.sin(v)) ** .6 * (.75 + .25 * abs(np.sin(u))))
    big, mid, fine = spec(2., 1, 8), spec(1.5, 5, 80), spec(.6, 80, 512)
    t = .74 + .17 * (weave - .5) + .16 * (big - .5) + .10 * (mid - .5) + .06 * (fine - .5)
    save('Fabric', grey(t, .05), .5 * weave + .25 * mid, .88 + .06 * (fine - .5), 1.1)


def oak():
    """one piece of planed timber, grain along v, light for tinting; 5 studs"""
    warp = spec(2., 1, 10, .7, 3.) - .5
    rings = .5 + .5 * np.sin(2 * np.pi * (X / N * 9 + 3.2 * warp))
    grain, pore = spec(1., 6, 512, .18, 4.), step(spec(.7, 60, 512, .25, 6.), .64, .8)
    big = spec(2., 1, 8)
    t = .68 + .10 * (rings - .5) + .20 * (grain - .5) + .10 * (big - .5) - .12 * pore
    col = np.dstack([t * 1.05, t * .86, t * .66])
    worn = step(big + .3 * (grain - .5), .58, .78) * .35
    col = mix(col, grey(.66 + .2 * (grain - .5), .12), worn)
    save('Oak', col, .30 * grain + .12 * rings - .4 * pore, .58 + .16 * worn + .12 * pore, 1.1)


def paint():
    """floor paint that boots have worn through (transparent holes), white for tinting; 8 studs"""
    big, mid, g, fine = spec(1.9, 1, 9), spec(1.5, 5, 90), spec(1., 30, 500), spec(.6, 100, 512)
    f = .45 * mid + .35 * g + .20 * fine + .30 * (big - .5)
    al = 1 - step(f, .535, .60) * .92
    save('Paint', grey(.86 + .10 * (mid - .5) + .06 * (fine - .5), .03), alpha=al)


ALL = (floor, plaster, steel, beton, fabric, oak, paint)
if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for f in ALL:
        if not only or f.__name__ in only:
            tex.RN = np.random.default_rng(700 + ALL.index(f))      # every picture alone gives the same result
            f()
