"""Surface pictures of Sector 7, drawn with numpy, every one seamless. Runs inside Blender (needs bpy only for saving).
run() -> out/tex/HZ_<Name>_<C|N|R>.png   C = colour (tinted ones stay near white), N = normal (OpenGL), R = roughness."""
import os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'tex')
N = 1024
RN = np.random.default_rng(1986)


# ---------- tools ----------
def spec(beta=1.8, lo=1, hi=400, sx=1., sy=1.):
    """seamless cloud noise 0..1; sx, sy > 1 squeeze that direction (sy=9 gives long vertical streaks)"""
    f = np.fft.fftfreq(N) * N
    X, Y = np.meshgrid(f * sx, f * sy)
    r = np.hypot(X, Y)
    A = np.where((r >= lo) & (r <= hi), 1 / np.maximum(r, 1) ** beta, 0)
    z = np.fft.ifft2(np.fft.fft2(RN.standard_normal((N, N))) * A).real
    return np.clip(.5 + (z - z.mean()) / z.std() / 5, 0, 1)


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, r):
    X, Y = np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N))
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (X * X + Y * Y))).real


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def grey(t, warm=.03):
    return np.dstack([t, t * (1 - warm * .45), t * (1 - warm * 1.2)])


def cracks(width=.005, lo=1.5, hi=60, where=None):
    c = step(width - abs(spec(2.05, lo, hi) - .5), 0, width)
    return c if where is None else c * where


def blocks(cols, rows, gap, bond=.5, wob=0., soft=2.2):
    """masonry -> mask (1 on the block), two random numbers per block, distance to the edge in pixels"""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    if wob:
        x = x + wob * (spec(1.6, 2, 40) - .5) * 60
        y = y + wob * (spec(1.6, 2, 40) - .5) * 40
    bh, bw = N / rows, N / cols
    r = np.floor(y / bh).astype(int) % rows
    q = (x + (r % 2) * bond * bw) % N
    c = np.floor(q / bw).astype(int) % cols
    fx, fy = q % bw, y % bh
    d = np.minimum(np.minimum(fx, bw - fx), np.minimum(fy, bh - fy))
    return step(d, gap * .5, gap * .5 + soft), RN.random((rows, cols))[r, c], RN.random((rows, cols))[r, c], d


def write(name, a):
    """a: h x w x 3|4, 0..1, first row on top"""
    import bpy
    os.makedirs(OUT, exist_ok=True)
    a = np.clip(np.asarray(a, 'f4'), 0, 1)
    if a.ndim == 2:
        a = np.dstack([a] * 3)
    alpha = a.shape[2] == 4
    h, w = a.shape[:2]
    if not alpha:
        a = np.dstack([a, np.ones((h, w), 'f4')])
    im = bpy.data.images.new('tmp', w, h, alpha=alpha)
    im.alpha_mode = 'CHANNEL_PACKED'
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(a[::-1].ravel())
    im.filepath_raw = os.path.join(OUT, 'HZ_%s.png' % name)
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def save(name, col, h=None, rough=None, k=4., alpha=None):
    write(name + '_C', col if alpha is None else np.dstack([np.clip(col, 0, 1), np.clip(alpha, 0, 1)]))
    if h is not None:
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k
        dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
        n = np.dstack([-dx, dy, np.ones_like(h)])
        write(name + '_N', n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5)
    if rough is not None:
        write(name + '_R', rough[::2, ::2])


# ---------- walls and ground ----------
def wear(lo=.5, wide=.05):
    """ragged chips that gather in some places and leave others clean: 0..1"""
    f = .55 * spec(1.75, 3, 60) + .30 * spec(1.25, 12, 300) + .15 * spec(.8, 60, 500)
    f = (f - f.mean()) / f.std()
    where = step(spec(1.9, 1, 7), .42, .72)
    return f, f - 3.1 + 1.9 * where


def panel():
    """facing of a precast panel: small ceramic tiles pressed into concrete, 14 x 12 studs. The joints are modeled, not painted"""
    m, v, w, d = blocks(56, 48, 3.0, bond=0, soft=1.5)
    big, g, fine = spec(2.1, 1, 14), spec(1.1, 8, 480), spec(.7, 60, 512)
    streak = spec(1.35, 10, 260, 1, 14)
    f, k = wear()
    gone = step(k + 1.1 * (w - .5), 0, .10)                 # whole tiles fall, so the edge follows the grid
    near = step(k + 1.1 * (w - .5), -.9, 0) * (1 - gone)
    t = .80 + .10 * (v - .5) + .06 * (g - .5) + .09 * (big - .5) - .05 * (w > .93)
    tile = grey(t * (.85 + .15 * m), .045)
    conc = grey(.55 + .26 * (g - .5) + .12 * (fine - .5), .07) * (.80 + .20 * m)[..., None]
    col = mix(tile, conc, gone)
    dirt = step(streak, .50, .18) * .16 + step(big, .5, .9) * .10 + near * .10
    col = col * (1 - dirt[..., None] * C(.85, 1, 1.12))
    save('Panel', col, (.34 * m + .40 + .06 * v) * (1 - gone) + (.10 * m + .20 * g) * gone, .50 + .34 * gone + .25 * (1 - m) + .14 * (g - .5) + dirt, 3.0)


C = lambda *v: np.array(v, float)


