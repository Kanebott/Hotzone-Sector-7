"""Furniture and fittings that tell what a building is. Back of a piece is +y at rot 0, like in props.py."""
import math
import numpy as np
from props import prop
from facade import block, U

TAU = 2 * math.pi


def legs(p, m, x, y, h, r=.1):
    for a in (-x, x):
        for b in (-y, y):
            p.box(m, a - r, b - r, 0, a + r, b + r, h, 'zZ')


@prop
def RoundTable(p, rng):
    p.lathe('Rust:dark', [(1., 0), (.9, .15), (.14, .3), (.14, 2.8)], 10), p.lathe('Wood:brown', [(0, 2.75), (1.7, 2.8), (1.7, 2.98), (0, 3.)], 14), p.solid(-1.2, -1.2, 0, 1.2, 1.2, 3)
    for a in (.3, 2.4, 4.4):
        with p.at(2.6 * math.cos(a), 2.6 * math.sin(a), 0, math.degrees(a) + 90):
            legs(p, 'Wood:brown', .6, .6, 1.7), p.box('Wood:brown', -.75, -.75, 1.7, .75, .75, 1.9), p.box('Wood:brown', -.75, -.75, 1.9, .75, -.6, 3.9)


@prop
def BarStool(p, rng):
    p.lathe('Rust:steel', [(.7, 0), (.6, .1), (.1, .2), (.1, 2.5)], 9), p.lathe('Rust:wine', [(0, 2.5), (.75, 2.5), (.75, 2.8), (0, 2.85)], 11)


@prop
def PlantPot(p, rng):
    p.lathe('Panel:red', [(.7, 0), (1., 1.5), (1.1, 1.5), (1.1, 1.8), (.9, 1.8), (.85, 1.5), (0, 1.5)], 10), p.solid(-.8, -.8, 0, .8, .8, 1.8)
    for i in range(7):
        a = i * .9
        p.card('Leaf:moss', (.6 * math.cos(a), .6 * math.sin(a), 3.), (1.1 * math.cos(a), 1.1 * math.sin(a), .3), (0, 0, 1.5), 1, nrm=(math.cos(a), math.sin(a), .8))


@prop
def HotelBed(p, rng):
    p.box('Wood:brown', -2.6, -3.6, .4, 2.6, 3.4, 1.3), p.box('Stucco:white', -2.5, -3.5, 1.3, 2.5, 3.3, 2.2), p.box('Rust:wine', -2.65, -3.65, 1.2, 2.65, 1.2, 2.32)
    p.box('Wood:brown', -2.9, 3.4, 0, 2.9, 3.8, 4.6), p.solid(-2.7, -3.6, 0, 2.7, 3.8, 2.3)
    for x in (-1.25, 1.25):
        p.box('Stucco:cream', x - 1, 1.9, 2.2, x + 1, 3.2, 2.75)
    for x in (-3.9, 3.9):
        p.box('Wood:brown', x - .8, 2.2, 0, x + .8, 3.6, 2.2, 'z', True)
        with p.at(x, 2.9, 2.2):
            p.lathe('Stucco:cream', [(.15, 0), (.12, .6), (.6, .6), (.35, 1.4)], 8)


@prop
def GlassCase(p, rng):
    p.box('Wood:brown', -3, -1.1, 0, 3, 1.1, 1.8, 'z', True), p.solid(-3, -1.1, 0, 3, 1.1, 3.6)
    for x in (-2.95, 0, 2.95):
        for y in (-1.05, 1.05):
            p.box('Rust:steel', x - .06, y - .06, 1.8, x + .06, y + .06, 3.6, 'zZ')
    p.box('Rust:steel', -3, -1.1, 3.55, 3, 1.1, 3.68), p.poly('Glass', [(-3, -1.06, 1.8), (.0, -1.06, 1.8), (.0, -1.06, 3.55), (-3, -1.06, 3.55)], (0, -1, 0))
    for i in range(5):
        x = -2.4 + i * 1.15
        p.box(('Rust:yellow', 'Rust:wine', 'Rust:teal')[i % 3], x, -.4, 1.8, x + .6, .2, 2.1 + .3 * (i % 2))


@prop
def Checkout(p, rng):
    p.box('Rust:white', -1.3, -4.5, 0, 1.3, 4.5, 3, 'z', True), p.box('Rust:dark', -1., -4.4, 3, .6, 2., 3.08), p.box('Rust:steel', -1.35, -4.6, 2.9, 1.35, 4.6, 3.02)
    p.box('Rust:cream', -.8, 2.3, 3, .8, 3.6, 4.1), p.box('Rust:dark', -.6, 2.25, 4.1, .6, 2.6, 4.9)
    p.tube('Rust:steel', [(1.1, 4.2, 3), (1.1, 4.2, 8)], .08, 5), p.box('Rust:yellow', .3, 4., 7., 1.9, 4.4, 8.2)


