"""Paints a skin onto a weapon: every texel of the weapon's picture knows where on the gun it lies (geo.py), so patterns run across
all pieces without seams. x = towards the muzzle, y = left, z = up, in millimetres."""
import os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import bpy

MATS = ['blue', 'park', 'steel', 'dark', 'poly', 'bake', 'wood', 'walnut', 'ash', 'red', 'olive', 'leather', 'white', 'brass', 'strap', 'sand']
BODY, FURN = ('blue', 'park', 'red', 'olive'), ('wood', 'walnut', 'ash', 'poly', 'bake', 'leather', 'sand')
SIZE = 2048


def hx(c):
    c = '#' + ''.join(q * 2 for q in c[1:]) if isinstance(c, str) and len(c) == 4 else c
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) if isinstance(c, str) else np.asarray(c, np.float32)


def sm(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    a, b, t = np.asarray(a, np.float32), np.asarray(b, np.float32), np.asarray(t, np.float32)
    if (a.ndim and a.shape[-1] == 3) or (b.ndim and b.shape[-1] == 3):
        t = t[..., None] if t.ndim else t
    return a + (b - a) * t


def ramp(t, stops):
    """colour along a list of (position, '#rrggbb')"""
    p, c = [s[0] for s in stops], np.array([hx(s[1]) for s in stops])
    return np.stack([np.interp(t, p, c[:, i]) for i in range(3)], -1).astype(np.float32)


_P = np.random.RandomState(7).permutation(1024)
_G = np.random.RandomState(8).normal(size=(1024, 3))
_G = (_G / np.linalg.norm(_G, axis=1, keepdims=True)).astype(np.float32)
_J = np.random.RandomState(9).rand(1024, 3).astype(np.float32)


def _h(i, j, k):
    return _P[(_P[(_P[i & 1023] + j) & 1023] + k) & 1023]


def threaded(f):
    """splits the points over the processor's cores"""
    def g(p):
        if len(p) < 50000:
            return f(p)
        with ThreadPoolExecutor(8) as e:
            r = list(e.map(f, np.array_split(p, 24)))
        return tuple(np.concatenate(q) for q in zip(*r)) if isinstance(r[0], tuple) else np.concatenate(r)
    return g


@threaded
def perlin(p):
    f = np.floor(p)
    i = f.astype(np.int32)
    d = (p - f).astype(np.float32)
    w = d * d * d * (d * (d * 6 - 15) + 10)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                g = _G[_h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c)]
                v = g[:, 0] * (d[:, 0] - a) + g[:, 1] * (d[:, 1] - b) + g[:, 2] * (d[:, 2] - c)
                out = out + v * (w[:, 0] if a else 1 - w[:, 0]) * (w[:, 1] if b else 1 - w[:, 1]) * (w[:, 2] if c else 1 - w[:, 2])
    return out


def fbm(p, octaves=4, gain=.5):
    """about -1..1"""
    s, a, t = 0, 1., 0
    for o in range(octaves):
        s, t = s + a * perlin(p * 2 ** o + 17.3 * o), t + a
        a *= gain
    return s / t * 1.7