def concrete():
    """board-marked raw concrete with pores, damp and hairline cracks"""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    g, big, pits = spec(1.1, 8, 500), spec(2., 1, 14), step(spec(.8, 90, 512), .74, .86)
    streak = spec(1.5, 3, 120, 1, 10)
    row = np.floor(y / 128).astype(int) % 8
    board = RN.random(8)[row]
    seam = 1 - step(np.minimum(y % 128, 128 - y % 128), 0, 3)
    cr = cracks(.0035, 1.5, 70, step(big, .45, .6))
    t = .62 + .05 * (board - .5) + .20 * (g - .5) + .16 * (big - .5) - .2 * pits - .08 * seam - .30 * cr
    col = grey(t, .06) * (1 - (step(streak, .45, .15) * .28)[..., None] * C(.8, 1, 1.15))
    green = step(big + .3 * (g - .5), .62, .8) * .35
    col = mix(col, C(.37, .40, .27), green)
    save('Concrete', col, .35 * g - .4 * pits - .25 * seam - .7 * cr + .1 * board, .84 + .1 * (g - .5) - .1 * green, 3.)


def brick():
    """8 studs a picture: old hand-made bricks, sunk mortar, soot, lime bloom"""
    m, v, w, d = blocks(8, 24, 5.5, wob=.16, soft=3.2)
    g, big, fine = spec(1.2, 6, 480), spec(2., 1, 9), spec(.7, 40, 500)
    streak = spec(1.35, 8, 240, 1, 12)
    f, k = wear()
    chip = step(spec(1.2, 14, 260), .60, .72) * step(15 - d, 0, 12)
    m = m * (1 - .75 * chip)
    t = .47 + .17 * (v - .5) + .26 * (g - .5) + .14 * (fine - .5) + .10 * (big - .5)
    base = np.dstack([t * 1.04, t * (.60 - .08 * (w - .5)), t * (.47 - .10 * (w - .5))])
    base = np.where((w > .93)[..., None], base * .70, base)
    face = step(k, .25, .35) * m                             # skin of the brick blown off by frost
    base = mix(base, base * 1.05 + C(.13, .07, .04), face)
    mort = grey(.50 + .24 * (g - .5) + .1 * (fine - .5), .10)
    col = mix(mort, base, m)
    soot = step(big + .25 * (streak - .5), .50, .80) * .34 + step(streak, .45, .2) * .12
    col = col * (1 - soot[..., None])
    salt = step(streak, .62, .85) * step(big, .55, .35) * .26
    col = mix(col, C(.80, .77, .72), salt)
    save('Brick', col, m * (.75 + .30 * g + .30 * (v - .5)) - .30 * face * m + .10 * fine, .86 + .10 * (1 - m) - .10 * (v - .5) + .1 * (g - .5), 4.2)


def stone():
    """dressed limestone for trims and cut blocks, 10 studs a picture, no joints (they are modeled)"""
    g, big, fine = spec(1.15, 8, 500), spec(2., 1, 12), spec(.7, 60, 512)
    bed = spec(1.3, 4, 200, 7, 1)                            # bedding lines
    f, k = wear()
    pits = step(spec(.8, 90, 512), .72, .84) * step(big, .35, .6)
    streak = spec(1.35, 8, 240, 1, 13)
    t = .76 + .16 * (g - .5) + .10 * (bed - .5) + .10 * (big - .5) + .08 * (fine - .5) - .20 * pits
    col = grey(t, .10)
    scale = step(k, .45, .52)
    col = mix(col, grey(.83 + .2 * (g - .5), .13), scale * .8)
    dirt = step(big + .4 * (g - .5), .50, .85) * .26 + step(streak, .46, .2) * .16 + .22 * pits
    col = col * (1 - dirt[..., None] * C(.9, 1., 1.1))
    save('Stone', col, .32 * g + .12 * bed - .40 * pits - .30 * scale + .06 * fine, .80 + .14 * (g - .5) + .15 * pits, 3.2)


def stucco():
    """old paint on plaster, near white for tinting: chips that gather, an older coat below, then grey render"""
    g, big, fine = spec(1., 20, 512), spec(2., 1, 14), spec(.7, 60, 512)
    f, k = wear()
    off, old = step(k, .10, .16), step(k, -.35, -.29)
    lip = step(k, -.60, -.35) - old
    streak = spec(1.35, 8, 240, 1, 11)
    cr = cracks(.0032, 2, 90, step(big, .45, .6))
    t = .88 + .06 * (g - .5) + .10 * (big - .5) - .35 * cr + .05 * lip
    col = mix(mix(grey(t, .02), grey(t * .86, .10), old), grey(.55 + .22 * (g - .5) + .12 * (fine - .5), .09), off)
    dirt = step(streak, .46, .2) * .13 + step(big, .55, .9) * .12
    col = col * (1 - dirt[..., None] * C(.82, 1, 1.15))
    save('Stucco', col, .22 * g - .28 * old - .45 * off + .30 * lip - .7 * cr, .72 + .20 * off + .1 * (g - .5), 2.8)


