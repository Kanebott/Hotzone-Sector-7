"""Buildings of School No. 7 and its park: every function draws one of a kind. Front to -y, see arch.py."""
import math
import numpy as np
from arch import Arch, TAU
from works import beam


def klass(b, x0, x1, y, z, lab=False, side=1):
    """class room between x0 and x1 with its middle at y: blackboard on the west wall (side 1) or the east wall"""
    w = x0 + .5 if side > 0 else x1 - .5
    b.put('Blackboard', w + side * .4, y, z, 90 * side)
    b.put('Desk', w + side * 4.4, y - 3.4, z, -90 * side)
    n = int((x1 - x0 - 9) // 4.6)
    for i in range(n):
        for v in (-4, 0, 4) if not lab else (-3, 3):
            if b.rng.random() < .82:
                b.put('LabTable' if lab else 'SchoolDesk' if b.rng.random() < .8 else 'DeskDown', w + side * (8.6 + 4.6 * i), y + v - .4, z, -90 * side)


def MainSchool():
    """School No. 7: yellow palace of the fifties. Portico with balcony, clock gable, classes along long corridors, assembly hall with stage and balcony behind"""
    b = Arch('MainSchool', 81, 'Wood:white', 'Stone', 'Stucco:yellow', 'Stucco:mint')
    X, Y = 54, 17
    b.ground(-X, -Y, X, Y, 'Tiles:sand', 'Stone'), b.ground(-22, Y, 22, 57, 'Parquet', 'Stone')
    W = [-47, -38, -29, -20, 20, 29, 38, 47]
    b.shell(-X, -Y, X, Y, 0, 13, [('win', x, 5.4, 2.6, 10) for x in W] + [('dbl', -7, 5.4), ('dbl', 0, 5.4), ('dbl', 7, 5.4)], [('win', -50, 4), ('door', -29), ('dbl', -9, 6), ('dbl', 9, 6), ('door', 29), ('win', 50, 4)], [('door', 0), ('win', -10)], [('door', 0), ('win', -10)])
    def floor(z, top=False):
        b.wall('x', -3.2, -53, -13.4, z, 13 if not z else 12, [('door', -47), ('door', -17)]), b.wall('x', -3.2, 13.4, 53, z, 13 if not z else 12, [('door', 17), ('gap', 44, 5)])
        for q in (-1, 1):
            b.wall('y', q * 13.6, -16, -3.4, z, 13 if not z else 12, [('gap', -8, 6)] if q < 0 else ()), b.wall('y', q * 33.6, -16, -3.4, z, 13 if not z else 12, [('door', -13)] if q > 0 else ())
        b.wall('x', 3.4, -53, -45, z, 13 if not z else 12), b.wall('x', 3.4, -35, 35, z, 13 if not z else 12, [('door', -29), ('gap', -9 if not z else 0, 7)] + ([('gap', 9, 7)] if not z else []) + [('door', 29)]), b.wall('x', 3.4, 45, 53, z, 13 if not z else 12)
        for x in (-45, -35, 35, 45):
            b.wall('y', x, 3.6, 16, z, 13 if not z else 12)
        for x in (-22, 22):
            b.wall('y', x, 3.6, 16, z, 13 if not z else 12)
    floor(0)
    H = [b.ustair(q * 40, 3.4, 0, 4.2, 0, 13, 8.4, 4) for q in (-1, 1)]
    b.put('Podium', 0, -12, 0, 180), b.put('PlantPot', -12, -15), b.put('PlantPot', 12, -15), b.put('Bench', 0, 2, 0, 180), b.loot('Corpse', 5, -9, 0, 30)
    klass(b, -53, -34, -10, 0), klass(b, -33, -14, -10, 0), klass(b, 14, 33, -10, 0, side=-1), klass(b, 34, 53, -10, 0, side=-1)
    b.put('Table', -26, 8), b.loot('Crate', -33, 13, 0, 90), b.loot('Toolbox', 24, 7, 0, 90), b.put('Sink', 26, 15.4), b.put('Toilet', 32, 15), None, b.loot('Safe', -35.4, -15, 0, -90), b.loot('MedCabinet', 52.8, -14.6, 0, -90)
    for x, y, l in ((-43, -10, 1), (-24, -10, 0), (24, -10, 1), (43, -10, 0), (0, -9, 1), (-30, 0, 0), (0, 0, 1), (30, 0, 1)):
        b.lamp(x, y, 12, l)
    # portico with balcony
    for x in (-11.4, -4, 4, 11.4):
        b.column(x, -23.6, -.5, 11.8, 1., 'Stone')
    b.p.box('Stone', -13.4, -25.6, 11.8, 13.4, -Y, 13, '', True), b.keep.append((-14, -26, 14, -Y))
    for a, c in (((-13, -25.2), (13, -25.2)), ((-13, -25.2), (-13, -17)), ((13, -25.2), (13, -17))):
        b.rail((*a, 13), (*c, 13), True, 'Rust:white')
    for k, z in enumerate((13, 25)):
        b.part('BC'[k])
        b.slab(-X, -Y, X, Y, z, 'Parquet', holes=H)
        b.shell(-X, -Y, X, Y, z, 12, [('win', x, 5.4, 2.4, 9.4) for x in W] + ([('win', -7, 5), ('dbl', 0, 5.4), ('win', 7, 5)] if not k else [('win', -7, 5), ('win', 0, 5), ('win', 7, 5)]), [('win', -50, 4), ('win', -29), ('win', 29), ('win', 50, 4)] + ([('dbl', 0, 7)] if not k else [('dbl', 0, 6)]), [('win', 0), ('win', -10)], [('win', 0), ('win', -10)])
        floor(z)
        klass(b, -53, -34, -10, z, k == 1), klass(b, -33, -14, -10, z), klass(b, 34, 53, -10, z, k == 0, -1), klass(b, 14, 33, -10, z, side=-1) if k else None
        for q in (-1, 1) if not k else ():
            b.ustair(q * 40, 3.4, 0, 4.2, z, z + 12, 8.4, 4)
        for x, y, l in ((-43, -10, k), (-24, -10, 1), (24, -10, k), (43, -10, 1), (0, -9, 1), (-30, 0, 1 - k), (0, 0, 1), (30, 0, k)):
            b.lamp(x, y, z + 11, l)
    for x in (17, 23, 29):                                   # staff room on the first floor
        b.put('Desk', x, -10, 13, 180)
    b.loot('Safe', 15, -15, 13, 90), b.put('Files', 20, -15.4, 13, 180), b.put('Sofa', -9, -15, 13, 180), b.loot('Wardrobe', 26, 15, 13), b.loot('MedCabinet', -33.6, 10, 13, 90), b.put('Bookcase', -26, 15.4, 13), b.loot('Corpse', -18, 1, 13, 80), b.loot('Toolbox', 30, 8, 13, 20)
    b.loot('Crate', 26, 14, 25, 10), b.loot('AmmoBox', 0, -13, 25, 0), None, b.loot('Corpse', 6, -8, 25, 60), b.loot('Safe', -24, 15, 25), b.put('Bookcase', -29, 15.4, 25), b.loot('Toolbox', 48, 0, 25, 40), None
    # assembly hall
    p = b.part('H')
    b.wall('y', -21.5, Y, 57, 0, 26, [('tall', 24, 5, 2, 17), ('tall', 33, 5, 2, 17), ('tall', 42, 5, 2, 17), ('door', 51)], -1), b.wall('y', 21.5, Y, 57, 0, 26, [('tall', 24, 5, 2, 17), ('tall', 33, 5, 2, 17), ('tall', 42, 5, 2, 17), ('door', 51)], 1), b.wall('x', 56.5, -22, 22, 0, 26, (), 1)
    p.box('Parquet', -17, 46, 0, 17, 56, 3, 'z', True), b.flight(-12, 42, 0, 5, 0, 3, 4, 'Wood:brown', ''), b.flight(12, 42, 0, 5, 0, 3, 4, 'Wood:brown', '')
    for x in (-15.6, 15.6):
        p.box('Stucco:rose', x - 2.4, 46.4, 3, x + 2.4, 47, 21, '', True)
    p.box('Stucco:rose', -18, 46.2, 18, 18, 47.2, 23), p.box('Wood:brown', -21, 46, 0, -17, 46.6, 24, '', False)
    p.box('Wood:brown', -21, 17.6, 11.9, 21, 26, 13, '', True), b.rail((-21, 25.8, 13), (21, 25.8, 13), True, 'Rust:white')
    b.put('Piano', -8, 51, 3, 20), b.put('Podium', 6, 49, 3, 0), b.loot('Safe', 13, 54.6, 3), b.loot('Corpse', 2, 52, 3, 70), b.loot('AmmoBox', -14, 21, 13, 0), b.loot('Corpse', 12, 21, 13, 20)
    for i in range(4):
        for x in (-12, 12):
            b.put('SeatRow', x + b.rng.uniform(-.6, .6), 26 + 4 * i, 0, 180 + b.rng.uniform(-6, 6))
    b.loot('Toolbox', 0, 33, 0, 20), None
    b.chandelier(0, 34, 24, 4, 6, True), b.lamp(0, 51, 23.6, False)
    b.flat(-22, Y, 22, 57, 25, 2.6, gaps=[('S', 0, 44)]), b.loot('Crate', -14, 44, 25, 30), b.put('ACUnit', 12, 40, 25.4)
    # roof with the clock
    p = b.part('R')
    b.slab(-X, -Y, X, Y, 37, 'Concrete'), b.cornice(-X, -Y, X, Y, 36.2), b.gable(-X, -Y, X, Y, 38, 11, 'x', 'Rust:teal', 1.6, hip=14)
    p.box('Stucco:yellow', -12, -Y - 1, 36, 12, -Y + 8, 49, '', True), p.box('Stone', -13, -Y - 2, 49, 13, -Y + 9, 50.2)
    p.poly('Stone', [(-13, -Y - 1.6, 50.2), (13, -Y - 1.6, 50.2), (0, -Y - 1.6, 56)], (0, -1, 0)), p.poly('Rust:teal', [(-13, -Y - 2, 50.2), (0, -Y - 2, 56.2), (0, -Y + 9, 56.2), (-13, -Y + 9, 50.2)], (-5, 0, 13)), p.poly('Rust:teal', [(13, -Y - 2, 50.2), (0, -Y - 2, 56.2), (0, -Y + 9, 56.2), (13, -Y + 9, 50.2)], (5, 0, 13)), p.poly('Stone', [(-13, -Y + 9, 50.2), (13, -Y + 9, 50.2), (0, -Y + 9, 56)], (0, 1, 0))
    with p.at(0, -Y - 1, 42.6, tilt=90):
        p.lathe('Stone', [(5.4, 0), (5.4, .5), (4.8, .7), (4.8, .3)], 24), p.lathe('Rust:white', [(4.8, .3), (0, .3)], 24)
    for i in range(12):
        t = TAU * i / 12
        p.box('Rust:dark', 4.1 * math.sin(t) - .2, -Y - 1.5, 42.6 + 4.1 * math.cos(t) - .3, 4.1 * math.sin(t) + .2, -Y - 1.3, 42.6 + 4.1 * math.cos(t) + .3)
    p.tube('Rust:dark', [(0, -Y - 1.6, 42.6), (1.4, -Y - 1.6, 44.8)], .22, 4), p.tube('Rust:dark', [(0, -Y - 1.6, 42.6), (-2.6, -Y - 1.6, 40.4)], .16, 4)
    b.sign('x', -25.6, -1, 0, 11.5, 'SCHOOL No. 7', 22, 1.6, 'Rust:teal', 'Rust:cream')
    return b


def SportsHall():
    """sports hall under a round roof: ball court, wall bars, ropes, gallery over the changing rooms"""
    b = Arch('SportsHall', 82, 'Rust:steel', 'plain', 'Panel:blue', 'Stucco:cream')
    p, X, Y = b.p, 24, 36
    b.ground(-X, -Y, X, Y, 'Parquet', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 16, [('win', -17, 7), ('dbl', 0, 8), ('win', 17, 7)], [('door', -16), ('gate', 8, 13, 0, 11, dict(up=8))], [('steel', y, 10, 7, 14) for y in (-8, 5, 18, 30)] + [('door', -27)], [('steel', y, 10, 7, 14) for y in (-8, 5, 30)] + [('door', 18)])
    b.wall('x', -18, -23, 23, 0, 10.4, [('door', -19), ('gap', 0, 7), ('door', 19)]), b.wall('y', -7, -35, -18.4, 0, 10.4, [('door', -30)]), b.wall('y', 7, -35, -18.4, 0, 10.4, [('door', -30)])
    for q in (-1, 1):
        b.put('Lockers', q * 20, -34.4, 0, 180), b.put('Lockers', q * 12, -34.4, 0, 180), b.put('Bench', q * 14, -25)
    b.loot('Wardrobe', -22.4, -21, 0, 90), b.loot('MedCabinet', 23, -24, 0, -90), b.loot('Corpse', 12, -22, 0, 60), b.put('PlantPot', 5, -33.6)
    for y, r in ((33.6, 0), (-16.6, 180)):                   # hoops on the end walls
        with p.at(0, y, 0, r):
            p.box('Rust:white', -3, .6, 9.4, 3, .9, 13.4), p.box('Rust:wine', -1, .5, 10, 1, .62, 11.6), p.tube('Rust:rust', [(1.1 * math.cos(TAU * i / 10), -1.1 + 1.1 * math.sin(TAU * i / 10), 10) for i in range(11)], .1, 4, False), p.tube('Rust:steel', [(0, .8, 11.4), (0, 1.6 if r == 0 else .9, 11.4)], .2, 4)
    for x0, y0, x1, y1 in ((-18, -14, 18, -13.6), (-18, 31, 18, 31.4), (-18, -14, -17.6, 31), (17.6, -14, 18, 31), (-18, 8.3, 18, 8.7)):
        p.rect('Rust:white', x0, y0, x1, y1, .05)
    for i in range(16):
        t, u = TAU * i / 16, TAU * (i + 1) / 16
        p.poly('Rust:white', [(5 * math.cos(t), 8.5 + 5 * math.sin(t), .05), (5 * math.cos(u), 8.5 + 5 * math.sin(u), .05), (4.6 * math.cos(u), 8.5 + 4.6 * math.sin(u), .05), (4.6 * math.cos(t), 8.5 + 4.6 * math.sin(t), .05)], (0, 0, 1))
    for y in (-1.6, 11.6, 24):                               # wall bars
        for k in range(9):
            p.box('Wood:brown', -23, y - 1.9, .8 + k, -22.6, y + 1.9, 1.05 + k)
        p.box('Wood:brown', -23, y - 2, 0, -22.4, y - 1.8, 9.6), p.box('Wood:brown', -23, y + 1.8, 0, -22.4, y + 2, 9.6)
    for x in (14, 17, 20):                                   # ropes
        p.tube('Wood:old', [(x, 26, 21), (x + .3, 26.2, 10), (x, 26, 1)], .16, 5)
    for x, y, r in ((-12, 2, 0), (-10, 22, 25), (10, 0, 90)):   # vaulting boxes and mats
        with p.at(x, y, 0, r):
            p.box('Wood:brown', -1.4, -2.6, 0, 1.4, 2.6, 3.8, 'z', True), p.box('Stucco:cream', -1.6, -2.8, 3.8, 1.6, 2.8, 4.4)
    p.box('Stucco:blue', -6, 12, 0, 2, 17, .7, 'z', True), p.box('Stucco:blue', 2.4, 12, 0, 10, 17, .7, 'z', True), p.box('Stucco:rose', 13, 32, 0, 22, 35, 3, 'z', True)
    b.loot('Toolbox', -21, 32, 0, 90), b.loot('Crate', 16, 33.4, 3, 0), b.loot('Corpse', 0, 9, 0, 100), b.loot('AmmoBox', -4, 27, 0, 30)
    b.flight(-20.6, -5, 180, 3.8, 0, 11, 12.6, 'Rust:steel')
    p = b.part('B')
    p.box('Wood:old', -23, -35, 9.9, 23, -17.6, 11, '', True), b.rail((-18.6, -17.7, 11), (23, -17.7, 11), True, 'Rust:white')
    for i in range(3):
        p.box('Wood:brown', -14, -34.6 + 3 * i, 11, 20, -31.6 + 3 * i, 15.2 - 1.4 * i, 'zY', True)
    b.loot('Safe', 21, -20, 11, -90), b.loot('Toolbox', -20, -33, 11, 0)
    b.barrel(-X, -Y, X, Y, 16, 11, 'Rust:zinc', 'Wood:old', 12, 'Panel:cream')
    for y in range(-24, 36, 12):                             # ribs
        for i in range(12):
            a, c = math.pi * i / 12, math.pi * (i + 1) / 12
            beam(p, 'Rust:white', (-23 * math.cos(a), y, 15.6 + 10.4 * math.sin(a)), (-23 * math.cos(c), y, 15.6 + 10.4 * math.sin(c)), .3)
    for x, y, l in ((-10, 0, 1), (10, 0, 0), (-10, 20, 0), (10, 20, 1), (0, -26, 1)):
        b.lamp(x, y, 23, l, 3, .6)
    for i, c in enumerate(('blue', 'yellow', 'dark', 'exit', 'wine')):    # the five rings on the front
        with p.at(-9 + 4.5 * i, -Y - .3, 21 - 2 * (i % 2), tilt=90):
            p.tube('Rust:' + c if c != 'blue' else 'Stucco:blue', [(2.2 * math.cos(TAU * j / 14), 2.2 * math.sin(TAU * j / 14), 0) for j in range(15)], .3, 5, False)
    b.sign('x', -Y, -1, 0, 11.6, 'SPORTS HALL', 20, 2.4, 'Rust:white', 'Rust:teal')
    return b


def Library():
    """town library: a maze of shelves on two floors round a hall with a glass roof"""
    b = Arch('Library', 83, 'Wood:brown', 'Stone', 'Brick:red', 'Stucco:cream')
    p, X, Y = b.p, 36, 25
    b.ground(-X, -Y, X, Y, 'Parquet', 'Stone')
    b.shell(-X, -Y, X, Y, 0, 14, [('arch', x, 7, 2.4, 11.4) for x in (-29, -19, 19, 29)] + [('dbl', 0, 8)], [('win', -28, 6), ('door', -14), ('win', 0, 6), ('win', 14, 6), ('door', 28)], [('win', -14, 6), ('win', 0, 6), ('door', 14)], [('win', -14, 6), ('door', 0), ('win', 14, 6)])
    for q in (-1, 1):
        for y in (-13, 0, 13):
            b.column(q * 14, y, 0, 13, .9, 'Stone')
    for x in (-32, -26, -20, 20, 26, 32):                    # shelves, back to back, with a way through
        for y in (-19, -11, 3, 11, 19) if x % 4 else (-15, -7, 1, 9):
            for q in (-1, 1):
                if b.rng.random() < .92 and not (abs(x) == 32 and abs(y) > 10 and x < 0 and y > 0) and not (x == 32 and -4 < y < 6):
                    b.put('Bookcase', x + q * .75, y, 0, -90 * q)
    b.counter(-7, -13, 7, -11.4), b.put('Files', -9.6, -7, 0, 90), b.put('BookTable', -6, 1), b.put('BookTable', 6, -2, 0, 40), b.put('PlantPot', 9, 21), b.loot('Corpse', 3, 5, 0, 20), b.loot('Safe', -4, -9.4, 0, 0), b.loot('Toolbox', -33.6, 20, 0, 90), b.loot('Crate', 33, -22, 0, 0), b.loot('Corpse', -23, -4, 0, 95), b.loot('Wardrobe', 11.8, 23.4, 0, 0)
    h = b.flight(0, 9, 0, 6, 0, 7, 8.4, 'Stone')
    p.box('Stone', -10.4, 17.4, 5.9, 10.4, 22, 7, '', True)
    for q in (-1, 1):
        b.flight(q * 7.6, 17.4, 180, 4.4, 7, 14, 8.4, 'Stone')
    for x, y, l in ((-26, -8, 1), (-26, 12, 0), (26, -8, 0), (26, 12, 1), (0, -20, 1)):
        b.lamp(x, y, 13, l)
    p = b.part('B')
    b.slab(-X, -Y, X, Y, 14, 'Parquet', holes=[(-13, 13, -10, 24.4)])
    for a, c in (((-13, -10), (13, -10)), ((-13, -10), (-13, 24)), ((13, -10), (13, 24))):
        b.rail((*a, 14), (*c, 14), True, 'Wood:brown')
    p.box('Parquet', -13, 4.4, 12.9, -4.6, 9, 14, '', True), p.box('Parquet', 4.6, 4.4, 12.9, 13, 9, 14, '', True), b.rail((-4.7, 4.4, 14), (-4.7, 9, 14), True, 'Wood:brown'), b.rail((4.7, 4.4, 14), (4.7, 9, 14), True, 'Wood:brown')
    b.shell(-X, -Y, X, Y, 14, 12, [('win', x, 6) for x in (-29, -19, -6, 6, 19, 29)], [('win', x, 6) for x in (-28, -18, 18, 28)], [('win', y, 6) for y in (-14, 0)] + [('door', 14)], [('win', y, 6) for y in (-14, 0, 14)])
    b.wall('y', -17, -24, 24, 14, 12, [('gap', -15, 6), ('door', 6.7), ('gap', 19, 6)]), b.wall('y', 17, -24, 24, 14, 12, [('gap', -15, 6), ('gap', 6.7, 6)]), b.wall('x', 14, 17.4, 35, 14, 12, [('door', 30)])
    for x in (-31, -25):
        for y in (-18, -9, 1, 10):
            b.put('Bookcase', x, y, 14, 90), b.put('Bookcase', x + 1.5, y, 14, -90)
    for x, y in ((23, -15), (30, -15), (23, -3), (30, 6)):
        b.put('Table', x, y, 14, 15 * x)
    b.put('Desk', 27, 21, 14), b.put('Files', 34.6, 18, 14, -90), b.loot('Safe', 20, 23, 14), b.loot('MedCabinet', 35.4, 8, 14, -90), b.loot('Wardrobe', -34.6, 21, 14, 90), b.loot('AmmoBox', 0, -20, 14, 20), b.loot('Corpse', 26, -9, 14, 70), b.loot('Toolbox', -20, -21, 14, 0), b.put('Television', 8, -23.4, 14, 180)
    for x, y, l in ((-26, -4, 1), (26, -6, 1), (26, 19, 0), (0, -18, 0)):
        b.lamp(x, y, 25, l)
    p = b.part('C')
    e = None
    b.flat(-X, -Y, X, Y, 26, 2.6, holes=[(-13, 13, -10, 18)]), b.cornice(-X, -Y, X, Y, 25)
    for x0, x1 in ((-13, 0), (0, 13)):                       # glass roof
        for i in range(4):
            y0, y1 = -10 + 7 * i, -3 + 7 * i
            z0, z1 = (26.4, 33) if x0 else (33, 26.4)
            if (i, x0) != (2, 0):
                for g in (-1, 1):
                    p.poly('Glass', [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], (g * (-6.6 if x0 else 6.6), 0, g * 13))
            beam(p, 'Rust:white', (x0, y0, z0), (x1, y0, z1), .25)
        beam(p, 'Rust:white', (x0, 18, 26.4 if x0 else 33), (x1, 18, 33 if x0 else 26.4), .25)
    beam(p, 'Rust:white', (0, -10, 33), (0, 18, 33), .3), b.p.solid(-13, -10, 27, 13, 18, 28)
    for y, g in ((-10, -1), (18, 1)):
        p.poly('Glass', [(-13, y, 26.4), (13, y, 26.4), (0, y, 33)], (0, g, 0)), p.poly('Glass', [(-13, y, 26.4), (13, y, 26.4), (0, y, 33)], (0, -g, 0))
    for i, (x, c, h_) in enumerate(((-9.6, 'Rust:wine', 11), (-6.8, 'Rust:teal', 12.6), (6.8, 'Rust:yellow', 12), (9.6, 'Rust:olive', 10.6))):    # giant books beside the door
        b.p.box(c, x - 1.2, -Y - 3.4, -.6, x + 1.2, -Y, h_, 'zY', True), b.p.box('Rust:cream', x - .9, -Y - 3.5, 1, x + .9, -Y - 3.4, 1.8, 'Y'), b.p.box('Rust:cream', x - .9, -Y - 3.5, h_ - 2, x + .9, -Y - 3.4, h_ - 1.4, 'Y')
    b.keep.append((-12, -30, 12, -Y))
    b.sign('x', -Y, -1, 0, 14, 'LIBRARY', 18, 2.6, 'Stone', 'Rust:dark')
    return b


def BoardingHouse():
    """boarding house: every room opens to an outside gallery, four floors, open stairs at both ends. Whoever walks there is seen from the yard"""
    b = Arch('BoardingHouse', 84, 'Wood:white', 'plain', 'Panel:mint', 'Stucco:blue')
    X, B, F = 39, 11, -9
    b.ground(-X, F, X, B, 'Parquet', 'Concrete'), b.ground(-X - 11, F - 7, X + 11, F, 'Concrete', 'Concrete'), b.ground(-X - 11, F, -X, 5, 'Concrete', 'Concrete'), b.ground(X, F, X + 11, 5, 'Concrete', 'Concrete')
    R = [-X + 13 * i for i in range(7)]
    def storey(z):
        ops = []
        for i in range(6):
            m = (R[i] + R[i + 1]) / 2
            ops += [('door', m - 3.4), ('win', m + 2.6, 4)]
        b.shell(-X, F, X, B, z, 12, ops, [('win', (R[i] + R[i + 1]) / 2, 5) for i in range(6)], (), ())
        for i in range(1, 6):
            b.wall('y', R[i], F + 1, B - 1, z, 12, {2: [('hole', 5, 4.6, 0, 7.6)], 4: [('hole', -4, 4.4, 0, 7.6)]}.get(i, ()))
    storey(0)
    b.part('G')
    def gallery(z):
        p = b.p
        p.box('Concrete', -X - 11, F - 7, z - 1.1, X + 11, F, z, '', True), b.rail((-X - 11, F - 6.8, z), (X + 11, F - 6.8, z), True, 'Rust:teal')
        for q in (-1, 1):
            b.rail((q * (X + 10.8), F - 7, z), (q * (X + 10.8), F, z), True, 'Rust:teal')
        for x in np.linspace(-X - 10.4, X + 10.4, 9):
            b.column(float(x), F - 6.4, z - 12, z - 1.1, .45, 'Concrete', True)
    def stairs(z):
        for q in (-1, 1):
            b.ustair(q * (X + 5.4), F, 0, 4.2, z, z + 12, 8.6, 4.4, rails=True)
        for q in (-1, 1):
            beam(b.p, 'Rust:steel', (q * (X + 10.6), 4, z), (q * (X + 10.6), 4, z + 12), .4), beam(b.p, 'Rust:steel', (q * (X + 10.6), 4, z), (q * (X + 10.6), F, z + 12), .25)
    gallery(12), stairs(0)
    g = b.part('H')
    gallery(24), stairs(12)
    b.again(g, 12)
    u = b.part('U')
    b.slab(-X, F, X, B, 12, 'Parquet'), storey(12)
    b.again(u, 12), b.again(u, 24)
    b.part('R'), b.flat(-X, F, X, B, 48, 2), b.p.box('Concrete', -X - 11, F - 7, 47, X + 11, F, 48, '', True)
    for q in (-1, 1):
        b.p.box('Concrete', q * X, F, 47, q * (X + 11), 5, 48, '', True) if q > 0 else b.p.box('Concrete', -X - 11, F, 47, -X, 5, 48, '', True)
    rng, L = b.rng, ['Wardrobe', 'Toolbox', 'Crate', 'Corpse', 'MedCabinet', 'Safe', 'Corpse', 'AmmoBox', 'Wardrobe', 'Toolbox', 'Crate', 'Corpse', 'Safe']
    for f in range(4):
        z = 12 * f
        for i in range(6):
            x0, x1, k = R[i], R[i + 1], (f * 5 + i * 3) % 6
            m = (x0 + x1) / 2
            if k < 3:
                b.put('Bed', x1 - 2.8, 5.6, z, 0), b.put('Bed', x1 - 2.8, -3.6, z, 180) if k else None, b.put('Table', x0 + 3.4, 8, z)
            elif k == 3:
                b.put('Stove', x1 - 3, 9.4, z), b.put('Fridge', x1 - 7, 9.2, z), b.put('Table', x1 - 4, 1, z)
            elif k == 4:
                b.put('Sofa', m + 1, 9, z), b.put('Television', x1 - 1.6, 0, z, -90)
            else:
                b.put('Bookcase', x1 - 3, 10, z), b.put('Desk', x1 - 4.4, 2, z, 180)
            if (f * 6 + i) % 2 == 0:
                n = L[(f * 3 + i // 2) % len(L)]
                b.loot(n, x0 + 2.2 if n != 'MedCabinet' else x0 + .8, 1.6, z, 90)
            b.lamp(m, 1, z + 11, (f + i) % 3 != 0)
    b.put('Bench', 10, F - 5, 0, 180), b.put('Pram', -20, F - 3, 24, 40)
    b.sign('x', F - 7, -1, 0, 10.6, 'BOARDING HOUSE', 26, 1.8, 'Rust:white', 'Rust:teal')
    return b


def Nursery():
    """five small houses in five colours on one glazed corridor"""
    b = Arch('Nursery', 85, 'Rust:white', 'plain', 'Panel:cream', 'Stucco:cream')
    b.ground(-50, -4, 50, 4, 'Tiles:sand', 'Concrete')
    HS = ((-34, -1, 'Panel:yellow', 'Rust:wine'), (34, -1, 'Panel:red', 'Rust:teal'), (-37, 1, 'Panel:blue', 'Rust:yellow'), (0, 1, 'Panel:mint', 'Rust:wine'), (37, 1, 'Panel:pale', 'Rust:exit'))
    S = [('glass', x, 7, 1, 9) for x in (-18, -9.6, 9.6, 18)] + [('dbl', 0, 7), ('gap', -34, 6), ('gap', 34, 6), ('door', -47.4), ('door', 47.4)]
    b.shell(-50, -4, 50, 4, 0, 11, S, [('glass', x, 7, 1, 9) for x in (-19, 19)] + [('gap', -37, 6), ('gap', 0, 6), ('gap', 37, 6)], [('dbl', 0, 5)], [('dbl', 0, 5)])
    for i, (x, q, skin, roof) in enumerate(HS):
        y0, y1 = (4, 27) if q > 0 else (-27, -4)
        b.ground(x - 11.5, y0, x + 11.5, y1, 'Parquet', 'Concrete')
        f = [('win', x, 9, 2, 8.6)] if i != 3 else [('door', x)]
        for ax, pos, a, c, o, ops in (('x', y0 + .5 if q < 0 else y1 - .5, x - 11.5, x + 11.5, q, f), ('y', x - 11, y0, y1, -1, [('win', (y0 + y1) / 2 + 3 * q, 6, 2, 8.6)]), ('y', x + 11, y0, y1, 1, [('door', (y0 + y1) / 2)] if i in (0, 2, 4) else [('win', (y0 + y1) / 2, 6, 2, 8.6)])):
            b.wall(ax, pos, a, c, 0, 11, ops, o, skin)
        b.lamp(x, (y0 + y1) / 2, 14 if i != 2 else 10, i != 1)
    for i in range(6):                                       # nap house, play house, kitchen, music, wash room
        b.put('Cot', -45 + 5.6 * (i % 3), 17 + 7.4 * (i // 3), 0, 0 if i > 2 else 180)
    b.put('Toys', -40, -14), b.put('Toys', -31, -20, 0, 70), b.put('Toys', -36, -22, 0, 140), None, b.put('Bench', -41, -9, 0, 90)
    b.put('Stove', 26, -25, 0, 180), b.put('Stove', 30, -25, 0, 180), b.put('Fridge', 42, -24.6, 0, 180), b.put('Table', 34, -14), b.put('Sink', 38, -25, 0, 180)
    b.put('Piano', 5, 20, 0, -20), b.put('SeatRow', -6, 10, 0, 90), b.put('Toys', 5, 9), b.put('Lockers', 33, 25.4), b.put('Lockers', 40, 25.4), b.put('Bench', 34, 16), b.put('Desk', 43, 11, 0, -90)
    b.loot('Wardrobe', -47, 14, 0, 90), b.loot('Toolbox', -26, -9, 0, 20), b.loot('Crate', 26, -8, 0, 0), b.loot('Safe', -8, 25, 0, 0), b.loot('Corpse', 0, 13, 0, 60), b.loot('MedCabinet', 27.2, 18, 0, 90), b.loot('Corpse', -12, 0, 0, 100), b.put('Pram', 12, 1.4, 0, 30), None
    for x, l in ((-26, 1), (0, 0), (26, 1)):
        b.lamp(x, 0, 10, l)
    p = b.part('B')
    b.flat(-50, -4, 50, 4, 11, 0)
    for i, (x, q, skin, roof) in enumerate(HS):
        y0, y1 = (4, 27) if q > 0 else (-27, -4)
        b.gable(x - 11.5, y0, x + 11.5, y1, 11, 12, 'y', roof, 1.4, skin=skin)
        with p.at(x, (y1 if q > 0 else y0) + q * .1, 14.4, tilt=90 if q < 0 else -90):    # round window with a picture
            p.lathe('Rust:white', [(2.6, 0), (2.6, .3), (2, .3), (2, .1)], 16), p.lathe(('Rust:yellow', 'Rust:teal', 'Rust:white', 'Rust:wine', 'Rust:exit')[i], [(2, .15), (0, .15)], 16)
    p.box('Wood:old', -47.6, 14, 9.9, -26.4, 26, 11, '', True), b.rail((-47.6, 14.1, 11), (-34, 14.1, 11)), b.flight(-32, 5.6, 0, 3.4, 0, 11, 9, 'Wood:brown')
    b.loot('AmmoBox', -40, 20, 11, 20), b.loot('Crate', -36, 24, 11, 0)
    for k, (x, c) in enumerate(((-7, 'Rust:wine'), (-4.4, 'Rust:yellow'), (4.4, 'Rust:exit'), (7, 'Rust:teal'))):     # porch of building blocks
        for j in range(4):
            p.box(('Rust:wine', 'Rust:yellow', 'Rust:exit', 'Rust:teal')[(k + j) % 4], x - 1.2 + .15 * (j % 2), -9.4, -.6 + 2.7 * j, x + 1.2 + .15 * (j % 2), -7, 2.1 + 2.7 * j, '', True)
    p.box('Rust:white', -9, -10, 10.2, 9, -4, 11.3, '', True), b.keep.append((-9, -11, 9, -4))
    b.sign('x', -10, -1, 0, 11.3, 'RAINBOW NURSERY', 18, 1.8, 'Rust:yellow', 'Rust:wine')
    return b


def Planetarium():
    """planetarium: round hall under a star dome with the projector in the middle, planets on rods, walk round the dome outside"""
    b = Arch('Planetarium', 86, 'Rust:steel', 'plain', 'Concrete', 'Stucco:blue')
    p, R = b.p, 26
    b.ground(-21, -40, 21, -16, 'Tiles:grey', 'Concrete'), b.disc(0, 0, R, 0, 'Tiles:grey', foot=True, th=1.2)
    b.drum(0, 0, R, -.6, .6, 'Concrete', 'Concrete')
    b.drum(0, 0, R, 0, 15, 'Stucco:white', 'Stucco:blue', gaps=(17, 18, 0, 6, 11), wins=(2, 3, 8, 9))
    b.wall('x', -39.5, -21, 21, 0, 15, [('glass', -14, 9, 1, 12), ('dbl', 0, 8), ('glass', 14, 9, 1, 12)], -1), b.wall('y', -20.5, -40, -15.6, 0, 15, [('door', -30)], -1), b.wall('y', 20.5, -40, -15.6, 0, 15, [('door', -30)], 1)
    b.counter(-15, -33, -8, -31.4), b.put('SeatRow', 14, -36, 0, 180), b.put('GlassCase', 10, -29), b.put('GlassCase', 15, -26), b.loot('Safe', -18, -23, 0, 90), b.loot('Corpse', 6, -34, 0, 30), b.loot('Wardrobe', -18.6, -35, 0, 90), b.loot('Toolbox', 18, -20, 0, -90)
    # projector: two balls of lenses on a frame, and rows of seats
    p.lathe('Rust:dark', [(4, 0), (4, 1), (2, 1.4), (1.2, 4), (1.2, 5)], 14), p.solid(-3.4, -3.4, 0, 3.4, 3.4, 5)
    for x in (-2.6, 2.6):
        with p.at(x, 0, 7):
            p.lathe('Rust:dark', [(2 * math.cos(a), 2 * math.sin(a)) for a in np.linspace(-1.57, 1.57, 9)], 12)
            for i in range(10):
                t, u = TAU * i / 10, .6 * (-1) ** i
                p.box('Glow', 2 * math.cos(t) * math.cos(u) - .16, 2 * math.sin(t) * math.cos(u) - .16, 2 * math.sin(u) - .16, 2 * math.cos(t) * math.cos(u) + .16, 2 * math.sin(t) * math.cos(u) + .16, 2 * math.sin(u) + .16)
    p.box('Rust:steel', -2.6, -.5, 6.4, 2.6, .5, 7.6), p.solid(-4.6, -2, 5, 4.6, 2, 9)
    for r, n in ((10, 8), (15.4, 12)):
        for i in range(n):
            t = 360 * (i + .5) / n
            if min(abs((t - q + 180) % 360 - 180) for q in (270, 7, 97, 172)) > 13:
                b.put('SeatRow', r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), 0, t - 90)
    b.loot('Safe', 0, 5.4, 0, 0), b.loot('Corpse', -6, -6, 0, 40), b.loot('AmmoBox', 5, 7, 0, 60), b.loot('Crate', 19, 12, 0, 30), None, b.loot('Toolbox', -19, 13, 0, 40)
    for r, a, z, k, m in ((13, 40, 17, 1.8, 'Rust:rust'), (12, 120, 21, 1.2, 'Stucco:blue'), (15, 200, 18, 2.4, 'Rust:yellow'), (9, 300, 22, 1, 'Rust:wine')):     # planets
        with p.at(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z):
            p.lathe(m, [(k * math.cos(q), k * math.sin(q)) for q in np.linspace(-1.57, 1.57, 9)], 14), p.tube('Rust:dark', [(0, 0, k), (0, 0, 7)], .07, 4)
            p.lathe('Rust:cream', [(k * 1.4, -.1), (k * 2, -.1), (k * 2, .1), (k * 1.4, .1)], 18) if k > 2 else None
    for x, y, l in ((-10, -30, 1), (10, -30, 0)):
        b.lamp(x, y, 14, l)
    p = b.part('B')
    b.disc(0, 0, R, 16, 'Felt', 'Stucco:blue', hole=19), b.p.box('Felt', -21, -40, 14.9, 21, -14, 16, '', True)
    e = b.fire(21, -17, 16, 1)
    n = 24
    P = [((R - .3) * math.cos(TAU * i / n), (R - .3) * math.sin(TAU * i / n)) for i in range(n + 1)]
    for i in range(n):
        if P[i][1] > -15.9 or P[i + 1][1] > -15.9:
            (x0, y0), (x1, y1) = P[i], P[i + 1]
            for h in (1.2, 2.2, 3.2):
                p.tube('Rust:dark', [(x0, y0, 16 + h), (x1, y1, 16 + h)], .09, 4, False)
            p.tube('Rust:dark', [(x0, y0, 16), (x0, y0, 19.2)], .12, 4)
            for j in range(4):
                u, v = x0 + (x1 - x0) * (j + .5) / 4, y0 + (y1 - y0) * (j + .5) / 4
                p.solid(u - .8, v - .8, 16, u + .8, v + .8, 19.2)
    b.rail((-20.8, -39.8, 16), (20.8, -39.8, 16)), b.rail((-20.8, -39.8, 16), (-20.8, -16, 16)), b.rail((20.8, e + 2.2, 16), (20.8, -16, 16)) if e + 2.2 < -16 else None, b.rail((20.8, -39.8, 16), (20.8, e - 2.2, 16)) if e - 2.2 > -39.6 else None
    b.loot('AmmoBox', 0, 22.4, 16, 0), b.loot('Crate', -15, -34, 16, 20)
    b.dome(0, 0, 19, 16, .95, 'Rust:teal', 'Stucco:blue', gone=lambda i, j: i in (20, 21) and j in (3, 4, 5))
    for k in range(70):                                      # stars
        a, t = b.rng.uniform(.1, 1.35), b.rng.uniform(0, TAU)
        r, s_ = 18, b.rng.uniform(.12, .3)
        x, y, z = r * math.cos(a) * math.cos(t), r * math.cos(a) * math.sin(t), 16 + r * .95 * math.sin(a)
        p.box('Glow' if k % 5 == 0 else 'Rust:white', x - s_, y - s_, z - s_, x + s_, y + s_, z + s_)
    p.tube('Rust:yellow', [(21.5 * math.cos(TAU * i / 32), 21.5 * math.sin(TAU * i / 32) * .9, 27 + 7 * math.sin(TAU * i / 32)) for i in range(33)], .45, 6, False)      # ring like Saturn's
    for a in (0, 180):
        t = math.radians(a)
        p.tube('Rust:steel', [(21.5 * math.cos(t), 0, 27), (15 * math.cos(t), 0, 26.4)], .25, 5)
    b.sign('x', -40, -1, 0, 12.6, 'PLANETARIUM', 24, 2.6, 'Stucco:blue', 'Rust:yellow')
    return b


def MusicSchool():
    """music school: front like a keyboard, practice rooms, concert hall with a grand piano under a round roof"""
    b = Arch('MusicSchool', 87, 'Rust:dark', 'plain', 'Stucco:white', 'Stucco:rose')
    X = 27
    b.ground(-X, -22, X, 0, 'Parquet', 'Concrete'), b.ground(-X, 0, X, 24, 'Parquet', 'Concrete')
    b.shell(-X, -22, X, 0, 0, 12, [('dbl', -14, 7)] + [('win', x, 5) for x in (2, 12, 21)], [('dbl', -10, 6), ('dbl', 12, 6)], [('win', -14)], [('win', -14), ('door', -5)])
    b.wall('x', -10, -6, X - 1, 0, 12, [('door', 1), ('door', 11), ('door', 21)]), b.wall('y', -6, -21, -10.4, 0, 12), b.wall('y', 6.6, -21, -10.4, 0, 12), b.wall('y', 16.6, -21, -10.4, 0, 12, [('door', -13)])
    b.put('Piano', -2.6, -17, 0, 90), b.put('Desk', 12, -17, 0, 180), b.put('Chair', 20, -15), b.put('Bookcase', 25.4, -17, 0, -90), b.put('PlantPot', -25, -20), None
    b.loot('Wardrobe', 3.6, -20.4, 0, 180), b.loot('Toolbox', 14.6, -12, 0, 0), b.loot('Corpse', -8, -8, 0, 30)
    h = b.ustair(-21.6, -13.4, 0, 4, 0, 12, 7.6, 4)
    for x, y, l in ((-12, -10, 1), (0, -16, 0), (12, -16, 1), (10, -5, 1)):
        b.lamp(x, y, 11, l)
    # concert hall
    p = b.part('H')
    b.wall('y', -X + .5, 0, 24, 0, 14, [('win', 6, 6, 3, 11), ('door', 15)], -1), b.wall('y', X - .5, 0, 24, 0, 14, [('door', 8), ('win', 17, 6, 3, 11)], 1), b.wall('x', 23.5, -X, X, 0, 14, [('win', -17, 6, 3, 11), ('win', 17, 6, 3, 11)], 1)
    p.box('Wood:brown', -9, 14, 0, 9, 23, 2.4, 'z', True), b.flight(0, 10.6, 0, 6, 0, 2.4, 3.4, 'Wood:brown', '')
    b.put('Piano', -3.6, 18.6, 2.4, 30), b.put('Chair', 4, 18, 2.4, 20), b.put('Chair', 6.4, 20, 2.4, -30), b.loot('Safe', 7, 22, 2.4)
    for i, x in enumerate((-19, -11, 11)):
        for y in (6, 10):
            b.put('SeatRow', x, y, 0, 180 + (1 if x < 0 else -1) * 10)
    b.loot('Corpse', -14, 16, 0, 70), b.loot('Crate', 24, 21, 0, 0), b.loot('AmmoBox', -24, 21, 0, 90), b.chandelier(0, 9, 24, 4, 6, True)
    for i in range(9):                                       # organ pipes behind the stage
        p.tube('Rust:zinc', [(-6.4 + 1.6 * i, 22.4, 2.4), (-6.4 + 1.6 * i, 22.4, 12 + 5 * math.cos((i - 4) * .4))], .6, 8)
    p.solid(-7, 21.8, 2.4, 7, 23, 14)
    b.barrel(-X, 0, X, 24, 14, 12, 'Rust:dark', 'Wood:old', 12, 'Stucco:white')
    p = b.part('B')
    b.slab(-X, -22, X, 0, 12, 'Parquet', holes=[h])
    b.shell(-X, -22, X, 0, 12, 12, [('win', x, 5) for x in (-20, -10, 1, 12, 21)], [('hole', -8, 8, 2, 8), ('hole', 8, 8, 2, 8)], [('win', -6)], [('win', -14)])
    b.wall('x', -10, -6, X - 1, 12, 12, [('gap', 1, 5), ('door', 14)]), b.wall('y', -6, -21, -10.4, 12, 12), b.wall('y', 8, -21, -10.4, 12, 12, [('door', -13)])
    b.put('Desk', 20, -16, 12, 180), b.put('Files', 25.6, -16, 12, -90), b.put('Sofa', 1, -20, 12, 180), b.put('Bookcase', 20, -1.6, 12), b.loot('Safe', 10, -20, 12, 180), b.loot('MedCabinet', 26, -5, 12, -90), b.loot('Toolbox', -13, -20, 12, 0), b.loot('Corpse', 4, -5, 12, 90)
    for x, y, l in ((0, -16, 1), (16, -16, 0), (4, -5, 1)):
        b.lamp(x, y, 23, l)
    b.flat(-X, -22, X, 0, 24, 2)
    # keyboard over the whole front
    for i in range(27):
        x = -X + 2 * i
        p.box('Rust:white', x + .06, -22.8, 11, x + 1.94, -21.9, 13.6, '')
        if i % 7 in (0, 1, 3, 4, 5):
            p.box('Rust:dark', x + 1.4, -23.3, 11.9, x + 2.6, -21.9, 13.7, '')
    with p.at(-1, -23, 25.4):                                # treble clef in steel
        p.tube('Rust:wine', [(1.6 * math.sin(t * 1.0) * (1 - .1 * t) + .2, 0, 2.4 + t * 1.0) for t in np.linspace(0, 7.2, 24)], .3, 6), None
    b.sign('x', -22, -1, 12, 13.8, 'MUSIC SCHOOL', 20, 2, 'Rust:dark', 'Rust:cream')
    return b


def ScienceHouse():
    """physics, chemistry and biology: laboratories behind a glass front, winter garden, star tower with the telescope on the roof"""
    b = Arch('ScienceHouse', 88, 'Rust:steel', 'plain', 'Tiles:grey', 'Tiles:mint')
    X, Y = 32, 15
    b.ground(-X, -Y, X, Y, 'Tiles:grey', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 12, [('shop', -24, 12), ('shop', -10, 12), ('dbl', 1, 7), ('shop', 12, 12), ('shop', 25, 11)], [('win', -24, 6), ('door', -10), ('win', 8, 6), ('door', 24)], [('door', -2)], [('door', 9), ('win', -6)])
    b.wall('x', 1, -31, -4, 0, 12, [('door', -27), ('door', -8)]), b.wall('x', 1, 6, 31, 0, 12, [('door', 10), ('door', 28)]), b.wall('y', -4, -14, 1, 0, 12, [('gap', -9, 6)]), b.wall('y', 6, -14, 1, 0, 12, [('door', -9)]), b.wall('y', -17, 1.4, 14, 0, 12, [('door', 5)]), b.wall('y', 17, 1.4, 14, 0, 12)
    klass(b, -31, -5, -7, 0, True), klass(b, 7, 31, -7, 0, True, -1)
    h = b.ustair(1, 1.6, 0, 4.2, 0, 12, 8, 4)
    b.put('OpTable', -24, 8), b.put('MedShelf', -22, 13.6), b.put('LabTable', -10.6, 7), b.put('BarrelRad', 19.6, 12.6), b.put('BarrelRad', 22, 13.4), b.put('Files', 20, 3, 0, 180), b.loot('MedCabinet', -30.8, 7, 0, 90), b.loot('Safe', 13, 13, 0), b.loot('Toolbox', -14, 12, 0, 20), b.loot('Corpse', 24, 6, 0, 70)
    for x, y, l in ((-18, -7, 1), (18, -7, 1), (-24, 7, 0), (12, 6, 0), (24, 7, 1)):
        b.lamp(x, y, 11, l)
    p = b.part('B')
    b.slab(-X, -Y, X, Y, 12, 'Tiles:grey', holes=[h])
    b.shell(-X, -Y, X, Y, 12, 12, [('shop', x, 12) for x in (-24, -8, 8, 24)], [('win', x, 6) for x in (-24, -10, 12, 24)], [('win', -4)], [('win', -4)])
    b.wall('x', 1, -31, -4, 12, 12, [('door', -28.4), ('gap', -8, 5)]), b.wall('x', 1, 6, 31, 12, 12, [('gap', 10, 5), ('door', 26)]), b.wall('y', 1, -14, .6, 12, 12, [('gap', -4, 6)]), b.wall('y', -16, 1.4, 14, 12, 12), b.wall('y', 18, 1.4, 14, 12, 12, [('door', 8)])
    klass(b, -31, 0, -7, 12, True), klass(b, 2, 31, -7, 12, True, -1), b.ustair(1, 1.6, 0, 4.2, 12, 24, 8, 4)
    b.put('GlassCase', -10, 12, 12), b.put('GlassCase', -24, 12.6, 12), b.put('Bookcase', 24, 14, 12), b.loot('Safe', 30, 12, 12, -90), b.loot('Wardrobe', -30.6, 6, 12, 90), b.loot('Corpse', 12, 9, 12, 20), b.loot('MedCabinet', -14, 1.8, 12, 180), b.loot('AmmoBox', -2, -11, 12, 0)
    for x, y, l in ((-16, -7, 1), (16, -7, 0), (-22, 8, 1), (12, 8, 0)):
        b.lamp(x, y, 23, l)
    p = b.part('C')
    b.flat(-X, -Y, X, Y, 24, 2.4, holes=[h])
    b.wall('y', h[0] - .5, 1, 14.8, 24, 10, (), -1), b.wall('y', h[1] + .5, 1, 14.8, 24, 10, (), 1), b.wall('x', 14.4, h[0], h[1], 24, 10, (), 1), b.wall('x', .6, h[0], h[1], 24, 10, [('door', 3.4, 4.2, 0, 8)], -1), p.box('Concrete', h[0] - 1.4, -.4, 33, h[1] + 1.4, 15.4, 34.2, '', True)
    cx, cy, R = 20, -2, 9                                    # star tower: a round house with a slit in the dome
    b.drum(cx, cy, R, 24, 7, 'Rust:white', 'Stucco:blue', 20, gaps=(8, 9), top=6.9), b.dome(cx, cy, R, 31, 1, 'Rust:zinc', 'Rust:dark', 20, 6, lambda i, j: i in (12, 13) and j < 5)
    with p.at(cx + 1, cy + 1, 24.4, 0):
        p.lathe('Rust:dark', [(1.8, 0), (1.4, 1), (.7, 1.2), (.7, 5)], 10), p.solid(-1.2, -1.2, 0, 1.2, 1.2, 6)
        p.tube('Rust:cream', [(2.2, 3, 4), (-3.4, -4.4, 9)], 1, 10), p.tube('Rust:dark', [(-3.4, -4.4, 9), (-4, -5.2, 9.5)], 1.15, 10)
    b.loot('Safe', 24.6, 2.4, 24.4, -45), b.loot('Toolbox', 17, 3, 24.4, 20), b.loot('Crate', -22, 8, 24, 10), b.put('ACUnit', -12, 6, 24.4)
    # winter garden on the west side
    p = b.part('W')
    b.ground(-X - 16, -13, -X, 13, 'Ground', 'Concrete')
    for y in (-13, 13):
        for x in range(4):
            if not (y < 0 and x == 1):
                p.poly('Glass', [(-48 + 4 * x, y, 1.6), (-44 + 4 * x, y, 1.6), (-44 + 4 * x, y, 11), (-48 + 4 * x, y, 11)], (0, y, 0)), p.poly('Glass', [(-48 + 4 * x, y, 1.6), (-44 + 4 * x, y, 1.6), (-44 + 4 * x, y, 11), (-48 + 4 * x, y, 11)], (0, -y, 0)), p.box('Stone', -48 + 4 * x, y - .4, -.6, -44 + 4 * x, y + .4, 1.6, '', False), p.solid(-48 + 4 * x, y - .3, 0, -44 + 4 * x, y + .3, 11)
            p.box('Rust:white', -48.2 + 4 * x, y - .2, 0, -47.8 + 4 * x, y + .2, 11)
    for i in range(6):
        y0, y1 = -13 + 26 * i / 6, -13 + 26 * (i + 1) / 6
        if i != 3:
            for g in (-1, 1):
                p.poly('Glass', [(-48, y0, 1.6), (-48, y1, 1.6), (-48, y1, 11), (-48, y0, 11)], (g, 0, 0))
            p.box('Stone', -48.4, y0, -.6, -47.6, y1, 1.6, ''), p.solid(-48.3, y0, 0, -47.7, y1, 11)
        p.box('Rust:white', -48.2, y0 - .2, 0, -47.8, y0 + .2, 11), beam(p, 'Rust:white', (-48, y0, 11), (-32, y0, 15), .22)
        for g in (-1, 1):
            p.poly('Glass', [(-48, y0, 11), (-32, y0, 15), (-32, y1, 15), (-48, y1, 11)], (-4 * g, 0, 16 * g)) if i not in (1, 4) else None
    p.solid(-48, -13, 11.4, -32, 13, 13)
    b.put('GardenBed', -40, -6), b.put('GardenBed', -40, 6), b.put('PlantPot', -34, 10), b.put('PlantPot', -46, -10.6), b.put('Shrub', -45, 9), b.loot('Crate', -34, -11, 0, 0), b.loot('Corpse', -36, 1.6, 0, 100)
    b.sign('x', -Y, -1, 1, 10.8, 'SCIENCE HOUSE', 20, 2, 'Rust:teal', 'Rust:white')
    return b


def Grandstand():
    """roofed stand of the stadium: seven rows, players' tunnel, changing rooms underneath, speaker's box"""
    b = Arch('Grandstand', 89, 'Rust:white', 'plain', 'Concrete', 'Tiles:mint')
    p, X = b.p, 58
    b.ground(-X, 0, X, 14, 'Concrete', 'Concrete'), b.ground(-5, -12, 5, 0, 'Concrete', 'Concrete')
    b.wall('x', 13.5, -X, X, 0, 11.4, [('win', -48, 5, 4, 7), ('door', -36), ('win', -22, 5, 4, 7), ('gap', 0, 8), ('win', 22, 5, 4, 7), ('door', 36), ('win', 48, 5, 4, 7)], 1), b.wall('x', .4, -X, -5, 0, 7.6, ()), b.wall('x', .4, 5, X, 0, 7.6, ())
    for x in (-X + .5, X - .5):
        b.wall('y', x, 0, 14, 0, 8.4, [('door', 8)], 1 if x > 0 else -1)
    for x in (-5, 5):
        b.wall('y', x, -12, 0, 0, 3.4, ()), b.wall('y', x, 0, 13, 0, 8.4, [('door', 8)])
    for x in (-42, -28, 28, 42):
        b.wall('y', x, 1, 13, 0, 8.4, [('door', 6)])
    p.box('Concrete', -X, 0, 8.4, X, 14, 9.4, '', True)
    for q in (-1, 1):                                        # rows
        x0, x1 = sorted((q * 5, q * X))
        for i in range(4):
            p.box('Concrete', x0, -12 + 3 * i, -.6, x1, -9 + 3 * i, 3 + 1.6 * i, 'zY', True)
            for k in range(6):
                a = x0 + (x1 - x0) * k / 6
                p.box(('Rust:teal', 'Rust:wine', 'Rust:yellow')[(k + i) % 3], a + 1.4, -10.6 + 3 * i, 3 + 1.6 * i, a + (x1 - x0) / 6 - 1.4, -9.4 + 3 * i, 4.1 + 1.6 * i) if (k * 3 + i * 5 + q) % 7 else None
        b.flight(q * 30, -16, 0, 6, -.5, 3, 4, 'Concrete', ''), b.flight(q * 54, -16, 0, 6, -.5, 3, 4, 'Concrete', '')
    for i in range(4, 7):
        p.box('Concrete', -X, -12 + 3 * i, 9.4, X, -9 + 3 * i if i < 6 else 14, 3 + 1.6 * i, 'zYyxX', True) if i > 4 else None
        for k in range(12):
            a = -X + 2 * X * k / 12
            p.box(('Rust:teal', 'Rust:wine', 'Rust:yellow')[(k + i) % 3], a + 1.4, -10.6 + 3 * i, 3 + 1.6 * i, a + 2 * X / 12 - 1.4, -9.4 + 3 * i, 4.1 + 1.6 * i) if (k * 3 + i * 5) % 7 and not (i == 6 and 4 <= k <= 7) else None
    b.rail((-5, -12, 3), (-5, 0, 3)), b.rail((5, -12, 3), (5, 0, 3)), b.rail((-5, -.1, 9.4), (5, -.1, 9.4)), b.rail((-X, 13.8, 12.6), (-14, 13.8, 12.6)), b.rail((14, 13.8, 12.6), (X, 13.8, 12.6))
    for q in (-1, 1):
        b.rail((q * (X - .2), 0, 9.4), (q * (X - .2), 6, 12.6)), b.rail((q * (X - .2), 6, 12.6), (q * (X - .2), 13.8, 12.6))
    for x, y, l in ((-50, 7, 1), (-35, 7, 0), (-16, 7, 1), (16, 7, 0), (35, 7, 1), (50, 7, 0)):
        b.lamp(x, y, 8, l, 2, .3)
    for x in (-53, -24, -12, 12, 24, 53):
        b.put('Lockers', x, 2, 0, 180)
    b.put('Bench', -16, 7), b.put('Bench', 16, 7), b.put('Bench', 50, 8), b.put('OpTable', 34, 6), b.put('Desk', -33, 9, 0, 0), b.loot('Wardrobe', -8, 11.6, 0, 0), b.loot('MedCabinet', 31, 1.4, 0, 180), b.loot('Toolbox', 50, 4, 0, 20), b.loot('Crate', -52, 11, 0, 0), b.loot('Safe', -30, 11.6, 0, 0), b.loot('Corpse', 0, 3, 0, 80), b.loot('Corpse', 18, 4, 0, 10)
    b.loot('AmmoBox', -44, 9.6, 12.6, 0), b.loot('Corpse', 26, -4.4, 7.8, 5)
    p = b.part('B')
    b.wall('x', 5.6, -14, 14, 11, 13, [('hole', -8, 9, 5, 9), ('door', 0, 4, 1.6, 9), ('hole', 8, 9, 5, 9)], -1, 'Rust:white'), b.wall('y', -13.5, 5.6, 14, 11, 13, (), -1, 'Rust:white'), b.wall('y', 13.5, 5.6, 14, 11, 13, (), 1, 'Rust:white'), b.wall('x', 13.5, -14, 14, 11, 13, [('win', -7, 6, 4, 9), ('win', 7, 6, 4, 9)], 1, 'Rust:white')
    b.put('Table', -8, 8.6, 12.6), b.put('Chair', 6, 8, 12.6, 180), b.loot('Safe', 11, 12, 12.6), b.loot('Toolbox', -11.6, 12, 12.6, 90)
    p.box('Rust:zinc', -X - 1, -13, 25, X + 1, 15, 26, '', True)
    for i in range(9):                                       # cantilevers
        x = -X + 1 + (2 * X - 2) * i / 8
        p.box('Rust:teal', x - .5, 14, -.6, x + .5, 15.2, 30, '', True), beam(p, 'Rust:teal', (x, 14.6, 29.6), (x, -12, 26.4), .5), beam(p, 'Rust:teal', (x, 14.6, 18), (x, 4, 25), .4)
    b.keep.append((-X, -18, X, 0)), b.keep.append((-X, 14, X, 17))
    b.sign('x', -13, -1, 0, 25.6, 'RED STAR STADIUM', 30, 2.6, 'Rust:wine', 'Rust:cream')
    return b


def GhostTrain():
    """ghost train: skull front, a rail that winds through dark rooms, coffins, spider, and the workshop behind the scenes"""
    b = Arch('GhostTrain', 90, 'Wood:old', 'plain', 'Panel:red', 'Rust:dark')
    p, X, Y = b.p, 23, 18
    b.ground(-X, -Y, X, Y, 'Wood:old', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 13, [('gap', -15, 7), ('gap', 15, 7)], [('door', 12)], [('door', 13)], [('door', -1)])
    I = dict(skin='Rust:dark', inn='Rust:dark')
    b.wall('y', -9, -17, 7, 0, 13, (), **I), b.wall('x', 7.4, -22, -14, 0, 13, (), **I), b.wall('x', 7.4, -9, 22, 0, 13, [('door', 18)], **I), b.wall('y', 0, -10, 7, 0, 13, (), **I), b.wall('y', 9, -17, 0, 0, 13, (), **I), b.wall('x', -11, -9, 0, 0, 13, (), **I)
    R = [(-15, -18), (-15, 1), (-11.6, 10), (0, 12.6), (8, 12.6)]
    path = [(-15, -21), (-15, -6), (-14, 5), (-11.5, 10.6), (-5, 12.6), (6, 12.6)]
    path2 = [(15, -21), (15, -6), (13, 2.4), (4.6, 3), (4.6, -6), (4, -13.4), (-4, -14)]
    for P in (path, path2):
        for q in (-.9, .9):
            Q = []
            for i, (x, y) in enumerate(P):
                a, c = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
                d = math.hypot(c[0] - a[0], c[1] - a[1])
                Q.append((x - (c[1] - a[1]) / d * q, y + (c[0] - a[0]) / d * q, .16))
            p.tube('Rust:zinc', Q, .13, 4, False)
    for x, y, r in ((-15, -12, 0), (15, -9, 0), (4.6, -3, 0)):       # cars like bats
        with p.at(x, y, .3, r):
            p.box('Rust:wine', -1.8, -2.4, .3, 1.8, 2.4, 1, '', True), p.box('Rust:wine', -1.8, 1.6, 1, 1.8, 2.4, 4.4, '', True), p.box('Rust:dark', -1.8, -2.4, 1, -1.5, 1.6, 2.4), p.box('Rust:dark', 1.5, -2.4, 1, 1.8, 1.6, 2.4), p.poly('Rust:yellow', [(-1.8, 1.5, 4.4), (1.8, 1.5, 4.4), (0, 1.5, 6)], (0, -1, 0)), p.poly('Rust:yellow', [(-1.8, 1.5, 4.4), (1.8, 1.5, 4.4), (0, 1.5, 6)], (0, 1, 0))
    for x, y, r in ((-20, -3, 90), (20.4, -13, -90), (-4.6, 4.4, 0)):    # coffins that stand open
        with p.at(x, y, 0, r):
            p.box('Wood:brown', -1.8, .4, 0, 1.8, 1.4, 7.4, '', True), p.box('Rust:wine', -1.5, .3, .4, 1.5, .5, 7), p.box('Rust:cream', -.5, -.1, 5.2, .5, .5, 6.4), p.box('Rust:cream', -.7, 0, 2.6, .7, .4, 5), p.box('Glow', -.34, -.16, 5.8, -.12, -.1, 6), p.box('Glow', .12, -.16, 5.8, .34, -.1, 6)
    with p.at(-16, 12, 10.6):                                # spider under the ceiling
        p.lathe('Rust:dark', [(1.6 * math.cos(a), 1.2 * math.sin(a)) for a in np.linspace(-1.57, 1.57, 7)], 10), p.box('Glow', -.7, -1.6, -.2, -.3, -1.4, .2), p.box('Glow', .3, -1.6, -.2, .7, -1.4, .2)
        for i in range(8):
            t = TAU * (i + .5) / 8
            p.tube('Rust:dark', [(1.2 * math.cos(t), 1.2 * math.sin(t), 0), (3 * math.cos(t), 3 * math.sin(t), 1.6), (4.4 * math.cos(t), 4.4 * math.sin(t), -1.4)], .16, 4)
    for x, y in ((13, 5), (3, -8.6), (-12.6, -2)):           # ghosts of bed linen
        with p.at(x, y, 6.4):
            p.lathe('Rust:white', [(0, 3), (.8, 2.7), (1.1, 1.8), (1.2, 0), (1.7, -2.4)], 9), p.box('Rust:dark', -.5, -1.2, 1.6, -.15, -1, 2.2), p.box('Rust:dark', .15, -1.2, 1.6, .5, -1, 2.2)
    b.put('WorkBench', 1, 16.2), b.put('Drums', 20.6, 15.6), b.loot('Toolbox', 5, 9, 0, 0), b.loot('Safe', -20.6, 16, 0, 0), b.loot('Corpse', -18.6, 2, 0, 0), b.loot('Crate', 20.8, -3, 0, -90), b.loot('Corpse', 5, -14.6, 0, 80), b.loot('AmmoBox', -7.4, -14.6, 0, 0), b.loot('Wardrobe', -7.4, -7, 0, 90)
    for x, y, l in ((-15, 0, 0), (14, -3, 1), (4.6, -10, 0), (8, 13, 1), (-6, -6, 1)):
        b.lamp(x, y, 12, l)
    p = b.part('B')
    e = b.fire(-X, 8, 13, -1)
    b.flat(-X, -Y, X, Y, 13, 1.6, gaps=[('W', e, 4)], skin='Panel:red'), b.loot('Crate', 10, 8, 13, 20), b.loot('Corpse', -12, 10, 13, 50)
    p.box('Rust:dark', -X - 1, -Y - .6, 13, X + 1, -Y + .4, 21, '', True)       # painted front with towers and the skull
    for q in (-1, 1):
        for i in range(5):
            p.box('Rust:dark', *sorted((q * (X + 1 - 4 * i), q * (X - 1.4 - 4 * i)))[:1], -Y - .6, 21, sorted((q * (X + 1 - 4 * i), q * (X - 1.4 - 4 * i)))[1], -Y + .4, 23)
        p.box('Rust:wine', q * 23 - 2.6, -Y - 3, -.6, q * 23 + 2.6, -Y, 25, '', True), p.poly('Rust:yellow', [(q * 23 - 3, -Y - 3.4, 25), (q * 23 + 3, -Y - 3.4, 25), (q * 23, -Y - 1.5, 33)], (0, -8, 2)), p.poly('Rust:yellow', [(q * 23 - 3, -Y + .4, 25), (q * 23 + 3, -Y + .4, 25), (q * 23, -Y - 1.5, 33)], (0, 8, 2)), p.poly('Rust:yellow', [(q * 23 - 3, -Y - 3.4, 25), (q * 23 - 3, -Y + .4, 25), (q * 23, -Y - 1.5, 33)], (-8, 0, 3)), p.poly('Rust:yellow', [(q * 23 + 3, -Y - 3.4, 25), (q * 23 + 3, -Y + .4, 25), (q * 23, -Y - 1.5, 33)], (8, 0, 3))
    with p.at(0, -Y - .6, 0):
        with p.at(0, 0, 15, tilt=90, k=1):
            p.lathe('Rust:cream', [(8.4, -.4), (8.4, .9), (7, 1.8), (0, 2.4)], 20)
        p.box('Rust:cream', -5, -1.8, 3.4, 5, 0, 9, '', False), p.solid(-7, -2, 3.4, 7, 0, 23)
        for x in (-3.2, 3.2):
            with p.at(x, -2.2, 15.6, tilt=90):
                p.lathe('Rust:dark', [(2.2, 0), (2.2, .3), (0, .3)], 12), p.lathe('Glow', [(.8, .4), (0, .5)], 8)
        p.poly('Rust:dark', [(-1.1, -2.7, 10.6), (1.1, -2.7, 10.6), (0, -2.7, 13)], (0, -1, 0))
        for i in range(6):
            p.box('Rust:dark', -4.6 + 1.7 * i, -1.95, 4, -4.3 + 1.7 * i, -1.8, 8)
    b.sign('x', -Y - .6, -1, 14.8, 14.6, 'GHOST', 11, 3, 'Rust:wine', 'Rust:yellow'), b.sign('x', -Y - .6, -1, -14.8, 14.6, 'TRAIN', 11, 3, 'Rust:wine', 'Rust:yellow')
    b.keep.append((-X - 3, -Y - 5, X + 3, -Y))
    return b
