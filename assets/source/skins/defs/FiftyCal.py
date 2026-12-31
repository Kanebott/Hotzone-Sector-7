from common import *


def _trim(g):
    """narrow pieces: ends of the stock, ring before the handguard, muzzle"""
    return g.on(BODY, part='Body') * np.clip(g.box(-292, -283) + g.box(291, 305, 30, 95) + g.box(496, 525) + g.box(838, 960), 0, 1)


def HS_Pharaoh(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    v = fbm(g.P * .03 + 7, 5)
    c.lay(b, mix(mix(hx('#0a1a5c'), hx('#1c3fae'), sm(g.big + v * .5, -.4, .5)), hx('#5c7fe0'), sm(-np.abs(v), -.03, 0) * .35), .1, .16)
    fold = sm(np.sin(g.v * .62 + g.x * .16), -.1, .1)                    # striped cloth of the crown on stock and grip
    st = np.clip(g.box(-300, -200, -90, 30) + g.on('poly'), 0, 1) * b
    c.lay(st, mix(hx('#14318f'), hx('#e6b34a'), fold), fold * .95, .2, fold * .25)
    a = art('HS_Pharaoh')
    gold = sm(a[:, 0] - a[:, 2], .32, .5) * sm(a[:, 1], .42, .6)
    c.pic(a, b * g.flat * (1 - st), metal=.05 + .9 * gold, rough=.2, height=.45)
    c.lay(_trim(g), '#e6b34a', 1., .17)
    c.lay(g.on('blue') * g.box(525, 838) * sm(np.sin(g.x * .10), -.05, .05), '#e6b34a', 1., .2, .2)
    c.lay(g.on('steel'), '#f3cd74', 1., .16)
    return c.finish(wear=.12, metal=('#e6b34a', 1., .2), light=.06, grime=.2, scratch=.1)


def HS_EventHorizon(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    dx, dy = g.x - 16, (g.v - 62)
    r = np.sqrt(dx * dx + dy * dy)
    a = np.arctan2(dy, dx)
    q = np.stack([r * .035, np.cos(a - 60 / (r + 25)) * 1.6, np.sin(a - 60 / (r + 25)) * 1.6], 1)
    n = fbm(q, 5)
    fade = np.exp(-r / 300)
    c.lay(b, mix(hx('#030308'), hx('#0c0a1c'), sm(n, -.3, .5)), .4, .16)
    gas = sm(n, -.12, .42) * (.45 + .55 * fade)
    c.lay(gas * b, ramp(np.clip(1 - fade + n * .3, 0, 1), [(0, '#ffb14a'), (.35, '#d8431f'), (.65, '#8a1c78'), (1, '#2f2aa0')]), .2, .22, glow=gas * .5)
    p = art('HS_EventHorizon')
    c.lay(p[:, 3] * b * g.flat, p[:, :3], 0., .22, glow=sm(p[:, :3].max(1), .1, .7))
    ring = sm(np.sin(g.x * .115), .95, .985) * g.on('blue') * g.box(530, 836)
    c.lay(np.clip(ring, 0, 1), '#ff9a3a', glow=1.)
    c.lay(g.on(BODY) * g.box(291, 305, 30, 95), '#ffb14a', glow=.9)
    c.lay(g.on('steel'), '#ffc46a', 1., .2)
    return c.finish(wear=.05, metal=('#5a4a70', 1., .3), light=.04, grime=.08, scratch=.06)


def HS_FirstHunt(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    rock = fbm(g.P * .022 + 3, 6)
    d, e, n = cracks(g, .012, .5)
    c.lay(b, ramp(np.clip(.5 + rock * .7 + g.fine * .15, 0, 1), [(0, '#8a6238'), (.4, '#c39a62'), (.7, '#dcbd86'), (1, '#efdcb2')]), 0., .88, rock * 2.2 + g.fine * .5)
    c.lay(sm(-e, -.025, 0) * b * .6, '#5a3b20', height=-.6)
    a = art('HS_FirstHunt')
    worn = .55 + .45 * sm(g.mid + g.fine * .9, -.55, -.05)
    c.pic(a, b * g.flat * worn, metal=0., rough=.92)
    c.lay(_trim(g), mix(hx('#4a2c18'), hx('#7a4c28'), sm(np.sin(g.x * 1.5 + g.side * g.z * .12), -.2, .4)), 0., .85, sm(np.sin(g.x * 1.5 + g.side * g.z * .12), -.2, .4) * .5)
    c.lay(g.on('steel'), '#e9dfc6', 0., .5)
    return c.finish(wear=0, light=.08, grime=.45, shade=.65, scratch=0)


def HS_Thunderhead(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    q = np.stack([g.x * .014, g.y * .02, g.v * .022], 1)
    w = np.stack([fbm(q + 5, 4), fbm(q + 31, 4), fbm(q + 77, 4)], 1)
    n = 1 - np.abs(fbm(q * 1.5 + w * 1.1, 6)) * 2.4                      # heaped cloud: folds instead of haze
    lit = np.clip(n * .8 + .10 + .3 * fbm(q + (0, 0, .35) + w, 4), 0, 1)
    c.lay(b, ramp(lit, [(0, '#0b0f1e'), (.35, '#232c48'), (.65, '#4d5c80'), (.88, '#8e9cbc'), (1, '#cfd8ea')]), .1, .42)
    a = art('HS_ThunderGlow')
    s = a[:, 3] * g.flat * b
    c.lay(s, a[:, :3], 0., .3, glow=s)
    near = sm(s, .05, .4)
    c.lay(sm(np.sin(g.x * .021 + 1.2) + w[:, 0], .75, 1.3) * b * sm(lit, .3, .9) * .55 * (1 - near), '#8a86ff', glow=.35)
    c.lay(g.on('blue') * g.box(525, 838), '#141a2e', .7, .25)
    k = sm(-np.abs(np.sin(g.x * .045 + perlin(g.P * .12) * 1.6 + g.side * g.z * .06)), -.05, 0) * g.on('blue') * g.box(530, 836)
    c.lay(k, '#cfd2ff', glow=.95)
    c.lay(_trim(g), '#aab6d2', .9, .25)
    c.lay(g.on('steel'), '#dfe6ff', 1., .18)
    return c.finish(wear=.15, metal=('#8e9cbc', .9, .3), light=.05, grime=.2, scratch=.1)


def HS_OldHull(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    wl = np.where(g.x > 98, 30, 41) + 0 * g.v
    c.lay(b, mix(hx('#3b4a55'), hx('#586a75'), sm(g.big + g.mid * .4, -.5, .6)), .1, .55)
    low = sm(-(g.v - wl), -.3, .3)
    c.lay(low * b, mix(hx('#6e1d14'), hx('#97301f'), sm(g.mid, -.4, .5)), 0., .7)
    c.lay(sm(-np.abs(g.v - wl), -2.2, -1.8) * b, '#e2ddcc', 0., .55)
    # plates with rivets
    px, pv = np.abs((g.x / 58) % 1 - .5) * 58, np.abs(((g.v - 4) / 34) % 1 - .5) * 34
    seam = np.maximum(sm(-(29 - px), -.7, -.2), sm(-(17 - pv), -.7, -.2)) * b
    c.lay(seam * .8, '#1f2428', height=-.5)
    riv = sm(-np.hypot((g.x % 7.2) - 3.6, 17 - pv - 2.8), -1.25, -.8) + sm(-np.hypot((g.v % 7.2) - 3.6, 29 - px - 2.8), -1.25, -.8)
    c.lay(np.clip(riv, 0, 1) * b * g.flat * .5, '#77868f', height=1.2)
    c.pic(art('HS_OldHull'), b * g.flat * (.6 + .4 * sm(g.mid + g.fine, -.6, -.1)), rough=.6)
    # rust, runs down from the seams
    run = perlin(np.stack([g.x * .34, g.v * .025, g.y * .05], 1))
    rust = np.clip(sm(g.mid + g.fine * .5 + seam * .4, .28, .5) + sm(run + g.mid * .7, .30, .62) * .75, 0, 1) * b
    c.lay(rust, mix(hx('#5a2a12'), hx('#b8622a'), sm(g.fine + g.mid, -.5, .5)), .1, .9, g.fine * .5)
    c.lay(low * sm(g.fine + g.mid * .8, .32, .5) * b * .8, '#8f9a7c', 0., .95, .5)
    c.lay(g.on('steel'), '#8d8a80', .8, .45)
    return c.finish(wear=.3, metal=('#8d8a86', 1., .4), light=.08, grime=.45, shade=.6, scratch=.4)