def asphalt():
    """40 studs a picture: aggregate, alligator cracks, moss in the seams, damp hollows that shine"""
    g, mid, big = spec(.45, 90, 512), spec(1.3, 8, 120), spec(1.2, 4, 14)
    c1 = cracks(.006, 2.5, 60)
    c2 = cracks(.018, 14, 120, step(big, .56, .66))
    seam = np.maximum(c1, c2)
    moss = step(blur(seam, 5) * 2.2 + .5 * (mid - .5), .42, .75)
    wet = step(big + .16 * (mid - .5), .86, .93) * (1 - c2)
    t = .36 + .30 * (g - .5) + .13 * (mid - .5) + .04 * (big - .5) - .20 * seam
    t = t * (1 - .40 * wet)
    col = mix(grey(t, .03), mix(C(.25, .27, .13), C(.37, .36, .17), g), moss * .85)
    save('Asphalt', col, (.55 * g + .2 * mid - .5 * seam + .35 * moss * g) * (1 - .9 * wet), .86 - .74 * wet + .08 * (g - .5), 2.8)


def walk():
    """pavement slabs, 16 studs, 4 x 4, sunken, cracked, grass in the joints"""
    m, v, w, d = blocks(4, 4, 8, bond=0, wob=.05)
    g, big = spec(.9, 30, 512), spec(1.9, 1, 16)
    cr = cracks(.0055, 1.5, 70, (w > .45) * 1.)
    t = .60 + .16 * (v - .5) + .18 * (g - .5) + .16 * (big - .5) - .4 * cr
    col = grey(t * (.5 + .5 * m), .07)
    moss = step(blur(1 - m, 6) * 1.6 + 1.1 * (big - .5) + .5 * (g - .5), .52, .85)
    col = mix(col, mix(C(.26, .28, .13), C(.42, .40, .20), g), moss * .9)
    save('Walk', col, .9 * m + .14 * g - .6 * cr + .16 * v + .3 * moss * g, .86 + .1 * (g - .5), 3.4)


def ground():
    """forest floor over old lawn, 40 studs: soil, dry grass, moss and fallen leaves"""
    g, mid, big = spec(.8, 30, 512), spec(1.2, 8, 140), spec(1.0, 4, 18)
    blade = spec(.7, 40, 512, 1, 5)
    soil = mix(C(.20, .155, .105), C(.33, .27, .19), g)
    grass = mix(C(.27, .27, .12), C(.56, .50, .27), blade)
    moss = mix(C(.20, .24, .09), C(.35, .38, .15), g)
    a = step(big + .5 * (mid - .5), .38, .60)
    col = mix(mix(soil, grass, a), moss, step(spec(1.2, 5, 30), .62, .80) * .6)
    h = .5 * g + .35 * blade * a
    pal = [C(.74, .48, .14), C(.62, .33, .10), C(.50, .25, .10), C(.78, .62, .25), C(.42, .28, .16)]
    dens = .25 + .5 * step(spec(1.1, 4, 18), .40, .62)
    yy, xx = np.mgrid[-11:12, -11:12].astype(float)
    for i in range(5200):
        cx, cy = RN.integers(0, N, 2)
        if RN.random() > dens[cy, cx] * .85 + .08:
            continue
        an, L = RN.uniform(0, 6.3), RN.uniform(5, 10)
        u, q = (xx * np.cos(an) + yy * np.sin(an)) / L, (-xx * np.sin(an) + yy * np.cos(an)) / (L * .55)
        k = step(1 - (u * u + q * q), 0, .25)
        ix, iy = (cx + np.arange(-11, 12)) % N, (cy + np.arange(-11, 12)) % N
        W = np.ix_(iy, ix)
        c = pal[RN.integers(5)] * RN.uniform(.65, 1.1) * (1 - .25 * step(.12 - abs(q), 0, .1))[..., None]
        col[W] = mix(col[W], c, k)
        h[W] = h[W] * (1 - k) + k * (.75 + .25 * u)
    save('Ground', col, h, .90 + .08 * (g - .5), 2.6)


def rust():
    """painted sheet metal near white for tinting; rust gathers in places and runs down from there"""
    g, big, fine = spec(1.2, 6, 480), spec(2., 1, 12), spec(.7, 60, 512)
    f, k = wear()
    streak = spec(1.35, 8, 240, 1, 13)
    r = step(k, .28, .36)
    halo = step(k, -.55, .28) * (1 - r)
    run_ = np.zeros_like(r)
    for i in range(1, 14):                                   # colour washed down from the rusty spots
        run_ = np.maximum(run_, np.roll(r, i * 9, 0) * (1 - i / 14))
    run_ = blur(run_, 3) * step(streak, .42, .62) * (1 - r)
    paint = grey(.84 + .10 * (big - .5) + .07 * (g - .5) + .04 * (fine - .5), .02)
    ru = mix(C(.20, .105, .065), C(.47, .26, .14), step(.6 * g + .4 * fine, .3, .7))
    col = mix(mix(paint, C(.60, .42, .28), np.clip(halo * .45 + run_ * .75, 0, 1)), ru, r)
    col = col * (1 - (step(streak, .46, .2) * .14)[..., None])
    save('Rust', col, .45 * (1 - r) + .40 * g * r + .08 * halo, .44 + .44 * r + .15 * halo + .1 * (g - .5), 3.)