@prop
def FreezerChest(p, rng):
    p.box('Rust:white', -4, -1.5, 0, 4, 1.5, 3, 'zZ', True), p.box('Rust:steel', -4.1, -1.6, 2.9, 4.1, -1.2, 3.15), p.box('Rust:steel', -4.1, 1.2, 2.9, 4.1, 1.6, 3.15), p.rect('Stucco:dark', -4, -1.3, 4, 1.3, 1.9)
    p.poly('Glass', [(-4, -1.3, 3.05), (-.5, -1.3, 3.05), (-.5, 1.3, 3.05), (-4, 1.3, 3.05)], (0, 0, 1))
    for i in range(6):
        x = -3.4 + i * 1.2
        p.box(('Rust:teal', 'Rust:wine', 'Rust:cream')[i % 3], x, -.8, 1.9, x + .9, .5, 2.4)


@prop
def BreadOven(p, rng):
    p.box('Brick:white', -5, -3, 0, 5, 3, 7.5, 'z', True), p.box('Stone', -5.3, -3.3, 7.5, 5.3, 3.2, 8), p.box('Brick:white', -1.4, -.5, 8, 1.4, 2.4, 11, 'zZ')
    for x in (-2.4, 2.4):
        p.box('Rust:dark', x - 1.6, -3.15, 3, x + 1.6, -3, 5.2, 'Y'), p.box('Rust:steel', x - .8, -3.4, 4, x + .8, -3.25, 4.15)
        with p.at(x, -3.02, 5.2, tilt=90):
            p.lathe('Stone', [(2., 0), (2., .2), (1.6, .2)], 12)


@prop
def BreadShelf(p, rng):
    for x in (-2.7, 2.7):
        p.box('Wood:brown', x - .12, -.8, 0, x + .12, .8, 7, 'z')
    for i, z in enumerate((1, 2.6, 4.2, 5.8)):
        p.box('Wood:brown', -2.7, -.8, z, 2.7, .8, z + .14)
        for k in range(5):
            if rng.random() < .6:
                with p.at(-2.1 + k * 1.05, 0, z + .42, rng.uniform(-20, 20), roll=90):
                    p.lathe('Wood:ochre' if 0 else 'Panel:yellow', [(0, -.45), (.28, -.3), (.32, 0), (.28, .3), (0, .45)], 6)
    p.solid(-2.8, -.8, 0, 2.8, .8, 7)


@prop
def WeaponRack(p, rng):
    p.box('Rust:olive', -3, .3, 0, 3, .9, 7, 'z', True), p.box('Rust:olive', -3, -.9, 0, 3, .3, .5), p.box('Rust:olive', -3, -.5, 4.2, 3, .3, 4.5), p.solid(-3, -.9, 0, 3, .3, 5)
    for i in range(7):
        if i in (1, 4):
            continue
        x = -2.5 + i * .84
        p.box('Wood:brown', x - .12, -.5, .5, x + .12, -.1, 2.2), p.box('Rust:dark', x - .09, -.42, 2.2, x + .09, -.16, 3.8), p.tube('Rust:dark', [(x, -.3, 3.8), (x, -.3, 5.4)], .06, 5)


@prop
def DepositBoxes(p, rng):
    """wall of numbered lockers in a vault, 6 wide"""
    p.box('Rust:steel', -3, -.7, 0, 3, .9, 8.4, 'z', True)
    for i in range(6):
        for k in range(9):
            x, z = -2.9 + i * .97, .35 + k * .88
            if rng.random() < .16:                           # broken open
                p.box('Rust:dark', x, -.72, z, x + .9, -.6, z + .8, 'Y')
                with p.at(x, -.75, z, -70):
                    p.box('Rust:zinc', 0, -.06, 0, .9, .06, .8)
            else:
                p.box('Rust:zinc', x, -.86, z, x + .9, -.7, z + .8, 'Y'), p.box('Rust:yellow', x + .62, -.93, z + .32, x + .78, -.86, z + .48, 'Y')


@prop
def GoldStack(p, rng):
    p.box('Wood:old', -1.8, -1.2, 0, 1.8, 1.2, .5, '', True), p.solid(-1.5, -1, 0, 1.5, 1, 1.6)
    for k in range(3):
        for i in range(4 - k):
            for j in range(2):
                x, y = -1.4 + i * .72 + k * .36, -.85 + j * .9
                p.box('Rust:yellow', x, y, .5 + k * .36, x + .64, y + .8, .82 + k * .36, 'z')


