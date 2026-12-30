"""The event stage of Depot 7, "Dead Signal": a numbers station that wakes up. A radio valve as tall as a man, 24 numbered lockers and a wide one
beside it, day 26 behind the round vault door below. Faces -y, back at y = 0, 22 wide. The game writes the sign and lights the lamps
(markers EventSign, EventDoors, EventCore)."""
import math
import numpy as np
from block_north import text
from mb import Piece

AT = (-16, -46.7, 180)                                     # x, y, rotation in the hall: the wall behind the campfire, clear of the trade booths
FLOOR = .5                                                 # top of the platform
CORE = (0, -3.3, 7.7)                                      # middle of the valve
SIGN = (0, -4.35, 14.0, 13.4, 3.5)                         # middle, width, height of the face
BANK, COL, ROW, LOW = 3.95, 2.2, 1.95, 2.95                # inner edge of a bank, size of a locker, underside of the lowest row
FRONT = -4.4                                               # face of the lockers
U = lambda r, a, b: float(r.uniform(a, b))


def lockers():
    """day -> (middle x, underside z, width, height): 1 to 12 left, 13 the wide one below them, 14 to 25 right, 26 the vault"""
    out = {}
    for i in range(12):
        for s, day in ((-1, i + 1), (1, i + 14)):
            x = (-BANK - 3 * COL if s < 0 else BANK) + COL * (i % 3 + .5)
            out[day] = (x, LOW + ROW * (3 - i // 3), COL, ROW)
    out[13] = (-BANK - 1.5 * COL, .75, 3 * COL, 2.1)
    return out


def lamps():
    """day -> middle of its lamp, in the frame of the stage"""
    out = {d: (x + w / 2 - .42, FRONT - .17, z + h - .4) for d, (x, z, w, h) in lockers().items()}
    out[26] = (0, -6.44, 4.02)
    return out


def bolt(p, x, y, z, r=.09):
    p.box('Rust:steel', x - r, y - .07, z - r, x + r, y, z + r, 'Y')


def door(p, day, x, z, w, h, m, rng):
    a, b, c, d, y = x - w / 2 + .09, x + w / 2 - .09, z + .08, z + h - .08, FRONT
    p.box(m, a, y - .12, c, b, y, d, 'Y')
    e = .13                                                  # raised rim
    for q in ((a, c, b, c + e), (a, d - e, b, d), (a, c + e, a + e, d - e), (b - e, c + e, b, d - e)):
        p.box('Rust:dark', q[0], y - .18, q[1], q[2], y - .12, q[3], 'Y')
    for k in (.28, .72):                                     # hinges
        p.box('Rust:steel', a - .06, y - .26, c + (d - c) * k - .16, a + .16, y - .1, c + (d - c) * k + .16, 'Y')
    p.box('Rust:steel', b - .5, y - .3, c + .35, b - .36, y - .12, c + .85), p.box('Rust:steel', b - .56, y - .18, c + .28, b - .3, y - .12, c + .92, 'Y')
    p.box('Rust:dark', b - .62, y - .2, d - .52, b - .18, y - .12, d - .2, 'Y')       # socket of the lamp
    with p.at(x - (.18 if w < 3 else 1.9), y - .135, c + .42):
        text(p, 'Rust:white', str(day), .82, 1.15)
    for k in range(3):                                       # louvres
        p.box('Rust:dark', a + .3, y - .15, d - .3 - k * .14, a + .95, y - .12, d - .24 - k * .14, 'Y')


def reel(p, x, z, r, y, turn):
    """tape reel on the front of a deck"""
    with p.at(x, y, z, 0, tilt=90):
        p.lathe('Rust:dark', [(r * .86, 0), (r * .86, .1), (.001, .1)], 18), p.lathe('Rust:steel', [(r, .1), (r, .15), (r * .8, .16), (r * .8, .1)], 18), p.lathe('Rust:yellow', [(r * .28, .1), (r * .28, .24), (.001, .26)], 10)
        for t in range(3):
            q = math.radians(turn + 120 * t)
            c, s = math.cos(q), math.sin(q)
            p.poly('Rust:steel', [(c * r * .2 - s * .1, s * r * .2 + c * .1, .165), (c * r * .2 + s * .1, s * r * .2 - c * .1, .165), (c * r * .86 + s * .16, s * r * .86 - c * .16, .165), (c * r * .86 - s * .16, s * r * .86 + c * .16, .165)], (0, 0, 1))


def dial(p, x, y, z, r, a, m='Stucco:cream'):
    with p.at(x, y, z, 0, tilt=90):
        p.lathe('Rust:dark', [(r + .07, 0), (r + .07, .1), (r, .12)], 14), p.lathe(m, [(r, .06), (.001, .06)], 14)
        q = math.radians(a)
        p.poly('Rust:red', [(-.03 * math.sin(q), .03 * math.cos(q), .08), (.03 * math.sin(q), -.03 * math.cos(q), .08), (r * .85 * math.cos(q), r * .85 * math.sin(q), .08)], (0, 0, 1))


def banks(p, rng):
    L = lockers()
    for s in (-1, 1):
        a, b = sorted((s * BANK, s * (BANK + 3 * COL)))
        top = LOW + 4 * ROW
        p.box('Rust:olive', a, FRONT, FLOOR, b, 0, top, 'zY'), p.solid(a - .2, FRONT - .2, 0, b + .2, 0, top + .4, 'Rust:olive')
        p.box('Rust:dark', a - .2, FRONT - .3, top, b + .2, 0, top + .4, 'Y'), p.box('Rust:yellow', a - .24, FRONT - .34, top + .08, b + .24, FRONT - .3, top + .3, 'Y')
        p.box('Rust:dark', a - .15, FRONT - .24, FLOOR, b + .15, 0, .72, 'zY'), p.box('Rust:dark', a, FRONT - .2, LOW - .1, b, FRONT, LOW + .05, 'Y')
        for x in (a - .2, b):                                # corner posts
            p.box('Rust:steel', x, FRONT - .28, FLOOR, x + .2, FRONT + .2, top, 'zZ')
            for z in np.arange(1.4, top, 1.95):
                bolt(p, x + .1, FRONT - .28, z)
        for k in range(3):                                   # ribs on the outer side
            y = -3.5 + k * 1.3
            x = b if s > 0 else a
            p.box('Rust:dark', min(x, x + s * .14), y - .12, FLOOR, max(x, x + s * .14), y + .12, top, 'zZ')
    for day, (x, z, w, h) in L.items():
        m = 'Rust:yellow' if day in (13, 25) else 'Rust:green' if (day * 7) % 5 == 0 else 'Rust:teal' if (day * 5) % 7 == 0 else 'Rust:olive'
        door(p, day, x, z, w, h, m, rng)
    # tape deck below the right bank
    x0, x1, y = BANK + .1, BANK + 3 * COL - .1, FRONT
    p.box('Rust:steel', x0, y - .2, .8, x1, y, LOW - .16, 'Y'), p.box('Rust:dark', x0 + .15, y - .24, .95, x1 - 1.9, y - .2, LOW - .3, 'Y')
    reel(p, x0 + 1.15, 1.98, .72, y - .24, 20), reel(p, x0 + 3.2, 1.98, .72, y - .24, 75)
    p.tube('Rust:wine', [(x0 + 1.15, y - .36, 1.26), (x0 + 1.8, y - .36, 1.08), (x0 + 2.6, y - .36, 1.08), (x0 + 3.2, y - .36, 1.26)], .035, 4, False)
    p.box('Rust:steel', x0 + 1.9, y - .5, 1.0, x0 + 2.45, y - .24, 1.32, 'Y')
    for i in range(2):
        dial(p, x1 - 1.35 + i * .85, y - .2, 2.25, .32, 130 - 70 * i)
    for i in range(5):
        p.box(('Rust:white', 'Rust:red', 'Rust:white', 'Rust:white', 'Rust:yellow')[i], x1 - 1.7 + i * .32, y - .34, 1.2, x1 - 1.48 + i * .32, y - .2, 1.55, 'Y')


def valve(p):
    """the machine in the middle: block with the vault, desk with instruments, the valve and its collar"""
    x, y, _ = CORE
    p.box('Rust:dark', -3.1, -6.1, FLOOR, 3.1, -.2, .95, 'zY'), p.box('Rust:olive', -2.85, -5.9, .95, 2.85, -.3, 4.4, 'zY'), p.solid(-3.1, -6.2, 0, 3.1, 0, 4.7, 'Rust:olive')
    for s in (-1, 1):
        p.box('Rust:steel', s * 2.85 - .16, -6.02, .95, s * 2.85 + .16, -5.7, 4.4, 'z')
        for z in np.arange(1.3, 4.3, .7):
            bolt(p, s * 2.85, -6.02, z)
    # the vault, day 26
    with p.at(0, -5.9, 2.42, 0, tilt=90):
        p.lathe('Rust:yellow', [(1.95, 0), (1.95, .16), (1.72, .22)], 28), p.lathe('Rust:steel', [(1.72, .1), (1.72, .3), (1.5, .42), (.001, .42)], 28)
        p.lathe('Rust:dark', [(1.18, .42), (1.18, .47), (1.08, .47), (1.08, .42)], 24)
        for t in range(10):
            q = t * math.pi / 5
            with p.at(1.34 * math.cos(q), 1.34 * math.sin(q), .42):
                p.lathe('Rust:dark', [(.1, 0), (.1, .09), (.001, .11)], 6)
        for t in range(5):                                   # wheel
            q = math.radians(90 + 72 * t)
            p.tube('Rust:red', [(0, 0, .8), (.78 * math.cos(q), .78 * math.sin(q), .84)], .055, 5, False)
        p.tube('Rust:red', [(.78 * math.cos(q), .78 * math.sin(q), .84) for q in np.linspace(0, 2 * math.pi, 21)], .085, 6, False), p.lathe('Rust:steel', [(.2, .42), (.2, .88), (.001, .94)], 10)
    for s in (-1, 1):
        with p.at(s * 2.32, -5.95, 3.5):
            text(p, 'Rust:yellow', '26', .62, .9)
    p.box('Rust:dark', -.32, -6.2, 3.84, .32, -5.9, 4.2, 'Y')          # lamp socket of the vault
    # desk
    p.box('Rust:dark', -3.0, -6.25, 4.4, 3.0, -.3, 4.7, 'Y')
    p.poly('Rust:steel', [(-2.9, -6.15, 4.7), (2.9, -6.15, 4.7), (2.9, -5.25, 5.45), (-2.9, -5.25, 5.45)], (0, -1, 1)), p.box('Rust:steel', -2.9, -5.25, 4.7, 2.9, -5.05, 5.45, 'zy')
    for s in (-1, 1):
        p.poly('Rust:steel', [(s * 2.9, -6.15, 4.7), (s * 2.9, -5.25, 4.7), (s * 2.9, -5.25, 5.45)], (s, 0, 0))
    with p.at(0, -5.7, 5.075, 0, tilt=-50.2):                # instruments lie in the slope
        for i, (a, r) in enumerate(((-2.35, .3), (-1.6, .3), (1.6, .3), (2.35, .3))):
            dial(p, a, -.01, .05, r, 40 + 37 * i)
        p.box('Rust:dark', -.95, -.1, -.45, .95, 0, .45, 'Y'), p.box('Glow', -.8, -.13, -.03, .8, -.1, .03, 'Y')           # the scope: a flat line, no signal
        for i in range(6):
            p.box('Rust:red' if i == 4 else 'Rust:white', -1.2 + i * .44, -.12, -.6, -1.04 + i * .44, 0, -.5, 'Y')
    # socket, glass, cap
    with p.at(x, y, 0):
        p.lathe('Rust:dark', [(2.3, 4.7), (2.3, 5.05), (2.0, 5.2), (2.0, 5.5), (1.75, 5.6)], 24), p.lathe('Rust:yellow', [(2.34, 4.78), (2.34, 4.95)], 24)
        for t in range(8):
            q = math.radians(22.5 + 45 * t)
            p.tube('Rust:steel', [(2.1 * math.cos(q), 2.1 * math.sin(q), 5.1), (2.1 * math.cos(q), 2.1 * math.sin(q), 5.75)], .1, 6)
        p.lathe('Glass', [(1.55, 5.5), (1.72, 6.0), (1.72, 9.0), (1.5, 9.7), (1.0, 10.15), (.6, 10.3)], 24)
        p.lathe('Rust:dark', [(1.0, 10.1), (1.0, 10.5), (.7, 10.7), (.7, 11.2), (.45, 11.3), (.45, 12.4)], 16), p.lathe('Rust:steel', [(1.08, 10.2), (1.08, 10.4)], 16)
        # inside: mica discs, plates, the spiral grid, the burning filament
        for z in (5.95, 9.15):
            p.lathe('Stucco:cream', [(.001, z), (1.25, z), (1.25, z + .08), (.001, z + .08)], 16)
        for t in range(4):
            q = math.radians(45 + 90 * t)
            p.tube('Rust:steel', [(1.05 * math.cos(q), 1.05 * math.sin(q), 5.5), (1.05 * math.cos(q), 1.05 * math.sin(q), 9.6)], .06, 5, False)
        for t in (0, 180):
            with p.at(rot=t):
                p.box('Rust:dark', 1.0, -.5, 6.25, 1.08, .5, 8.95)
        p.tube('Rust:steel', [(.72 * math.cos(q), .72 * math.sin(q), 6.1 + 3.0 * q / (18 * math.pi)) for q in np.linspace(0, 18 * math.pi, 145)], .035, 4, False)
        for dx in (-.24, .24):
            p.tube('Glow', [(dx, 0, 6.1), (dx, 0, 9.1)], .09, 6)
        p.lathe('Glow', [(.001, 9.2), (.32, 9.24), (.32, 9.36), (.001, 9.4)], 10)
        for q in range(0, 360, 60):                          # cage
            c, s = math.cos(math.radians(q)), math.sin(math.radians(q))
            p.tube('Rust:yellow' if q in (60, 240) else 'Rust:steel', [(1.95 * c, 1.95 * s, 5.4), (1.95 * c, 1.95 * s, 9.3), (1.2 * c, 1.2 * s, 10.6)], .07, 5, False)
        for z in (7.0, 8.8):
            p.tube('Rust:steel', [(1.95 * math.cos(q), 1.95 * math.sin(q), z) for q in np.linspace(0, 2 * math.pi, 25)], .07, 5, False)


def cables(p, rng):
    x, y, _ = CORE
    for s in (-1, 1):                                        # from the cap into the banks and down to the floor
        for k in range(3):
            p.tube(('Rust:dark', 'Rust:wine', 'Rust:dark')[k], [(s * .6, y + .2 * k, 11.0), (s * (1.7 + .2 * k), y + .2 + .3 * k, 11.9 + .12 * k), (s * (3.1 + .3 * k), y + .5 + .3 * k, 11.7), (s * (4.4 + .5 * k), y + .8, 11.0)], .13, 6, False)
        for k in range(2):
            p.tube('Rust:steel', [(s * (3.3 + .3 * k), -.45, FLOOR), (s * (3.3 + .3 * k), -.45, 17)], .12, 6, False)
        p.tube('Rust:dark', [(s * 3.0, -5, .7), (s * 3.5, -6, .62), (s * 4.2, -7.2, .6), (s * 6.4, -7.5, .6), (s * 8.6, -6.8, .6), (s * 9, -4.6, .7)], .12, 5, False)


def roofline(p, rng):
    """sign, dish and loudspeakers on top"""
    x, y, z, w, h = SIGN
    a, b, c, d = -w / 2, w / 2, z - h / 2, z + h / 2
    p.box('Rust:dark', a, y + .04, c, b, y + .5, d)
    for q in ((a - .3, c - .3, b + .3, c), (a - .3, d, b + .3, d + .3), (a - .3, c, a, d), (b, c, b + .3, d)):
        p.box('Rust:yellow', q[0], y - .14, q[1], q[2], y + .6, q[3])
    for s in (-1, 1):
        for k in range(4):                                   # hazard stripes at both ends of the lower rim
            u = s * (w / 2 - .5 - k * .8)
            p.poly('Rust:dark', [(u - .3, y - .15, c - .3), (u, y - .15, c - .3), (u + .3, y - .15, c), (u, y - .15, c)], (0, -1, 0))
        p.tube('Rust:steel', [(s * 5.6, y + .3, d), (s * 5.6, -.5, d + 1.6)], .1, 5, False), p.box('Rust:steel', s * 5.4 - .15, y + .1, 11.1, s * 5.4 + .15, y + .4, c)
        p.tube('Rust:steel', [(s * 3.2, y - .1, d + .25), (s * 3.2, y - 1.4, d + .9), (s * 3.2, y - 1.8, d + .6)], .08, 5, False)
        p.box('Rust:dark', s * 3.2 - 1.6, y - 2.1, d + .42, s * 3.2 + 1.6, y - 1.6, d + .66), p.box('Glow', s * 3.2 - 1.45, y - 2.02, d + .34, s * 3.2 + 1.45, y - 1.68, d + .42, 'Z')
    # the dish, right; it listens to the roof
    with p.at(9.0, -2.0, 11.15):
        p.tube('Rust:steel', [(0, 0, 0), (0, 0, 2.6)], .2, 8), p.lathe('Rust:dark', [(.7, 0), (.7, .25), (.3, .45)], 12)
        with p.at(0, 0, 3.0, -24, tilt=58):
            R = [(.001, 0), (.8, .06), (1.5, .25), (2.1, .55), (2.5, .85)]
            p.lathe('Rust:white', R[::-1], 24), p.lathe('Rust:steel', [(r, q - .07) for r, q in R], 24), p.lathe('Rust:yellow', [(2.5, .78), (2.58, .82), (2.5, .92)], 24)
            for t in range(3):
                q = math.radians(90 + 120 * t)
                p.tube('Rust:steel', [(1.9 * math.cos(q), 1.9 * math.sin(q), .5), (0, 0, 2.1)], .05, 5, False)
            p.lathe('Rust:red', [(.001, 1.85), (.22, 1.9), (.22, 2.3), (.001, 2.35)], 10)
    # three loudspeakers, left
    with p.at(-9.0, -2.4, 11.15):
        p.tube('Rust:steel', [(0, 0, 0), (0, 0, 4.6)], .16, 8), p.lathe('Rust:dark', [(.6, 0), (.6, .2), (.25, .4)], 12)
        for z, r in ((1.5, -32), (2.7, 30), (3.9, -4)):
            with p.at(0, -.1, z, r, tilt=90):
                p.lathe('Rust:cream', [(.2, 0), (.24, .5), (.42, 1.0), (.85, 1.5), (.95, 1.55)], 16), p.lathe('Rust:dark', [(.9, 1.52), (.4, 1.0), (.001, .8)], 16), p.lathe('Rust:steel', [(.001, -.35), (.36, -.3), (.36, .05), (.2, .1)], 12)
    p.tube('Rust:dark', [(-9, -2.2, 11.4), (-8, -2.2, 11.7), (-6.4, -2.4, 11.5), (-5, -3, 11.6)], .09, 5, False)
    for u, k in ((5.6, 5.2), (-6.0, 4.4)):                   # whip aerials
        p.tube('Rust:dark', [(u, -.9, 11.1), (u, -.9, 11.1 + k)], .05, 4)


def platform(p, rng):
    a, b, f = -11.2, 11.2, -8.4
    p.box('Rust:dark', a, f, 0, b, 0, FLOOR, 'zY'), p.solid(a, f, 0, b, 0, FLOOR, 'Rust:dark')
    for i in range(7):                                       # plates
        x0 = a + .15 + i * 3.17
        p.box('Rust:steel', x0, f + .75, FLOOR, x0 + 3.05, -.1, FLOOR + .03, 'zY')
    p.box('Rust:yellow', a, f - .02, FLOOR - .28, b, f + .6, FLOOR + .035, 'zY')
    for i in range(16):
        x0 = a + .2 + i * 1.4
        p.poly('Rust:dark', [(x0, f + .02, FLOOR + .045), (x0 + .7, f + .02, FLOOR + .045), (x0 + 1.15, f + .58, FLOOR + .045), (x0 + .45, f + .58, FLOOR + .045)], (0, 0, 1))
        p.poly('Rust:dark', [(x0, f - .03, FLOOR - .02), (x0 + .7, f - .03, FLOOR - .02), (x0 + .45, f - .03, FLOOR - .26), (x0 - .25, f - .03, FLOOR - .26)], (0, -1, 0))
    for s in (-1, 1):                                        # supplies that came with the signal
        with p.at(s * 9.9, -6.6, FLOOR, -14 * s):
            p.box('Wood', -.9, -.7, 0, .9, .7, 1.3, 'z'), p.box('Rust:dark', -.92, -.72, .5, .92, .72, .7, 'zZ'), p.box('Rust:olive', -.6, -.45, 1.3, .55, .45, 1.95, 'z'), p.box('Rust:yellow', -.62, -.47, 1.55, .57, .47, 1.7, 'zZ')
        p.solid(s * 9.9 - 1, -7.4, 0, s * 9.9 + 1, -5.8, 1.9, 'Wood')


def stage():
    p, rng = Piece('DepotSignal'), np.random.default_rng(26)
    platform(p, rng), banks(p, rng), valve(p), cables(p, rng), roofline(p, rng)
    return p


def into_hall(x, y, z=0.):
    a = math.radians(AT[2])
    return AT[0] + math.cos(a) * x - math.sin(a) * y, AT[1] + math.sin(a) * x + math.cos(a) * y, z


AMBER, WHITE = (1., .60, .24), (1., .84, .62)
LAMPS = [(*into_hall(0, -7.6, 8.6), AMBER, 1.0, 17), (*into_hall(-7.4, -11., 8.), WHITE, .9, 15), (*into_hall(7.4, -11., 8.), WHITE, .9, 15), (*into_hall(0, -10.5, 13.), WHITE, .6, 12)]


def place(S):
    S.add(stage())
    S.put('DepotSignal', AT[0], AT[1], 0, AT[2])
    S.mark('Event', 'Signal', *into_hall(0, -6.2, 3), 5, 3, 4, AT[2])
    x, y, z, w, h = SIGN
    S.mark('EventSign', 'Sign', *into_hall(x, y, z), w, .1, h, AT[2] - 180)
    S.mark('EventCore', 'Core', *into_hall(*CORE), 1, 1, 1, AT[2])
    for day, q in lamps().items():
        S.mark('EventDoors', str(day), *into_hall(*q), .5 if day == 26 else .34, .1, .24 if day == 26 else .2, AT[2] - 180)


def invite_board(S):
    """sister of the odds board, on the other side of the relief crate"""
    n = 'DepotInvite'
    S.sign(n, [], 8.4, 5, 'Rust:dark', post=1.2)
    p = S.P[n]
    p.box('Rust:yellow', -4.35, -.06, 6.2, 4.35, .3, 6.42), p.box('Rust:yellow', -4.35, -.06, 1.05, 4.35, .3, 1.2)
    p.box('Rust:green', -3.3, -.02, 6.42, 3.3, .22, 7.75)
    with p.at(0, -.05, 6.7):
        text(p, 'Rust:white', 'SQUAD BOARD', .75, 5.8)
    for s in (-1, 1):                                        # caged lamps on both ends
        with p.at(s * 3.75, .12, 6.42):
            p.lathe('Rust:dark', [(.3, 0), (.3, .18), (.2, .22)], 10), p.lathe('Glow', [(.18, .2), (.2, .5), (.1, .68), (.001, .7)], 8)
    S.put(n, -10.1, 3, 0, -12)
    S.mark('Invite', 'Invite', -10.1, 2.6, 3.4, 8, 2, 5, -12), S.mark('InviteSign', 'Board', -10.12, 2.9, 3.7, 8, .1, 4.6, 168)