def wood():
    """boards, 8 studs, 8 boards, grain along the picture's height; near white-brown for tinting"""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    bw = N / 8
    c = np.floor(x / bw).astype(int) % 8
    v = RN.random(8)[c]
    fx = x % bw
    gap = 1 - step(np.minimum(fx, bw - fx), 1, 4)
    grain = spec(1.05, 3, 500, .16, 3.2)
    g, big = spec(1.2, 6, 400), spec(2, 1, 12)
    t = .66 + .22 * (v - .5) + .36 * (grain - .5) + .10 * (big - .5)
    col = np.dstack([t * 1.04, t * .87, t * .69])
    worn = step(big + .4 * (grain - .5), .56, .72) * .6
    col = mix(col, grey(.58 + .3 * (grain - .5), .1), worn) * (1 - .72 * gap)[..., None]
    save('Wood', col, .5 * grain - 1. * gap + .1 * v, .70 + .15 * worn + .1 * (g - .5), 2.6)


def parquet():
    """herringbone oak, 8 studs, dull, a few blocks missing"""
    y, x = np.mgrid[0:N, 0:N].astype(int)
    s = 32                                            # short side; blocks are 32 x 128
    gx, gy = x // s, y // s
    k = (gx - gy) % 8
    hor = k < 4
    bx = np.where(hor, gx - k, gx)
    by = np.where(hor, gy, gy - (7 - k))
    R = RN.random((64, 64))
    v = R[by % 32, bx % 32]
    u = np.where(hor, x - bx * s, y - by * s) % N
    q = np.where(hor, y % s, x % s)
    d = np.minimum(np.minimum(q, s - 1 - q), np.minimum(u, 4 * s - 1 - u))
    m = step(d, 0, 3)
    ga, gb = spec(1.05, 3, 500, .16, 3), spec(1.05, 3, 500, 3, .16)
    grain = np.where(hor, gb, ga)
    g, big = spec(1.1, 8, 480), spec(2, 1, 12)
    gone = (v > .965) * 1.
    t = .50 + .20 * (v - .5) + .26 * (grain - .5) + .12 * (big - .5)
    col = np.dstack([t * 1.1, t * .80, t * .50]) * (.4 + .6 * m)[..., None]
    col = mix(col, C(.20, .17, .14), gone * .9)
    dust = step(big + .25 * (g - .5), .5, .75) * .5
    col = mix(col, C(.47, .43, .37), dust)
    save('Parquet', col, .7 * m * (1 - gone) + .12 * grain + .1 * v, .50 + .35 * dust + .3 * gone + .1 * (g - .5), 2.6)


def paper():
    """faded wallpaper, 12 studs, 8 strips: small two-tone ornament, sun fade, old damp from above, a few long torn strips"""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    u, v = x / N, y / N
    a, b = np.cos(2 * np.pi * 16 * u), np.cos(2 * np.pi * 12 * v)
    og = a * b
    ring = step(og, .30, .38) - step(og, .52, .60)
    line = step(np.cos(2 * np.pi * 16 * u + np.pi), .93, .98)
    g, big, soft = spec(1.1, 8, 480), spec(2, 1, 8), spec(1.6, 2, 40)
    fade = step(spec(2, 1, 6), .25, .75)                    # the print is nearly gone where the sun came in
    fl = (ring * .10 + step(og, .78, .86) * .13 + line * .05) * (.35 + .65 * fade)
    col = grey(.86 - fl + .05 * (g - .5) + .07 * (soft - .5), .06)
    d = np.minimum(x % (N / 8), N / 8 - x % (N / 8))
    seam = 1 - step(d, 0, 2.5)
    s = spec(1.8, 1, 40, 1, 3.2)                            # tears run down the strips
    s = (s - s.mean()) / s.std() + .25 * (spec(1.1, 20, 300) - .5)
    tear, curl = step(s, 1.7, 1.74), step(s, 1.55, 1.68)
    curl = np.clip(curl - tear, 0, 1)
    plaster = grey(.70 + .22 * (g - .5) + .12 * (soft - .5), .07)
    damp = step(big + .10 * (soft - .5), .58, .80) * .26
    streak = step(spec(1.9, 1, 80, 1, 9), .42, .12) * .16
    col = col * (1 - .10 * seam)[..., None] * (1 - (damp + streak)[..., None] * C(.85, 1, 1.2))
    col = mix(col * (1 + .10 * curl)[..., None], plaster, tear)
    save('Paper', col, .15 * fl - .5 * tear + .45 * curl - .12 * seam + .05 * g, .84 + .08 * (g - .5), 2.4)


def tiles():
    """kitchen and bath tiles, 8 studs, 16 x 16; tintable, some gone, dark grout"""
    m, v, w, d = blocks(16, 16, 4, bond=0)
    g, big = spec(1.1, 8, 480), spec(2, 1, 12)
    gone = (w > .955) * 1.
    t = .86 + .06 * (v - .5) + .05 * (g - .5)
    col = mix(grey(.42 + .2 * (g - .5), .1), grey(t, .02), m)
    col = mix(col, grey(.52 + .25 * (g - .5), .1), gone * m)
    cr = cracks(.004, 2, 80, (v > .75) * 1.)
    col = col * (1 - .5 * cr - .28 * step(big + .4 * (g - .5), .52, .8))[..., None]
    save('Tiles', col, .8 * m * (1 - gone) - .4 * cr + .1 * g * gone, .24 + .5 * (1 - m) + .5 * gone + .25 * step(big, .5, .8), 3.)