@prop
def FuelPump(p, rng):
    p.box('Concrete', -1.6, -1.2, 0, 1.6, 1.2, .5, 'z', True), p.box('Rust:wine', -1.2, -.8, .5, 1.2, .8, 6, 'z', True), p.box('Rust:cream', -1.25, -.86, 3.6, 1.25, .86, 5.4), p.box('Rust:dark', -.9, -.95, 4, .9, -.86, 5.1, 'Y')
    p.box('Rust:cream', -1.3, -.5, 6, 1.3, .5, 7.2), p.tube('Rust:dark', [(1.2, 0, 4.6), (1.9, -.2, 4.2), (2., -.3, 1.6), (1.5, -.4, 1.2), (1.35, -.2, 3.4)], .1, 5)


@prop
def Billiard(p, rng):
    legs(p, 'Wood:brown', 3.6, 1.8, 2.6, .3), p.box('Wood:brown', -4.3, -2.4, 2.4, 4.3, 2.4, 3.3), p.rect('Stucco:green', -3.8, -1.9, 3.8, 1.9, 3.32), p.solid(-4.3, -2.4, 0, 4.3, 2.4, 3.3)
    for i in range(6):
        with p.at(float(rng.uniform(-3, 3)), float(rng.uniform(-1.5, 1.5)), 3.32):
            p.lathe(('Rust:wine', 'Rust:yellow', 'Stucco:cream')[i % 3], [(0, 0), (.14, .1), (.14, .2), (0, .3)], 6)


@prop
def Piano(p, rng):
    p.box('Wood:brown', -2.8, -.2, 0, 2.8, 1.3, 5.2, 'z', True), p.box('Wood:brown', -2.8, -1.4, 2.6, 2.8, -.2, 3.1), p.box('Stucco:cream', -2.5, -1.35, 3.1, 2.5, -.5, 3.18), p.solid(-2.8, -1.4, 0, 2.8, 0, 3.1)
    for i in range(20):
        if i % 7 not in (2, 6):
            p.box('Rust:dark', -2.4 + i * .245, -.95, 3.18, -2.28 + i * .245, -.5, 3.26, 'z')
    for x in (-2.5, 2.5):
        p.box('Wood:brown', x - .15, -1.3, 0, x + .15, -1, 2.6, 'zZ')


@prop
def Pew(p, rng):
    p.box('Wood:brown', -4.5, -.7, 1.5, 4.5, .7, 1.7), p.box('Wood:brown', -4.5, .55, 1.5, 4.5, .75, 4)
    for x in (-4.4, 4.4):
        p.box('Wood:brown', x - .15, -.8, 0, x + .15, .8, 3, 'z')
    p.solid(-4.5, -.7, 0, 4.5, .75, 1.8)


@prop
def Barrow(p, rng):
    """luggage trolley of a hotel"""
    p.box('Rust:wine', -1.3, -2.2, .6, 1.3, 2.2, .85, '', True)
    for y in (-2.1, 2.1):
        p.tube('Rust:yellow', [(-1.2, y, .8), (-1.2, y, 5.6), (0, y, 6.2), (1.2, y, 5.6), (1.2, y, .8)], .09, 5)
    p.tube('Rust:yellow', [(0, -2.1, 6.2), (0, 2.1, 6.2)], .09, 5), p.box('Wood:brown', -.9, -1.4, .85, .9, .4, 2.5), p.box('Rust:teal', -.8, .5, .85, .7, 1.8, 2.1)


@prop
def Podium(p, rng):
    p.box('Wood:brown', -1.4, -.8, 0, 1.4, .8, 4, 'z', True), p.poly('Wood:brown', [(-1.7, -1., 4), (1.7, -1, 4), (1.7, 1, 4.8), (-1.7, 1, 4.8)], (0, -.4, 1)), p.poly('Wood:brown', [(-1.7, 1, 4), (1.7, 1, 4), (1.7, 1, 4.8), (-1.7, 1, 4.8)], (0, 1, 0))


@prop
def WashMachine(p, rng):
    p.box('Rust:white', -1.5, -1.4, 0, 1.5, 1.4, 4.2, 'z', True), p.box('Rust:steel', -1.4, -1.46, 3.4, 1.4, -1.4, 4, 'Y')
    with p.at(0, -1.4, 1.9, tilt=90):
        p.lathe('Rust:steel', [(1.1, 0), (1.1, .18), (.85, .22), (.85, .05)], 14), p.lathe('Glass', [(.85, .08), (0, .2)], 12)


@prop
def BookTable(p, rng):
    p.box('Wood:brown', -3, -1.6, 2.5, 3, 1.6, 2.8), legs(p, 'Wood:brown', 2.7, 1.3, 2.5, .15), p.solid(-3, -1.6, 0, 3, 1.6, 2.8)
    for i in range(12):
        x, y = -2.5 + (i % 6), -.8 + 1.5 * (i // 6)
        with p.at(x, y, 2.8, float(rng.uniform(-25, 25))):
            p.box(('Rust:wine', 'Rust:teal', 'Rust:cream', 'Rust:dark')[i % 4], -.35, -.5, 0, .35, .5, .2 + .2 * int(rng.integers(4)), 'z')