@threaded
def cells(p):
    """3D cells: nearest distance, distance to the border, a random number per cell"""
    i = np.floor(p).astype(np.int32)
    n = len(p)
    d1, d2, ident = np.full(n, 9., np.float32), np.full(n, 9., np.float32), np.zeros(n, np.int32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                q = i + (a, b, c)
                h = _h(q[:, 0], q[:, 1], q[:, 2])
                d = np.sqrt((((q + _J[h]) - p) ** 2).sum(1)).astype(np.float32)
                near = d < d1
                d2 = np.where(near, d1, np.minimum(d2, d))
                ident = np.where(near, h, ident)
                d1 = np.where(near, d, d1)
    return d1, d2 - d1, _J[ident, 0]


def picture(path, data=False):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'                # raw numbers as stored
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return a


class Gun:
    def __init__(s, name, geo, base):
        d = np.load('%s/geo_%s.npz' % (geo, name))
        s.name, s.mask = name, d['mask']
        m = s.mask
        P, S, T, E = (d[k][m].astype(np.float32) for k in 'PSTE')
        s.P, s.S = P, S
        s.x, s.y, s.z = P.T
        s.mat, s.part = d['mat'][m], d['part'][m]
        s.ao, s.hollow = np.clip(E[:, 1], 0, 1), np.clip(E[:, 2], 0, 1)
        s.edge = sm(1 - E[:, 0], .006, .10) * sm(s.ao, .5, .88)
        s.lo, s.hi = P.min(0), P.max(0)
        s.side = np.sign(-S[:, 1])                           # 1 = right side of the gun
        s.flat = sm(np.abs(S[:, 1]), .25, .55)               # 1 = faces sideways
        s.base = {}
        for ch in 'CRMN':
            s.base[ch] = picture('%s/HZ_%s_%s.jpg' % (base, name, ch))[m][:, :3]
        # millimetres per texel
        Q = d['P']
        dx = np.linalg.norm(Q[:, 1:] - Q[:, :-1], axis=2)[m[:, 1:] & m[:, :-1]]
        s.mm = float(np.median(dx[dx > 0]))
        s.wide = float(np.percentile(np.abs(P[:, 1]), 80))
        s.v = s.z + S[:, 2] * np.clip(s.wide - np.abs(s.y), 0, 60)   # pictures run on over the top instead of smearing
        s.fine = fbm(P * .5, 3)
        s.mid = fbm(P * .05, 5)
        s.big = fbm(P * .012, 4)

    def on(s, *kinds, part=None):
        k = np.isin(s.mat, [MATS.index(q) for n in kinds for q in ((n,) if isinstance(n, str) else n)])
        if part:
            k &= s.part == ['Body', 'Bolt', 'Magazine'].index(part)
        return k.astype(np.float32)

    def box(s, x0, x1, z0=-999, z1=999, soft=.4):
        return sm(s.x, x0 - soft, x0 + soft) * sm(-s.x, -x1 - soft, -x1 + soft) * sm(s.z, z0 - soft, z0 + soft) * sm(-s.z, -z1 - soft, -z1 + soft)

    def art(s, path, wrap=True):
        """samples a drawing of the side view. art.js draws x from lo-10 to hi+10 and z from hi+20 down to lo-20 (see frame).
        a second drawing name@L.png has the writing the right way round for the left side."""
        a = picture(path)
        left = path.replace('.png', '@L.png')
        if os.path.exists(left):
            r = s.side < 0
            return np.where(r[:, None], s._pick(picture(left), wrap), s._pick(a, wrap))
        return s._pick(a, wrap)

    def _pick(s, a, wrap):
        H, W = a.shape[:2]
        x0, x1, z0, z1 = s.frame()
        u = (s.x - x0) / (x1 - x0)
        v = ((s.v if wrap else s.z) - z0) / (z1 - z0)
        fx, fy = np.clip(u * W - .5, 0, W - 1.001), np.clip(v * H - .5, 0, H - 1.001)
        i, j = fx.astype(np.int32), fy.astype(np.int32)
        fx, fy = (fx - i)[:, None], (fy - j)[:, None]
        return (a[j, i] * (1 - fx) + a[j, i + 1] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx) * fy

    def frame(s):
        return frame(s.lo, s.hi)


def frame(lo, hi):
    return float(np.floor(lo[0] - 10)), float(np.ceil(hi[0] + 10)), float(np.floor(lo[2] - 20)), float(np.ceil(hi[2] + 20))


class Coat:
    """layers of paint over the bare weapon"""

    def __init__(s, g):
        s.g = g
        n = len(g.x)
        s.C, s.R, s.M = g.base['C'].copy(), g.base['R'][:, 0].copy(), g.base['M'][:, 0].copy()
        s.H, s.G = np.zeros(n, np.float32), np.zeros(n, np.float32)
        s.new = np.zeros(n, np.float32)                      # where there is paint at all
        s.glows = False

    def lay(s, mask, color=None, metal=None, rough=None, height=None, glow=None):
        mask = np.asarray(mask, np.float32) * np.ones(len(s.R), np.float32)
        if color is not None:
            s.C = mix(s.C, hx(color), mask)
        if metal is not None:
            s.M = mix(s.M, metal, mask)
        if rough is not None:
            s.R = mix(s.R, rough, mask)
        if height is not None:
            s.H = s.H + mask * height
        if glow is not None:
            s.G, s.glows = mix(s.G, glow, mask), True
        s.new = np.maximum(s.new, mask)
        return s

    def pic(s, a, where=1., **k):
        """a sampled drawing (r, g, b, alpha)"""
        return s.lay(a[:, 3] * where, np.clip(a[:, :3], 0, 1), **k)

    def finish(s, wear=.25, metal=('#b9b4aa', 1., .28), shade=.55, light=.10, grime=.25, scratch=.3):
        """edges, corners and small use marks, only where there is paint"""
        g, n = s.g, s.new
        lin = np.abs(perlin(g.P * (.012, .5, .5))) if scratch else 1.
        line = sm(-lin, -.010, 0) * sm(g.mid, .10, .45) * scratch if scratch else 0.
        s.R = np.clip(s.R + g.mid * .05 * n + line * .15 * n, .06, 1)
        s.C = s.C * (1 + (g.fine * .025 + g.mid * .03) * n)[:, None]
        s.C = mix(s.C, np.clip(s.C * 1.25 + .06, 0, 1), g.edge * light * 4 * n * (1 - s.G))
        worn = sm(g.edge * .75 + g.mid * .55 + g.fine * .12, .92 - wear * .75, 1.02 - wear * .6) * sm(g.ao, .5, .8) * (wear > 0) * n
        s.C, s.M, s.R = mix(s.C, hx(metal[0]), worn), mix(s.M, metal[1], worn), mix(s.R, metal[2], worn)
        s.G = s.G * (1 - worn)
        s.H = s.H - worn * .06
        dark = 1 - shade * (1 - sm(g.ao, .15, .95)) * n * (1 - s.G)
        s.C = s.C * dark[:, None]
        dirt = sm(1 - g.ao, .35, .9) * grime * n
        s.C, s.R, s.M = mix(s.C, hx('#1a1612'), dirt), mix(s.R, .85, dirt), s.M * (1 - .7 * dirt)
        s.C = np.clip(s.C, .012, .97)
        return s

    def maps(s):
        g = s.g
        m = g.mask
        full = lambda v, z: _full(m, v, z)
        H = full(s.H, 0.)
        Pm = np.zeros((SIZE, SIZE), np.float32)
        gx, gy = np.zeros_like(H), np.zeros_like(H)
        ok = m[:, 2:] & m[:, :-2]
        gx[:, 1:-1] = np.where(ok, (H[:, 2:] - H[:, :-2]) / (2 * g.mm), 0)
        ok = m[2:] & m[:-2]
        gy[1:-1] = np.where(ok, (H[2:] - H[:-2]) / (2 * g.mm), 0)
        gx, gy = np.clip(gx, -1.6, 1.6)[m], np.clip(gy, -1.6, 1.6)[m]
        N = g.base['N'] * 2 - 1
        N[:, :2] *= (1 - .35 * s.new)[:, None]               # paint fills the grain of the wood a little
        N = np.stack([N[:, 0] - gx, N[:, 1] - gy, np.maximum(N[:, 2], .2)], 1)
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        return dict(C=full(s.C, .05), R=full(s.R, .5), M=full(s.M, 0.), N=full(N * .5 + .5, (.5, .5, 1.)), **(dict(E=full(np.clip(s.G, 0, 1), 0.)) if s.glows else {}))


def _full(m, v, z):
    a = np.empty(m.shape + (() if v.ndim == 1 else (3,)), np.float32)
    a[...] = z
    a[m] = v
    return a


def save(a, path, quality=92):
    h, w = a.shape[:2]
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    px = np.ones((h, w, 4), np.float32)
    px[..., :a.shape[2]] = np.clip(a, 0, 1)
    im = bpy.data.images.new('save', w, h, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw, im.file_format = path, 'PNG' if path.endswith('png') else 'JPEG'
    im.save(quality=quality) if path.endswith('jpg') else im.save()
    bpy.data.images.remove(im)