def felt():
    """roofing felt: lapped strips, blisters, moss; 24 studs"""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    g, big, mid = spec(.7, 40, 512), spec(2, 1, 12), spec(1.5, 4, 80)
    e = (x + 10 * (spec(1.8, 2, 30) - .5) * 4) % 256
    lap = 1 - step(np.minimum(e, 256 - e), 0, 7)
    t = .29 + .14 * (g - .5) + .12 * (big - .5) - .10 * lap
    moss = step(mid + .5 * (big - .5) + .3 * lap * mid, .60, .74)
    col = mix(grey(t, .08), mix(C(.21, .22, .12), C(.36, .35, .20), g), moss * .85)
    save('Felt', col, .3 * g + .5 * step(e, 0, 20) * .4 + .5 * moss * (.5 + g), .90 + .06 * (g - .5), 2.6)


def glass():
    """dirty pane, alpha in the picture: clear in the middle, dust and drips at the edges; 6 studs"""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    g, big, streak = spec(1.1, 8, 480), spec(2, 1, 12), spec(1.5, 3, 130, 1, 10)
    dirt = np.clip(step(big, .4, .8) * .45 + step(streak, .5, .85) * .4 + .15 * g, 0, 1)
    save('Glass', mix(C(.30, .38, .38), C(.70, .66, .56), dirt), None, .06 + .5 * dirt, alpha=.30 + .52 * dirt)


# ---------- cut-out pictures ----------
def stamp(col, al, cx, cy, half, shape, c):
    """paint c where shape(u, v) > 0, u and v in pixels round (cx, cy); clipped at the border"""
    half = int(half)
    x0, x1, y0, y1 = max(0, int(cx) - half), min(N, int(cx) + half), max(0, int(cy) - half), min(N, int(cy) + half)
    if x1 <= x0 or y1 <= y0:
        return
    v, u = np.mgrid[y0:y1, x0:x1].astype(float)
    k, shade = shape(u - cx, v - cy)
    k = np.clip(k, 0, 1)
    S = np.s_[y0:y1, x0:x1]
    col[S] = mix(col[S], np.asarray(c) * shade[..., None], k)
    al[S] = np.maximum(al[S], k)


def leafshape(an, L, w):
    ca, sa = np.cos(an), np.sin(an)

    def f(u, v):
        p, q = (u * ca + v * sa) / L, (-u * sa + v * ca) / w
        e = np.clip(np.sin(np.pi * np.clip(p, 0, 1) ** .75), 0, 1) - abs(q)
        return np.where((p > 0) & (p < 1), e * w * .5, -1), .86 + .14 * (q > 0) + .12 * (abs(q) < .07) - .12 * p
    return f


def lineshape(an, L, w):
    ca, sa = np.cos(an), np.sin(an)

    def f(u, v):
        p, q = u * ca + v * sa, -u * sa + v * ca
        return np.minimum(w * (1 - .6 * np.clip(p / L, 0, 1)) - abs(q), np.minimum(p + 1, L - p)), np.ones_like(u)
    return f


def fill(col, al, r=10):
    """push leaf colour out under the clear parts so mip levels stay clean"""
    f = np.dstack([blur(col[..., i] * al, r) / np.maximum(blur(al, r), .02) for i in range(3)])
    return mix(np.clip(f, 0, 1), col, step(al, .3, .7))


def leaf():
    """2 x 2: birch spray, ivy mat, pine branch, grass tuft. Light warm colours, tinted in the game."""
    col, al = np.zeros((N, N, 3)), np.zeros((N, N))
    H = N // 2
    # birch spray, cell 0,0: twigs from the bottom middle, leaves all over
    for i in range(9):
        an = -np.pi / 2 + (i - 4) * .27 + RN.uniform(-.08, .08)
        L = RN.uniform(330, 430) * (1 - .05 * abs(i - 4))
        bx, by = H / 2, H - 14
        stamp(col, al, bx, by, 460, lineshape(an, L, 4), C(.42, .32, .24))
        for t in np.linspace(.18, 1, 17):
            x, y = bx + np.cos(an) * L * t + RN.uniform(-14, 14), by + np.sin(an) * L * t + RN.uniform(-14, 14)
            if 30 < x < H - 30 and 34 < y < H - 20:
                for s in (-1, 1):
                    tone = RN.uniform(.70, 1.05)
                    stamp(col, al, x, y, 40, leafshape(an + s * RN.uniform(.5, 1.5), RN.uniform(26, 36), RN.uniform(11, 15)), C(1., .90, .60) * tone)
    # ivy mat, cell 1,0
    for y in np.linspace(26, H - 60, 15):
        for x in np.linspace(24, H - 24, 14):
            if abs(x - H / 2) > (H / 2 - 20) * (1 - .55 * (y / H) ** 2.2) * RN.uniform(.82, 1.1):
                continue
            for a in (-.9, 0, .9):
                stamp(col, al, H + x + RN.uniform(-9, 9), y + RN.uniform(-9, 9), 40, leafshape(np.pi / 2 + a + RN.uniform(-.3, .3), RN.uniform(24, 36), RN.uniform(11, 16)), C(.80, .92, .62) * RN.uniform(.45, 1.0))
    # pine branch, cell 0,1
    for i in range(11):
        side = -1 if i % 2 else 1
        t = i / 11
        bx, by, an = H / 2, N - 12 - t * 430, -np.pi / 2 + side * (1.05 - .4 * t)
        L = 230 * (1 - .75 * t) + 30
        stamp(col, al, bx, by, 330, lineshape(an, L, 5), C(.36, .27, .2))
        for q in np.linspace(.05, 1, 26):
            for s in (-1, 1):
                stamp(col, al, bx + np.cos(an) * L * q, by + np.sin(an) * L * q, 56, lineshape(an + s * RN.uniform(.45, 1.), RN.uniform(28, 46), 2.4), C(.70, .85, .62) * RN.uniform(.55, 1.05))
    stamp(col, al, H / 2, N - 6, 500, lineshape(-np.pi / 2, 470, 7), C(.36, .27, .2))
    # grass tuft, cell 1,1
    for i in range(120):
        x, an = H + H / 2 + RN.normal(0, 62), -np.pi / 2 + RN.normal(0, .30)
        stamp(col, al, np.clip(x, H + 30, N - 30), N - 8, 480, lineshape(an, RN.uniform(150, 440), RN.uniform(3, 6)), mix(C(.78, .80, .45), C(1., .88, .62), RN.random()) * RN.uniform(.6, 1.05))
    al[:4] = al[-2:] = 0
    al[H - 3:H + 1] = 0
    al[:, H - 3:H + 3] = 0
    save('Leaf', fill(col, al), alpha=step(al, .3, .6))


