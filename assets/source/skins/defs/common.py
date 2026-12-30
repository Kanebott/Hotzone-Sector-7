from paint import *


def wraps(g, c, where, dirx, pitch=11., color='#8f959b', dark='#4d5358', tilt=.35):
    """strips of cloth wound round a piece. dirx: unit vector (x, z) along the piece"""
    a = g.x * dirx[0] + g.z * dirx[1]
    b = -g.x * dirx[1] + g.z * dirx[0]
    t = a + tilt * g.side * b * .6 + g.mid * 2.2 + np.sin(b * .09 + g.side) * 1.2
    k = np.floor(t / pitch)
    f = t / pitch - k
    tone = _J1[(k.astype(int) * 37) % 1024]
    weave = np.sin(t * 5.2) * np.sin((b + g.y * g.S[:, 2]) * 5.2)
    fold = np.sin(f * 9 + g.mid * 5) * .5 + .5
    col = mix(hx(dark), hx(color), .35 + .5 * sm(f, .0, .30) + .15 * fold)
    col = col * (.86 + .24 * tone + weave * .05)[:, None]
    col = mix(col, hx('#1b1d20'), sm(-f, -.09, 0) * .85)
    h = sm(f, 0, .10) * .9 - f * .35 + fold * .12 + weave * .035
    return c.lay(where, col, 0., .93, h)


_J1 = np.random.RandomState(4).rand(1024)


def cracks(g, scale, warp=.35, shift=0.):
    q = g.P * scale + shift
    w = np.stack([fbm(q * 1.7 + 5, 3), fbm(q * 1.7 + 31, 3), fbm(q * 1.7 + 77, 3)], 1)
    return cells(q + w * warp)


def lattice(g, pitch, rot=45., w=.1):
    """crossed lines in the side view; returns lines 0..1 and the distance pattern"""
    a = np.radians(rot)
    u, v = (g.x * np.cos(a) + g.v * np.sin(a)) / pitch, (-g.x * np.sin(a) + g.v * np.cos(a)) / pitch
    d = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
    return sm(-d, -w, -w * .5), d


def scales(g, w, h, rot=0., row=.5):
    """overlapping scales in the side view: distance to the scale's own centre (0..1) and a number per scale"""
    a = np.radians(rot)
    x, y = g.x * np.cos(a) + g.v * np.sin(a), -g.x * np.sin(a) + g.v * np.cos(a)
    best, num, py = np.full(len(x), 9., np.float32), np.zeros(len(x)), np.zeros(len(x), np.float32)
    r0 = np.floor(y / h)
    done = np.zeros(len(x), bool)
    for k in (2, 1, 0, -1):                                  # the row in front covers the one behind
        r = r0 + k - 1
        off = (r % 2) * .5
        i = np.round(x / w - off)
        dx, dy = (x / w - off - i) * 2, (y - (r + 1) * h) / h
        d = np.sqrt((dx / 1.08) ** 2 + ((dy) / 1.55) ** 2)
        hit = ~done & (d < 1) & (dy < 1.4)
        best = np.where(hit, d, best)
        num = np.where(hit, (i * 53 + r * 97) % 1024, num)
        py = np.where(hit, dy, py)
        done |= hit
    return np.minimum(best, 1), _J1[num.astype(int) % 1024], py