def cell(i, n=4):
    s = N // n
    return np.s_[(i // n) * s:(i // n + 1) * s, (i % n) * s:(i % n + 1) * s]


def decal():
    """4 x 4 cells: 0 1 run-off streaks, 2 crack web, 3 moss, 4 leaf litter, 5 torn edge of ground, 6 plaster hole with brick,
    7 radiation sign, 8 worn stripe, 9 soot, 10 rust run, 11 poster scraps, 12 shade under a ledge, 13 sprayed trefoil, 14 paper litter, 15 blood-brown stain"""
    col, al = np.zeros((N, N, 3)), np.zeros((N, N))
    s = N // 4
    v, u = (np.mgrid[0:s, 0:s] + .5) / s
    edge = step(np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)), .01, .12)
    q = lambda *a: spec(*a)[:s, :s]
    r = np.hypot(u - .5, v - .5) * 2

    def put(i, c, a):
        col[cell(i)] = c if np.ndim(c) == 3 else np.ones((s, s, 3)) * c
        al[cell(i)] = a
    for i in (0, 1, 10):
        st = q(1.3, 8, 200, 1, 12)
        a = step(st, .30, .70) * step(v, 0, .04) * step(1 - v + .6 * (st - .5), .02, .7) * step(np.minimum(u, 1 - u), .01, .1)
        put(i, C(.16, .15, .12) if i < 10 else C(.42, .20, .08), a * (.72 if i < 10 else .85))
    cr = np.maximum(cracks(.008, 2, 50)[:s, :s], cracks(.006, 6, 90)[:s, :s] * step(r, .7, .3))
    put(2, C(.10, .09, .08), cr * step(1 - r, 0, .3) * .9)
    n = q(1.5, 4, 200)
    put(3, mix(C(.13, .15, .07), C(.29, .30, .14), q(.9, 20, 400)), step(1 - r + 1.6 * (n - .5), .28, .40) * edge)
    put(9, C(.05, .045, .04), step(1 - r + .9 * (n - .5), 0, .9) * .9 * edge)
    put(15, C(.17, .075, .05), step(1 - r + 2. * (q(1.5, 3, 80) - .5), .40, .44) * .8 * edge)
    f = step(1 - r + 1.3 * (q(1.6, 3, 90) - .5), .35, .37) * edge
    m, bv, _, _ = blocks(16, 48, 4)
    m, bv = m[:s, :s], bv[:s, :s]
    put(6, mix(C(.55, .52, .47), mix(C(.48, .22, .14), C(.66, .34, .22), bv), m) * (.7 + .3 * step(1 - r, .3, .6))[..., None], f)
    put(5, mix(C(.21, .17, .11), C(.52, .47, .25), q(.8, 30, 500)), step(v + .75 * (q(1.4, 3, 160) - .5), .42, .47) * 1.)
    put(8, C(.80, .79, .74), step(np.minimum(u, 1 - u), .03, .05) * step(q(1.3, 4, 300), .44, .56) * .92)
    put(12, C(.09, .08, .07), (1 - v) ** 1.5 * step(np.minimum(u, 1 - u), 0, .10) * (.62 + .5 * (q(1.4, 6, 200, 1, 6) - .5)))
    # radiation sign and sprayed trefoil
    an = np.arctan2(v - .5, u - .5)
    tre = np.maximum(step(.13 - r, 0, .015), step(np.cos(3 * (an - np.pi / 2)), 0, .05) * step(r, .19, .205) * step(.80 - r, 0, .015))
    disc = step(.97 - r, 0, .02)
    worn = step(q(1.5, 3, 200), .30, .40)
    put(7, mix(mix(C(.86, .66, .10), C(.07, .06, .05), tre), C(.40, .23, .12), 1 - worn), disc)
    put(13, C(.80, .56, .08), np.clip(tre * step(q(1.2, 6, 300), .30, .5) + .25 * step(1.02 - abs(r - .92) * 9, 0, 1), 0, 1) * .85 * edge)
    # litter of leaves, scraps of paper, poster rests
    ox, oy = cell(4)[1].start, cell(4)[0].start
    for _ in range(420):
        p = RN.normal(.5, .19, 2)
        if p.min() > .07 and p.max() < .93:
            stamp(col, al, ox + p[0] * s, oy + p[1] * s, 12, leafshape(RN.uniform(0, 6.3), RN.uniform(8, 13), RN.uniform(3.5, 6)), [C(.80, .52, .15), C(.66, .34, .10), C(.50, .26, .10), C(.84, .68, .28)][RN.integers(4)] * RN.uniform(.6, 1.1))

    def rect(w, h, an):
        ca, sa = np.cos(an), np.sin(an)

        def f(a, b):
            p, k = a * ca + b * sa, -a * sa + b * ca
            ln = (np.floor(k / 4) % 2 == 0) & (abs(p) < w * .8) & (abs(k) < h * .8)
            return np.minimum(w - abs(p), h - abs(k)), 1 - .35 * ln
        return f
    for i, cnt, big in ((14, 15, 1.), (11, 7, 2.1)):
        ox, oy = cell(i)[1].start, cell(i)[0].start
        for _ in range(cnt):
            p = RN.uniform(.24, .76, 2)
            stamp(col, al, ox + p[0] * s, oy + p[1] * s, 60, rect(11 * big * RN.uniform(.8, 1.2), 15 * big * RN.uniform(.8, 1.2), RN.uniform(-1.5, 1.5) if i == 14 else RN.normal(0, .07)), mix(C(.80, .76, .64), C(.62, .52, .36), RN.random()) if RN.random() < .8 or i == 14 else C(.62, .20, .14))
    save('Decal', fill(col, al, 5), alpha=al)


def sheet():
    """2 x 2 flat things: wall carpet, propaganda-free art print, book spines, folded cloth"""
    col = np.zeros((N, N, 3))
    H = N // 2
    v, u = (np.mgrid[0:H, 0:H] + .5) / H
    x, y = abs(u - .5) * 2, abs(v - .5) * 2
    b = np.maximum(x, y)
    thread = (.86 + .14 * np.sin(v * H * np.pi / 2) * np.sin(u * H * np.pi / 2))[..., None]
    dark, red, cream, blue, gold = C(.16, .06, .06), C(.46, .10, .09), C(.76, .66, .48), C(.13, .19, .30), C(.66, .46, .18)
    c = np.ones((H, H, 3)) * red
    c = mix(c, blue, (b > .72) * 1.)
    c = mix(c, cream, ((abs(b - .72) < .012) | (abs(b - .93) < .012)) * 1.)
    q = np.cos(np.pi * 9 * u) * np.cos(np.pi * 9 * v)
    c = mix(c, gold, ((b > .75) & (b < .91) & (abs(q) > .55)) * 1.)
    d = x * 1.25 + y
    for lim, k in ((.98, dark), (.92, gold), (.86, dark), (.62, cream), (.56, blue), (.34, gold), (.28, red), (.12, cream)):
        c = mix(c, k, ((d < lim) & (b < .70)) * 1.)
    petal = abs(np.cos(3 * np.arctan2(v - .5, u - .5)))
    c = mix(c, cream, ((d < .55) & (np.hypot(x, y) < .28 * petal + .12)) * .9)
    c = mix(c, gold, ((d > 1.0) & (b < .70) & (np.cos(np.pi * 14 * u) * np.cos(np.pi * 14 * v) > .7)) * 1.)
    col[:H, :H] = c * thread
    sky = mix(C(.86, .55, .28), C(.35, .46, .52), step(v, .55, .05))
    sun = step(.16 - np.hypot(u - .62, v - .36), 0, .01)
    p = mix(sky, C(.98, .86, .62), sun)
    for k, (h, cc) in enumerate(((.50, C(.42, .40, .42)), (.62, C(.30, .29, .24)), (.76, C(.20, .18, .13)))):
        ridge = h + .05 * np.sin(u * (9 + 5 * k) + k) + .02 * np.sin(u * 37 + k)
        p = mix(p, cc, step(v - ridge, 0, .006))
    p = mix(p, C(.30, .19, .10), (b > .90) * 1.)
    col[:H, H:] = p
    n = 26
    w = RN.random((4, n))
    i, j = np.minimum((v * 4).astype(int), 3), np.minimum((u * n).astype(int), n - 1)
    pal = np.array([[.42, .14, .10], [.16, .24, .20], [.20, .22, .32], [.52, .42, .26], [.30, .20, .13], [.60, .56, .46]])
    fu, fv = u * n % 1, v * 4 % 1
    top = .06 + .30 * w[i, j]
    bk = pal[(w[i, j] * 97).astype(int) % 6] * (.55 + .45 * np.sin(np.pi * fu))[..., None]
    bk = mix(bk, C(.74, .60, .30), ((abs(fv - .55) < .03) | (abs(fv - .80) < .015)) * .8)
    col[H:, :H] = mix(bk, C(.05, .04, .03), np.clip((fv < top) * 1. + (fv > .96), 0, 1))
    g = spec(1.5, 2, 90)[:H, :H]
    st = step(np.cos(2 * np.pi * 7 * u), .55, .7)
    col[H:, H:] = mix(C(.70, .67, .58), C(.38, .44, .50), st) * (.72 + .56 * (g - .2))[..., None] * thread
    dirt = spec(2, 1, 40)
    save('Sheet', mix(col, col * C(.55, .50, .42), step(dirt, .45, .8)), None, .9 + .05 * dirt)


def water():
    """still canal water: dark green brown, scum in slow streaks"""
    a, b, g = spec(1.7, 2, 60), spec(1.5, 3, 90, 1, 3), spec(1.2, 8, 200)
    scum = step(b + .25 * (g - .5), .62, .74)
    col = mix(mix(C(.075, .08, .055), C(.13, .13, .085), a), C(.25, .25, .15), scum * .75)
    save('Water', col, .10 * a + .06 * scum * g, .06 + .55 * scum, 1.6)


def puddle():
    """one puddle with a ragged shore: dark, smooth, seen through at the rim"""
    y, x = np.mgrid[0:N, 0:N].astype(float) / N * 2 - 1
    f = spec(1.9, 1.5, 40)
    d = np.hypot(x, y) + .9 * (f - .5)
    al = step(-d, -.80, -.62) * step(-np.maximum(abs(x), abs(y)), -.98, -.90)
    mud = grey(.17 + .10 * step(d, .3, .75) + .03 * (f - .5), .10)
    save('Puddle', mud, None, .04 + .5 * step(d, .66, .80), 1., al * .9)


def mural():
    """gable mosaic, 2:3 look on a square picture: an atom over a rising sun and a city line, made of little square stones"""
    n = 128
    v, u = (np.mgrid[0:n, 0:n] + .5) / n
    X, Y = (u - .5) * 2, (v - .42) * 3
    r, an = np.hypot(X, Y), np.arctan2(Y, X)
    c = mix(C(.62, .22, .13), C(.86, .56, .22), step(r, 1.5, .5))
    c = mix(c, C(.90, .74, .42), (np.cos(an * 12) > .2) * step(r, .30, .5) * .75)
    for k in range(3):
        a = k * np.pi / 3
        p, q = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a)
        e = abs(np.hypot(p / .86, q / .30) - 1)
        c = mix(c, C(.10, .20, .27), (e < .13) * 1.)
        c = mix(c, C(.88, .85, .74), (np.hypot(p - .86 * np.cos(k * 2 + .8), q - .30 * np.sin(k * 2 + .8)) < .10) * 1.)
    c = mix(c, C(.90, .86, .74), (r < .17) * 1.)
    c = mix(c, C(.60, .14, .10), (r < .11) * 1.)
    for k, (h, cc) in enumerate(((.74, C(.20, .36, .40)), (.84, C(.11, .20, .25)))):
        sk = RN.uniform(-.06, .06, 24)[(u * (12 + 6 * k)).astype(int) % 24]
        c = mix(c, cc, (v > h + sk) * 1.)
        if k:
            c = mix(c, C(.90, .70, .34), ((v > .90) & ((u * n).astype(int) % 5 == 2) & ((v * n).astype(int) % 4 == 1)) * 1.)
    c = mix(c, C(.72, .68, .58), ((np.minimum(u, 1 - u) < .03) | (np.minimum(v, 1 - v) < .02)) * 1.)
    c = c * RN.uniform(.72, 1.12, (n, n, 1))
    big = np.repeat(np.repeat(c, 8, 0), 8, 1)
    m, _, _, _ = blocks(n, n, 1.6, bond=0, soft=1.4)
    f, g, st = spec(1.8, 2, 110), spec(1.1, 8, 400), spec(1.5, 3, 120, 1, 10)
    gone = step(f, .63, .645)
    col = mix(grey(.44 + .2 * (g - .5), .08), big, m)
    col = mix(col, grey(.56 + .25 * (g - .5), .08), gone) * (1 - (step(st, .45, .15) * .35)[..., None])
    save('Mural', col, .5 * m * (1 - gone) + .15 * g, .45 + .4 * gone + .15 * (1 - m), 2.6)


def pegboard():
    """dark steel sheet with punched slots, 4 studs, 32 x 32, every second row shifted"""
    g, big, fine = spec(1.2, 6, 200), spec(1.9, 1, 14), spec(.6, 60, 512)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    c = N / 32
    row = np.floor(y / c)
    fx, fy = (x + (row % 2) * c / 2) % c - c / 2, y % c - c / 2
    d = np.hypot(np.maximum(abs(fx) - c * .12, 0), fy) / c          # rounded slots
    hole, lip = 1 - step(d, .19, .215), step(d, .19, .22) * (1 - step(d, .23, .30))
    scr = step(.004 - abs(spec(1.9, 2, 60, 1, 7) - .5), 0, .004) * step(big, .45, .6)
    rust = step(big + .45 * (g - .5), .78, .92)
    col = grey(.235 + .07 * (g - .5) + .05 * (big - .5) + .09 * lip * step(g, .4, .7) + .16 * scr, -.05)
    col = mix(col, mix(C(.24, .13, .07), C(.36, .20, .10), g), rust * .6)
    col = mix(col, C(.012, .012, .013), hole)
    save('Pegboard', col, .8 * (1 - hole) + .12 * lip + .05 * fine, .50 + .14 * (g - .5) + .3 * rust + .4 * hole, 3.4)


ALL = (panel, concrete, brick, stone, stucco, asphalt, walk, ground, rust, wood, parquet, paper, tiles, felt, glass, leaf, decal, sheet, mural, puddle, water, pegboard)


def run(only=None):
    for f in ALL:
        if only is None or f.__name__ in only:
            f()
    return sorted(os.listdir(OUT))
