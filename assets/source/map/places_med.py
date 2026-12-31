"""Buildings of the City Hospital: every function draws one of a kind. Front to -y, see arch.py."""
import math
import numpy as np
from arch import Arch, TAU
from facade import frame, pane, corrugated
from block_north import text


def cross(p, x, y, z, w, mat='Rust:wine', d=.4):
    """red cross on a face that looks to -y"""
    p.box(mat, x - w / 6, y - d, z - w / 2, x + w / 6, y, z + w / 2), p.box(mat, x - w / 2, y - d, z - w / 6, x - w / 6, y, z + w / 6), p.box(mat, x + w / 6, y - d, z - w / 6, x + w / 2, y, z + w / 6)


def MainHospital():
    """two wide floors (emergency room with its own drive-in, X-ray, theatres) and a ward tower on top, two staircases go all the way up"""
    b = Arch('MainHospital', 51, 'Rust:white', 'plain', 'Stucco:white', 'Tiles:mint')
    p, X, Y = b.p, 56, 28
    b.ground(-X, -Y, X, Y, 'Tiles:grey', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 14, [('win', x, 10, 2.4, 10) for x in (-46, -31)] + [('glass', -14, 12, .2, 11.6), ('dbl', -3.6, 7), ('dbl', 3.6, 7), ('glass', 14, 12, .2, 11.6)] + [('win', x, 10, 2.4, 10) for x in (31, 46)], [('win', -44, 10), ('door', -18), ('dbl', 0, 7), ('win', 20, 10), ('gate', 44, 10, 0, 9, dict(up=6))], [('win', -14, 10), ('door', 0), ('win', 16, 10)], [('gate', -17, 13, 0, 11, dict(up=11)), ('win', 14, 10)])
    b.wall('y', -20, -27, -2.4, 0, 14, [('gap', -9, 7)]), b.wall('y', 20, -27, -2.4, 0, 14, [('gap', -9, 7)]), b.wall('x', -2, -55, 55, 0, 14, [('gap', -48, 6), ('gap', -28, 6), ('gap', 0, 12), ('gap', 27, 7), ('gap', 47, 7)])
    b.wall('y', -30.4, 2, 27, 0, 14, [('door', 20)]), b.wall('y', -5.6, 2, 27, 0, 14, [('gap', 21, 6)]), b.wall('y', 5.6, 2, 27, 0, 14, [('gap', 21, 6)]), b.wall('y', 28, 2, 27, 0, 14, [('gap', 12, 6)]), b.wall('x', 2, -30, -6, 0, 14, [('door', -18)]), b.wall('x', 2, 6, 55, 0, 14, [('door', 16), ('dbl', 42)])
    b.wall('y', -38, -27, -2.4, 0, 14, [('door', -8)])
    # lobby, X-ray, emergency room
    b.floor(-19.6, -27, 19.6, -2.4, 'Tiles:sand'), b.counter(-14, -10, -4, -8, mat='Rust:teal'), b.counter(4, -10, 14, -8, mat='Rust:teal'), b.put('SeatRow', -10, -18), b.put('SeatRow', 10, -18), b.put('PlantPot', -17.6, -25), b.put('PlantPot', 17.6, -25), b.put('Wheelchair', 1, -17, 0, 40), b.loot('Corpse', -8, -5.4, 0, 80)
    for x in (-12, 12):
        b.column(x, -14, 0, 13, .9, 'Tiles:mint', True)
    b.put('XRay', -47, -18, 0, 0), b.put('Screen', -41, -22, 0, 90), b.put('Desk', -29, -20, 0, 180), b.put('Files', -22, -24, 0, -90), b.loot('MedCabinet', -34, -3), b.loot('Toolbox', -52, -6, 0, 20), b.put('Gurney', -26, -12, 0, 70)
    for i in range(3):                                       # emergency bays with curtains
        b.put('Gurney', 25 + 9 * i, -23, 0, 180), b.put('Screen', 29.4 + 9 * i, -23, 0, 90), b.put('IVStand', 22 + 9 * i, -20)
    b.put('OpTable', 38, -10, 0, 90), b.loot('MedCabinet', 38, -2.8), b.loot('Corpse', 27, -14, 0, 30), b.put('Basin', 21, -15, 0, 90), b.put('Gurney', 48, -12, 0, 20)
    b.put('MedShelf', -10, 26.6), b.put('MedShelf', -24, 26.6), b.put('Lockers', -27, 3.4, 0, 180), b.loot('Wardrobe', -12, 3.4, 0, 180), b.loot('Safe', 9, 26), b.put('Desk', 17, 22, 0, 0), b.put('Files', 24, 26.6), b.put('Sofa', 25, 4, 0, 180), b.put('Pallets', 36, 20), b.loot('Crate', 50, 14, 0, 0), b.put('StoreRack', 33, 5, 0, 180), b.put('Bath', -47, 26, 0, 0), b.put('Toilet', -52, 26.4), b.put('Basin', -54.4, 9, 0, 90)
    A = lambda k, z, d, h=12: (b.ustair(0, 2, 0, 4.2, z, z + h, 8.6, 4), b.ustair(-35, 2, 0, 3.4, z, z + h, 8.6, 4))
    H = list(A(0, 0, 0, 14))
    for x, y, l in ((-10, -20, 1), (10, -20, 0), (-46, -12, 0), (-28, -12, 1), (30, -14, 1), (46, -14, 1), (0, 0, 1), (-18, 14, 0), (16, 14, 1), (42, 14, 0)):
        b.lamp(x, y, 13, l, 2.6, .5)
    p.box('Concrete', X, -26, 12, 76, -8, 13, '', True)      # drive-in for ambulances
    for y in (-24.6, -9.4):
        b.column(74, y, -.6, 12, .8, 'Concrete', True)
    b.sign('y', 76, 1, -17, 12, 'EMERGENCY', 17, 2.6, 'Rust:wine', 'Rust:white'), b.keep.append((X, -27, 78, -7))
    p.box('Concrete', -10, -37, 12, 10, -Y, 13, '', True), b.sign('x', -37, -1, 0, 12, 'CITY HOSPITAL', 20, 2.4, 'Rust:white', 'Rust:teal'), b.keep.append((-10, -38, 10, -Y))
    for x in (-8.6, 8.6):
        b.column(x, -35.6, -.6, 12, .6, 'Concrete', True)
    # ---- first floor: theatres, offices
    b.part('B')
    b.slab(-X, -Y, X, Y, 14, 'Tiles:grey', holes=H), b.shell(-X, -Y, X, Y, 14, 12, [('win', x, 10, 2.4, 9) for x in (-46, -31, -15, 0, 15, 31, 46)], [('win', x, 10, 2.4, 9) for x in (-44, -18, 18, 32, 46)], [('win', -14, 10), ('win', 16, 10)], [('win', -14, 10), ('win', 14, 10)])
    b.wall('x', -4, -55, 55, 14, 12, [('door', -44), ('dbl', -20), ('gap', 0, 7), ('dbl', 22), ('dbl', 44)]), b.wall('x', 1.6, -30, -6, 14, 12, [('door', -12)]), b.wall('x', 1.6, 6, 55, 14, 12, [('door', 14), ('gap', 36, 6)])
    for x, o in ((-34, ()), (-8, [('door', -20)]), (8, [('door', -20)]), (34, [('gap', -16, 6)])):
        b.wall('y', x, -27, -4.4, 14, 12, o)
    b.wall('y', -30.4, 2, 27, 14, 12, [('door', 21)]), b.wall('y', -5.6, 2, 27, 14, 12, [('door', 21)]), b.wall('y', 5.6, 2, 27, 14, 12, [('door', 21)]), b.wall('y', 26, 2, 27, 14, 12, [('door', 21)])
    for x in (-21, 21, 45):                                  # theatres
        b.put('OpTable', x, -16, 14, 90), b.put('IVStand', x + 4, -13, 14), b.put('MedShelf', x + 6, -26, 14, 180), b.lamp(x, -16, 25, x > 0, 2.6, 1.6)
    b.loot('MedCabinet', -12, -4.6, 14), b.loot('MedCabinet', 32, -4.6, 14), b.loot('MedCabinet', 38, -26.8, 14, 180), b.loot('Corpse', 14, -9, 14, 60), b.put('Desk', -45, -20, 14, 180), b.put('Files', -36, -18, 14, -90), b.loot('Safe', -53, -7, 14, 90), b.put('SeatRow', 0, -25, 14, 180), b.put('Bookcase', -20, 26.4, 14), b.put('Desk', -20, 14, 14), b.loot('Wardrobe', -28, 8, 14, 90), b.put('Lockers', 16, 26.4, 14), b.put('Lockers', 22, 26.4, 14), b.loot('Crate', 9, 10, 14, 90)
    b.row('WardBed', 32, 24, 8, 0, 3, 14), b.put('Gurney', 48, 6, 14, 80), b.loot('Toolbox', 53, 14, 14, -90), b.put('Bath', -47, 26, 14)
    A(1, 14, 0)
    for x, y, l in ((-45, -14, 0), (0, -14, 1), (0, -1, 1), (-40, 0, 0), (40, 10, 1), (-18, 14, 0), (14, 14, 0)):
        b.lamp(x, y, 25, l)
    # ---- terrace and first ward floor
    TX, TY = 42, 16
    def ward(z, doors, tag):
        f = b.part(tag)
        S = [('win', x, 8, 2.4, 9.4) for x in (-33, -20, -7, 7, 20, 33)]
        b.shell(-TX, -TY, TX, TY, z, 12, S if not doors else S[:2] + [('dbl', 0, 7)] + S[4:], [('win', -20, 8, 2.4, 9.4), ('win', 16, 8, 2.4, 9.4), ('win', 32, 8, 2.4, 9.4)], [('win', -9, 5)] if not doors else [('door', -1.4)], [('win', -9, 5)] if not doors else [('door', -1.4)])
        b.wall('x', -4, -41, 41, z, 12, [('dbl', -33, 6), ('dbl', -20, 6), ('gap', 0, 7), ('dbl', 20, 6), ('dbl', 33, 6)]), b.wall('x', 1.4, -30, -5.2, z, 12, [('door', -18)]), b.wall('x', 1.4, 5.2, 41, z, 12, [('door', 12), ('door', 34)])
        for x in (-26.5, -13, 13, 26.5):
            b.wall('y', x, -15, -4.4, z, 12, [('hole', -9, 5, 0, 7.4)] if x in (-26.5, 13) else ())
        b.wall('y', -30.4, 1.8, 15, z, 12), b.wall('y', -5.6, 1.8, 15, z, 12), b.wall('y', 5.6, 1.8, 15, z, 12), b.wall('y', 23, 1.8, 15, z, 12, [('hole', 8, 5, 0, 7.4)])
        A(2, z, 0), b.lamp(-20, -1.4, z + 11, True), b.lamp(20, -1.4, z + 11, False), b.lamp(0, -10, z + 11, True)
        return f
    ward(26, True, 'C')
    b.flat(-X, -Y, X, Y, 26, 2.6, holes=H), b.floor(-41, -15, 41, 1.6, 'Tiles:mint', 26), b.floor(-30, 1.6, -6, 15, 'Tiles:mint', 26), b.floor(6, 1.6, 41, 15, 'Tiles:mint', 26)
    f = ward(38, False, 'D')
    b.slab(-TX, -TY, TX, TY, 38, 'Tiles:grey', holes=H)
    for k in range(1, 4):
        b.again(f, 12 * k)
    kinds = ('WardBed', 'WardBed', 'Gurney', 'WardBed', 'Bed')
    for k in range(5):
        z = 26 + 12 * k
        for i, x in enumerate((-37, -29.6, -23, -16.4, -8, 8, 16.4, 23, 29.6, 37)):
            if (i * 3 + k) % 4:
                b.put(kinds[(i + k) % 5], x, -11.4, z, 180), b.put('IVStand', x + 2.6, -13, z) if (i + k) % 3 else None
        b.put('Desk', -18, 11, z), b.put('Files', -9, 14.4, z), b.put('MedShelf', 14, 14.6, z), b.put('Basin', 7, 9, z, 90), b.put('Toilet', 38, 14.4, z), b.put('Bath', 30, 14, z), b.put('Wheelchair', -12 + 4 * k, -1.2, z, 40 * k)
        b.loot(('MedCabinet', 'Safe', 'MedCabinet', 'Wardrobe', 'Safe')[k], -26, (14.6, 13.6, 14.6, 14, 13.6)[k], z), b.loot(('Corpse', 'MedCabinet', 'Crate', 'MedCabinet', 'Toolbox')[k], 20, (10, 14.6, 10, 14.6, 12)[k], z, 0), b.loot(('Wardrobe', 'Corpse', 'MedCabinet', 'Corpse', 'MedCabinet')[k], *((5.4, -14.6, z, 180) if k in (0, 2, 4) else (0, -9, z, 50)))
    b.part('E')
    b.flat(-TX, -TY, TX, TY, 86, 2.6, holes=H)
    for x, w in ((0, 4.65), (-35, 3.85)):                    # stair houses
        b.wall('y', x - w - .5, 1, 15.4, 86, 10, (), -1), b.wall('y', x + w + .5, 1, 15.4, 86, 10, (), 1), b.wall('x', 15, x - w, x + w, 86, 10, (), 1), b.wall('x', .6, x - w, x + w, 86, 10, [('door', x + w / 2, 4.2, 0, 8)], -1), b.p.box('Concrete', x - w - 1.4, -.4, 95, x + w + 1.4, 16, 96, '', True)
    b.loot('AmmoBox', 16, 6, 86, 20), b.loot('Crate', -16, -8, 86, 60), b.put('Sandbags', 20, -12, 86), b.put('Sandbags', -24, -12, 86), b.put('Mast', 34, 8, 86)
    for x in (12, 24, 34):
        b.p.box('Rust:zinc', x - 2.4, 9, 86, x + 2.4, 13, 89, 'z', True) if x != 34 else None
    cross(b.p, 0, -TY - .1, 93, 11), b.p.box('Stucco:white', -8, -TY - .1, 88.4, 8, -TY + .7, 100, '', True)
    b.part('F')
    for k in range(5):                                       # teal bands round the tower
        for y, q in ((-TY, -1), (TY, 1)):
            b.p.box('Rust:teal', -TX - .15, *sorted((y, y + q * .15))[:1], 36.6 + 12 * k, TX + .15, sorted((y, y + q * .15))[1], 37.8 + 12 * k)
    return b


def Clinic():
    """outpatients: glass front, open hall over two floors with a gallery all round, doctors' rooms on both levels"""
    b = Arch('Clinic', 52, 'Rust:dark', 'plain', 'Tiles:teal', 'Stucco:cream')
    b.ground(-34, -22, 34, 22, 'Tiles:sand', 'Concrete')
    b.shell(-34, -22, 34, 22, 0, 12, [('glass', -26, 12, .2, 10), ('glass', -12, 12, .2, 10), ('dbl', 0, 8), ('glass', 12, 12, .2, 10), ('glass', 26, 12, .2, 10)], [('win', -25), ('door', -12), ('win', 0), ('win', 12), ('win', 25)], [('win', -12), ('door', 6)], [('win', -12), ('door', 16.6)])
    W = ([('door', -13), ('gap', 6, 5)], [('door', -13), ('gap', 6, 5)])
    b.wall('y', -19, -21, 21, 0, 12, W[0]), b.wall('y', 19, -21, 21, 0, 12, W[1]), b.wall('x', 12, -18.6, 18.6, 0, 12, [('gap', -12, 6), ('door', 10)])
    for q in (-1, 1):
        b.wall('x', -4, *sorted((q * 19.4, q * 33)), 0, 12, [('hole', q * 30, 5, 0, 7.4)] if q > 0 else ()), b.wall('x', 12, *sorted((q * 19.4, q * 33)), 0, 12, [('door', q * 24)])
        b.put('Desk', q * 27, -9, 0, 0), b.put('Gurney', q * 30.4, -17, 0, 180), b.put('Screen', q * 23, -18, 0, 90), b.put('MedShelf', q * 23, 20.6)
    b.counter(-6, 5, 6, 6.6, mat='Rust:teal'), b.put('SeatRow', -10, -12), b.put('SeatRow', 10, -12), b.put('SeatRow', -10, -5), b.put('PlantPot', 16, -19), b.put('PlantPot', -16, -19), b.loot('Corpse', 8, -8, 0, 60), b.loot('Safe', 2, 20.4), b.loot('MedCabinet', -28, 12.7, 0, 180), b.loot('MedCabinet', 31, 12.7, 0, 180), b.loot('Crate', 14, 17), b.loot('Toolbox', -32, 0, 0, 90)
    b.flight(15.4, -8, 0, 4.4, 0, 12, 14, 'Concrete', 'L')
    for x, y, l in ((-26, -12, 1), (26, -12, 0), (0, 17, 1), (-26, 17, 0), (26, 17, 0)):
        b.lamp(x, y, 11, l)
    b.part('B')
    V = [(-13, 13, -21, 3), (13, 17.8, -8, 6)]
    b.slab(-34, -22, 34, 22, 12, 'Tiles:sand', holes=V)
    b.rail((-13, 3, 12), (12.6, 3, 12)), b.rail((-13, -21, 12), (-13, 3, 12)), b.rail((13, -21, 12), (13, -8.2, 12)), b.rail((13, -8, 12), (17.8, -8, 12))
    b.shell(-34, -22, 34, 22, 12, 12, [('glass', -26, 12, .2, 10), ('glass', -12, 12, .2, 10), ('glass', 0, 9, .2, 10), ('glass', 12, 12, .2, 10), ('glass', 26, 12, .2, 10)], [('win', x) for x in (-25, -12, 0, 12, 25)], [('win', -12), ('win', 6)], [('win', -12), ('door', 0)])
    b.wall('y', -19, -21, 21, 12, 12, [('door', -13), ('gap', 6, 5)]), b.wall('y', 19, -21, 21, 12, 12, [('door', -13), ('door', 9)]), b.wall('x', 12, -18.6, 18.6, 12, 12, [('door', -10), ('door', 9)]), b.wall('x', -4, -33, -19.4, 12, 12, [('hole', -30, 5, 0, 7.4)]), b.wall('x', 4, 19.4, 33, 12, 12, [('door', 24)])
    b.put('LabTable', -27, -14, 12), b.put('Desk', 27, -14, 12, 180), b.put('Bookcase', 32.8, -10, 12, -90), b.put('LabTable', -27, 12, 12), b.put('Desk', 27, 14, 12), b.put('Sofa', 0, 20, 12), b.put('Lockers', -14, 20.6, 12), b.loot('MedCabinet', -27, 20.8, 12), b.loot('Safe', 21, 20, 12), b.loot('Wardrobe', 14.6, 20.4, 12), b.loot('MedCabinet', -24, -4.6, 12), b.loot('AmmoBox', 23, 0, 12, 0), b.loot('Corpse', -2, 7, 12, 100)
    b.lamp(-26, -12, 23, False), b.lamp(26, 14, 23, True), b.lamp(0, 17, 23, False), b.lamp(0, 6, 23, True)
    e = b.fire(34, 10, 12)
    b.part('C'), b.flat(-34, -22, 34, 22, 24, 1.8, holes=[(-9, 9, -18, 0)])
    for x in range(-9, 10, 6):                               # broken roof light over the hall
        b.p.box('Rust:dark', x - .15, -18, 23.4, x + .15, 0, 24.4)
    for i, x in enumerate((-9, -3, 3)):
        b.p.box('Glass', x + .2, -18, 24, x + 5.8, 0 if i != 1 else -11, 24.1, 'z', True)
    b.sign('x', -22, -1, -14, 11, 'OUTPATIENT CLINIC', 30, 2, 'Rust:white', 'Rust:teal'), cross(b.p, 24, -22.1, 28, 6, 'Rust:exit'), b.p.box('Stucco:white', 20, -22, 24, 28, -21.4, 32, '', True)
    return b


def Maternity():
    """old maternity house: hip roof with dormers, porch on columns, nursery with rows of cots, delivery room, attic store"""
    b = Arch('Maternity', 53, 'Wood:white', 'stone1', 'Brick:sand', 'Paper:rose')
    b.g = 2.4
    b.ground(-32, -18, 32, 18, 'Parquet')
    b.shell(-32, -18, 32, 18, 0, 13, [('win', -25), ('win', -14), ('dbl', 0, 7), ('win', 14), ('win', 25)], [('win', -24), ('door', -13), ('win', 0), ('win', 13), ('win', 24)], [('win', -8), ('win', 9)], [('door', -8), ('win', 9)])
    b.wall('y', -8, -17, 17, 0, 13, [('gap', -9, 6), ('door', 7)]), b.wall('y', 8, -17, 17, 0, 13, [('gap', -9, 6), ('door', 7)]), b.wall('x', -1, -31, -8.4, 0, 13, [('door', -20)], 0, 'Paper:rose', 'Tiles:mint'), b.wall('x', -1, 8.4, 31, 0, 13, [('gap', 20, 6)], 0, 'Paper:rose', 'Tiles:mint')
    h = b.ustair(0, 0, 0, 5.4, 0, 13, 9, 4.6, 'Wood:old')
    b.put('SeatRow', -25, -5), b.put('Desk', -14, -14, 0, 180), b.put('PlantPot', -30, -15), b.loot('Safe', -10, -15, 0, -90), b.put('Table', 20, -11), b.put('Bookcase', 30.4, -14, 0, -90), b.loot('Corpse', 14, -6, 0, 50), b.put('Sofa', 26, -3, 0, 0)
    b.put('OpTable', -20, 8, 0, 90), b.put('MedShelf', -30, 3, 0, 90), b.put('IVStand', -16, 10), b.loot('MedCabinet', -26, 16.8), b.put('Basin', -9, 14, 0, -90), b.put('Bath', 20, 16), b.put('Bath', 27, 16), b.put('WashMachine', 30, 6, 0, -90), b.loot('Crate', 12, 14.6), b.loot('Toolbox', 26, 1, 0, 180)
    for x, y, l in ((0, -9, 1), (-20, -10, 0), (20, -10, 1), (-20, 9, 1), (20, 9, 0)):
        b.lamp(x, y, 12, l)
    b.steps('x', -18, -1, 0, 14, 2.4), b.steps('x', 18, 1, -13, 5, 2.4), b.steps('y', 32, 1, -8, 5, 2.4)
    for x in (-6.4, 6.4):
        b.column(x, -22.4, 0, 12, .9)
    b.p.box('Stone', -8.4, -24, 12, 8.4, -18, 13, '', True), b.rail((-8, -23.6, 13), (8, -23.6, 13)), b.rail((-8, -23.6, 13), (-8, -18.2, 13)), b.rail((8, -23.6, 13), (8, -18.2, 13))
    b.part('B')
    b.slab(-32, -18, 32, 18, 13, 'Parquet', holes=[h]), b.shell(-32, -18, 32, 18, 13, 12, [('win', -25), ('win', -14), ('door', 0, 4.4), ('win', 14), ('win', 25)], [('win', x) for x in (-24, -13, 13, 24)], [('win', -8), ('win', 9)], [('win', -8), ('win', 9)])
    b.wall('y', -8, -17, 17, 13, 12, [('gap', -8, 6)]), b.wall('y', 8, -17, 17, 13, 12, [('gap', -8, 6)]), b.wall('x', 1, -31, -8.4, 13, 12, [('door', -28), ('hatch', -17, 10)], 0, 'Paper:rose', 'Paper:mint'), b.wall('x', 1, 8.4, 31, 13, 12, [('door', 26)], 0, 'Paper:rose', 'Paper:mint')
    for i in range(6):                                       # nursery behind the big window, wards
        b.put('Cot', -23.6 + 2.8 * i, 6, 13, 180), b.put('Cot', -28 + 3.6 * i, 14.6, 13)
    for x in (-27, -20, -13):
        b.put('WardBed', x, -14, 13, 180)
    for x in (13, 20, 27):
        b.put('WardBed', x, -14, 13, 180), b.put('Cot', x + 3.4, -14.6, 13, 180)
    b.put('Toys', 15, 7, 13), b.loot('MedCabinet', -14, .4, 13), b.loot('Wardrobe', 12, .2, 13), b.loot('Safe', 29.6, 15.6, 13, -90), b.put('Desk', 20, 13, 13), b.loot('MedCabinet', 13, 16.8, 13), b.loot('Corpse', -22, -6, 13, 20), b.put('Pram', 0, -12, 13, 30)
    for x, y, l in ((-20, -8, 1), (20, -8, 0), (-20, 9, 0), (20, 9, 1), (0, -8, 1)):
        b.lamp(x, y, 24, l)
    b.part('C'), b.ring(-32, -18, 32, 18, 12.4), b.slab(-32, -18, 32, 18, 25, 'Wood:old'), b.gable(-32, -18, 32, 18, 25, 14, 'x', 'Rust:wine', 2.4, hip=16)
    for x in (-15, 0, 15):                                   # dormers
        b.p.box('Stucco:white', x - 3, -16, 25, x + 3, -8, 32, 'zZ')
        with b.p.at(x, -16.1, 27):
            frame(b.p, 'Wood:white', -1.8, 0, 1.8, 4, -.2, .1, .3), pane(b.p, -1.7, .1, 1.7, 3.9, 0, 'whole', b.rng)
        for q in (-1, 1):
            b.p.poly('Rust:wine', [(x + q * 3.8, -17, 31.4), (x, -17, 34.4), (x, -4, 34.4), (x + q * 3.8, -7, 31.4)], (q, 0, 1.2))
        b.p.poly('Stucco:white', [(x - 3, -16, 32), (x + 3, -16, 32), (x, -16, 34.3)], (0, -1, 0))
    b.sign('x', -24, -1, 0, 10, 'MATERNITY HOUSE', 16, 1.9, 'Rust:cream', 'Rust:wine')
    return b


def QuarantineLab():
    """concrete box without windows: air lock, ring corridor round four glass cells, laboratory, cold store. The virus samples are the prize"""
    b = Arch('QuarantineLab', 54, 'Rust:steel', 'plain', 'Concrete', 'Tiles:grey')
    p = b.p
    b.ground(-32, -24, 32, 24, 'Tiles:grey', 'Concrete')
    S = dict(mat='Rust:steel')
    b.shell(-32, -24, 32, 24, 0, 13, [('slit', -22, 8), ('dbl', 0, 7, 0, 8.4, S), ('slit', 22, 8)], [('slit', -22, 8), ('hole', 14, 9, 0, 8), ('door', -6, 4.4, 0, 8, S)], [('slit', 0, 10)], [('door', -18, 4.4, 0, 8, S), ('slit', 6, 10)])
    b.wall('y', -8, -23, -13, 0, 13, ()), b.wall('y', 8, -23, -13, 0, 13, [('door', -18)]), b.wall('x', -13, -31, 31, 0, 13, [('gap', -26, 6), ('dbl', 0, 7, 0, 8.4, S), ('gap', 26, 6)])
    b.wall('x', 13, -31, 31, 0, 13, [('gap', -24, 6), ('door', 2, 4.4, 0, 8, S), ('gap', 24, 6)])
    for x in (-18, 0, 18):                                   # glass cells
        b.wall('y', x, -6, 6, 0, 13, () if x else [('hole', -2, 5, 0, 7.4)], 0, 'Tiles:grey', 'Tiles:grey')
    for y, o in ((-6, -1), (6, 1)):
        b.wall('x', y, -18, 18, 0, 13, [('glass', -13, 8, .6, 10), ('door', -4, 4.4, 0, 8, S), ('glass', 13 if y > 0 else 12, 8, .6, 10), ('door', 4, 4.4, 0, 8, S)])
    for i, (x, y) in enumerate(((-13, 0), (13, 0))):
        b.put('WardBed', x, 2, 0, 90), b.put('IVStand', x + 3, -3)
    b.loot('Corpse', -8, 1, 0, 20), b.loot('MedCabinet', 7, 5.2), b.loot('Safe', -16, -3.6, 0, 90)
    b.put('Lockers', -20, -14.6), b.put('Lockers', -13, -14.6), b.put('Bench', -18, -19), b.loot('Wardrobe', -30, -18, 0, 90), b.put('Desk', 18, -20, 0, 180), b.put('Files', 13, -14.4), b.loot('Toolbox', 30, -22, 0, -90)
    for x in (-27, -18, -10):
        b.put('LabTable', x, 19, 0, 0)
    b.loot('MedCabinet', -28, 13.7, 0, 180), b.loot('Safe', 6, 21.6), b.loot('MedCabinet', 28, 22.7), b.put('BarrelRad', 29, 16), b.put('BarrelRad', 26.6, 15.4), b.put('Rubble', 13, 26, -.4, 0), b.loot('AmmoBox', 20, 21, 0, 10), b.loot('Crate', -29, 6, 0, 90)
    for x in (-25, 25):                                      # sample freezers
        p.box('Rust:zinc', x - 1.6 if x > 0 else x - 1.6, -3, 0, x + 1.6, 3, 7, 'z', True), p.box('Glow', x - 1.7, -2.4, 4, x + 1.7, 2.4, 6.4, 'yYzZ')
    for x, y, l in ((0, -18, 1), (-24, -9, 1), (24, 9, 1), (-10, 0, 1), (10, 0, 0), (-18, 18, 0), (18, 18, 1), (0, 9.4, 0)):
        b.lamp(x, y, 12, l)
    b.part('B')
    e = b.fire(-32, 20, 13, -1)
    b.flat(-32, -24, 32, 24, 13, 2.4, gaps=[('W', e, 4)]), b.put('ACUnit', -10, 8, 13.4), b.loot('AmmoBox', -16, -10, 13, 30), b.loot('Crate', 20, 6, 13, 70)
    for x in (4, 12, 20):                                    # filter towers
        with b.p.at(x, -8, 13):
            b.p.lathe('Rust:zinc', [(2.2, 0), (2.2, 7), (1, 8.4), (1, 11), (1.6, 11), (0, 12.4)], 12), b.p.solid(-1.8, -1.8, 0, 1.8, 1.8, 8)
        b.p.tube('Rust:zinc', [(x, -6, 15), (x, 2, 15), (x, 2, 13)], .8, 8)
    b.sign('x', -24, -1, 0, 9.4, 'QUARANTINE  -  NO ENTRY', 30, 2.4, 'Rust:yellow', 'Rust:dark')
    for x in range(-32, 32, 4):                              # hazard stripe
        b.p.poly('Rust:yellow' if (x // 4) % 2 else 'Rust:dark', [(x, -24.06, 11.9), (x + 4, -24.06, 11.9), (x + 4, -24.06, 12.7), (x, -24.06, 12.7)], (0, -1, 0))
    return b


def Morgue():
    """cold rooms with drawers, autopsy room, viewing room, furnace with a chimney"""
    b = Arch('Morgue', 55, 'Rust:steel', 'Stone', 'Brick:white', 'Tiles:mint')
    p = b.p
    b.ground(-28, -16, 28, 16, 'Tiles:grey')
    b.shell(-28, -16, 28, 16, 0, 12, [('slit', -20, 7), ('door', -6), ('slit', 5, 7), ('gate', 20, 10, 0, 9, dict(up=6))], [('slit', -18, 8), ('door', 3), ('slit', 18, 8)], [('door', 8)], [('slit', 0, 8)])
    b.wall('y', -12, -15, 15, 0, 12, [('gap', -8, 6), ('door', 9)]), b.wall('y', 12, -15, 15, 0, 12, [('dbl', -6, 7), ('door', 9)]), b.wall('x', 1, -27, 11.6, 0, 12, [('gap', -22, 6), ('dbl', 0, 7)])
    for s0, x, n, r in ((0, -19.6, 5, 180), (1, 0, 0, 0)):
        pass
    def drawers(x0, y, k, side):
        for i in range(k):
            for j in range(3):
                a, z = x0 + i * 3, .4 + j * 2.7
                p.box('Rust:zinc', a, *sorted((y, y + side * .2))[:1], z, a + 2.8, sorted((y, y + side * .2))[1], z + 2.5), p.box('Rust:dark', a + 1, *sorted((y + side * .2, y + side * .35))[:1], z + 1.1, a + 1.8, sorted((y + side * .2, y + side * .35))[1], z + 1.3)
                if (i + 2 * j) % 7 == 3:
                    p.box('Rust:zinc', a + .2, *sorted((y, y + side * 5))[:1], z + .3, a + 2.6, sorted((y, y + side * 5))[1], z + .6, '', j == 0)
        p.box('Stucco:white', x0 - .3, *sorted((y, y - side * 6))[:1], 0, x0 + k * 3 + .1, sorted((y, y - side * 6))[1], 8.8, 'z', True)
    drawers(-26.6, -9, 4, 1)
    b.loot('Corpse', -17, 5, 0, 30), b.put('OpTable', -4, 9, 0, 90), b.put('OpTable', 6, 8, 0, 90), b.put('MedShelf', -9, 14.8), b.loot('MedCabinet', 9.6, 14.8), b.put('Basin', -11, 4, 0, 90), b.loot('Safe', -26, 13, 0, 90), b.put('Files', -18, 14.6), None
    b.put('Bench', 2, -4, 0, 0), b.put('Bench', 2, -8, 0, 0), b.put('PlantPot', 9.6, -14), b.put('Gurney', 7, -11, 0, 90), b.loot('Wardrobe', -10, -14.4, 0, 180)
    p.box('Brick:red', 18, 9, 0, 27, 15, 9, 'z', True), p.box('Rust:dark', 20.4, 8.8, 1, 24.6, 9, 5, 'Y'), p.box('Glow', 21, 8.7, 1.4, 24, 8.8, 2.4, 'Y')
    b.put('Gurney', 20, 4, 0, 90), b.loot('Crate', 25.6, -2, 0, -90), b.loot('Toolbox', 14.6, 3, 0, 90), b.loot('Corpse', 17, -11, 0, 90)
    for x, y, l in ((0, -7, 0), (0, 9, 1), (-20, 6, 1), (20, -4, 0)):
        b.lamp(x, y, 11, l)
    b.part('B')
    e = b.fire(28, 14, 12)
    b.flat(-28, -16, 28, 16, 12, 2.2, gaps=[('E', e, 4)]), b.p.box('Brick:red', 20.4, 10, 12, 24.6, 14, 44, 'z', True), b.p.box('Concrete', 19.8, 9.4, 44, 25.2, 14.6, 45.4), b.loot('AmmoBox', -14, 4, 12, 20), b.put('ACUnit', 2, 2, 12.4)
    b.sign('x', -16, -1, -6, 9.2, 'MORGUE', 11, 1.9, 'Rust:dark', 'Rust:white')
    return b


def Chapel():
    """hospital chapel: nave with pews, organ loft, bell tower with a lookout over the park"""
    b = Arch('Chapel', 56, 'Wood:brown', 'Stone', 'Stucco:cream', 'Stucco:white')
    p = b.p
    b.ground(-14, -22, 14, 30, 'Tiles:sand'), b.ground(-7, -38, 7, -22, 'Stone')
    b.shell(-14, -22, 14, 30, 0, 18, [('gap', 0, 7, 0, 9), ('hole', 0, 5, 10, 17)], [('arch', 0, 6, 6, 15)], [('arch', y, 5, 4, 14) for y in (-12, 0, 12)], [('arch', y, 5, 4, 14) for y in (-12, 0, 12)] + [('door', 24)])
    for y in range(-9, 14, 5):
        for x in (-6.8, 6.8):
            b.put('Pew', x, y, 0, 0) if (x + y) % 3 > .3 else None
    p.box('Stone', -13, 19, 0, 13, 29, 1, 'z', True), p.box('Stone', -4, 24, 1, 4, 26.4, 4.4, 'z', True), p.box('Rust:yellow', -.25, 25, 4.4, .25, 25.4, 9), p.box('Rust:yellow', -1.6, 25, 7, 1.6, 25.4, 7.5), b.put('Podium', -9, 20.6, 1, 0)
    b.loot('Safe', 9.6, 27, 1), b.loot('Corpse', 1, 21.6, 1, 80), b.loot('Wardrobe', -9, 28, 1), b.loot('Crate', -11, -19, 0, 10), b.chandelier(0, 4, 17, 3, 5)
    b.wall('y', -6.5, -38, -22, 0, 12, (), -1), b.wall('y', 6.5, -38, -22, 0, 12, (), 1), b.wall('x', -37.5, -7, 7, 0, 12, [('dbl', 0, 7, 0, 9)], -1)
    h = b.flight(9.6, -8, 180, 3.4, 0, 10, 10.6, 'Wood:old', 'LR')
    b.part('B')
    p = b.p
    b.slab(-13.4, -21.4, 13.4, -11, 10, 'Wood:old', holes=[(7.6, 11.6, -18.6, -11)]), b.rail((-13, -11.2, 10), (7.6, -11.2, 10), True, 'Wood:brown')
    p.box('Wood:brown', -13, -20.8, 10, -4.4, -18, 15, 'z', True)
    for i in range(12):
        p.tube('Rust:zinc', [(-12.6 + i * .7, -19.6, 15), (-12.6 + i * .7, -19.6, 17.4 + abs(i - 5.5) * .0)], .26, 7)
    b.loot('AmmoBox', -11, -13.4, 10, 90)
    # tower: stairs from the loft
    b.wall('y', -6.5, -38, -22, 12, 26, [('slit', -30, 3, 6, 12)], -1), b.wall('y', 6.5, -38, -22, 12, 26, [('slit', -30, 3, 6, 12)], 1), b.wall('x', -37.5, -7, 7, 12, 26, [('arch', 0, 4, 4, 11)], -1), b.wall('x', -22.5, -7, 7, 17, 21, (), 1)
    b.slab(-6, -37, 6, -21, 10, 'Wood:old')
    b.part('C'), b.gable(-14, -22, 14, 30, 18, 17, 'y', 'Rust:teal', 1.6, skin='Stucco:cream')
    p = b.p
    for q, z in ((1, 10), (-1, 17), (1, 24), (-1, 31)):      # zigzag up the tower
        b.flight(q * 4.4, -33.5 if q > 0 else -26.5, 0 if q > 0 else 180, 2.8, z, z + 7, 7, 'Wood:old', 'L')
        p.box('Wood:old', -5.9, -26.5 if q > 0 else -37, z + 6, 5.9, -23 if q > 0 else -33.5, z + 7, '', True)
    b.slab(-6, -37, 6, -23, 38, 'Wood:old', holes=[(-6, -2.8, -33.5, -23)]), b.rail((-2.8, -33.5, 38), (-2.8, -23, 38), True, 'Wood:brown')
    for x in (-6, 6):
        for y in (-37, -23):
            p.box('Stone', x - .9, y - .9, 37, x + .9, y + .9, 47, 'z', True)
    for a, c in (((-6, -37), (6, -37)), ((-6, -37), (-6, -23)), ((6, -37), (6, -23)), ((-6, -23), (6, -23))):
        b.rail((*a, 38), (*c, 38), True, 'Wood:brown')
    with p.at(0, -30, 47):                                   # spire and bell
        for x0, y0, x1, y1 in ((-8, -9, 8, -9), (8, -9, 8, 9), (8, 9, -8, 9), (-8, 9, -8, -9)):
            n = ((x0 + x1) / 2, (y0 + y1) / 2)
            p.poly('Rust:teal', [(x0, y0, 0), (x1, y1, 0), (0, 0, 22)], (*n, 3)), p.poly('Wood:old', [(x0, y0, 0), (x1, y1, 0), (0, 0, 22)], (-n[0], -n[1], -3))
        p.solid(-7, -6, 0, 7, 6, 2), p.box('Rust:yellow', -.2, -.2, 21, .2, .2, 26), p.box('Rust:yellow', -1.2, -.2, 23.6, 1.2, .2, 24)
        with p.at(0, 0, -4):
            p.lathe('Rust:yellow', [(1.7, 0), (1.3, .6), (.9, 2), (.6, 2.6), (0, 2.8)], 14)
    b.loot('AmmoBox', 2, -31, 38, 10)
    return b


def AmbulanceStation():
    """garage for four ambulances, tool wall and pit; radio room, bunks and a kitchen above the west bay with a way out over the roof"""
    b = Arch('AmbulanceStation', 57, 'Rust:white', 'plain', 'Panel:yellow', 'Stucco:white')
    p = b.p
    b.ground(-38, -17, 38, 17, 'Concrete', 'Concrete')
    b.shell(-38, -17, 38, 17, 0, 14, [('win', -33), ('door', -24), ('gate', -9, 12, 0, 11, dict(up=11)), ('gate', 8, 12, 0, 11, dict(up=7)), ('gate', 25, 12, 0, 11, dict(up=11))], [('win', -31), ('door', -21), ('steel', -6, 10, 5, 11), ('gate', 14, 12, 0, 11, dict(up=8)), ('steel', 30, 10, 5, 11)], [('win', 0, 8)], [('door', 8), ('steel', -6, 10, 5, 11)])
    b.wall('y', -17, -16, 16, 0, 14, [('gap', -8, 6), ('door', 11)]), b.wall('x', 0, -37, -17.4, 0, 14, [('gap', -21, 5)])
    b.put('Ambulance', 8.6, -4, 0, 4), b.put('Ambulance', 25, -2, 0, -3), b.put('StoreShelf', -10, 15.4), b.put('StoreShelf', -3, 15.4), b.put('WorkBench', 25, 15.4), b.put('WorkBench', 31, 15.4), b.put('Drums', 35, -13), b.put('TireRow', -8, 6), b.loot('Toolbox', 20, 14, 0, 0), b.loot('MedCabinet', -16.4, 3, 0, 90), b.loot('Crate', 35, -6 + 5, 0, -90), b.loot('Corpse', -3, -6, 0, 60)
    b.put('Lockers', -34, -1.4), b.put('Bench', -30, -8), b.put('SeatRow', -34, -14, 0, 180), b.loot('Wardrobe', -28, -1.6), b.loot('Safe', -36, 14, 0, 90)
    h = b.ustair(-31, 2, 0, 3.6, 0, 14, 8.4, 4)
    for x, y, l in ((-28, -8, 1), (-9, 0, 0), (8, 6, 1), (25, 6, 0), (-22, 8, 1)):
        b.lamp(x, y, 13, l)
    b.part('B')
    b.slab(-38, -17, -16.6, 17, 14, 'Tiles:grey', holes=[h]), b.shell(-38, -17, -16.6, 17, 14, 12, [('win', -32, 7), ('win', -23, 6)], [('win', -32), ('win', -22)], [('win', -8), ('win', 8)], [('door', -10), ('win', 8)])
    b.wall('x', -3, -37, -17.4, 14, 12, [('gap', -21, 5)])
    b.put('Bed', -34, -8, 14, 90), b.put('Bed', -34, -13, 14, 90), b.put('Desk', -24, -14, 14, 180), b.put('Stove', -24, 15.4, 14), b.put('Fridge', -19, 15.2, 14), b.put('Table', -21.4, 7, 14, 90), b.loot('MedCabinet', -28, -3.8, 14), b.loot('AmmoBox', -34, -4.8, 14, 0), b.loot('Safe', -18.4, -14.6, 14, 180), b.lamp(-26, -10, 25, True), b.lamp(-22, 8, 25, False)
    b.flat(-38, -17, -16.6, 17, 26, 2, skin='Panel:yellow')
    b.part('C'), b.flat(-16.6, -17, 38, 17, 14, 2.4, gaps=[('W', 0, 60)], skin='Panel:yellow'), b.loot('Crate', 30, 10, 14, 30), b.put('ACUnit', 10, 4, 14.4), b.put('Sandbags', 12, -13.4, 14)
    b.sign('x', -17, -1, 8, 12, 'AMBULANCE STATION', 38, 2.6, 'Rust:wine', 'Rust:white'), None
    b.p.tube('Rust:steel', [(-32, 10, 26), (-32, 10, 58)], .3, 6), b.p.tube('Rust:wine', [(-32, 10, 52), (-32, 10, 58)], .34, 6)
    for z in (40, 50):
        b.p.tube('Rust:steel', [(-34, 10, z), (-30, 10, z)], .15, 4)
    return b


def Asylum():
    """closed ward: two floors of cells round one long hall, galleries with bars, padded cell, doctor's room at the head"""
    b = Arch('Asylum', 58, 'Rust:dark', 'stone0', 'Brick:red', 'Stucco:green')
    p = b.p
    X, Y = 48, 18
    D = dict(mat='Rust:steel')
    b.ground(-X, -Y, X, Y, 'Tiles:grey')
    c = [-26 + 9.4 * i for i in range(7)]                    # middles of the cells
    b.shell(-X, -Y, X, Y, 0, 13, [('bars', x) for x in c] + [('win', -40)], [('bars', x) for x in c] + [('win', -40)], [('dbl', 0, 7)], [('door', -11), ('bars', 9)])
    def cells_(z, k):
        for q in (-1, 1):
            b.wall('x', q * 7, -31, 47, z, 12 if z else 13, [('gap' if (i * 5 + k + q) % 4 == 0 else 'door', x + 1.6, 4.4, 0, 8, D) if (i * 5 + k + q) % 4 else ('gap', x + 1.6, 4.4, 0, 8) for i, x in enumerate(c)] + [('gap', 42, 6)])
            for i, x in enumerate([-31] + [(a + d) / 2 for a, d in zip(c, c[1:])] + [35.2]):
                b.wall('y', x, *sorted((q * 7.4, q * 17)), z, 12 if z else 13, [('hole', q * 14, 4.4, 0, 6.4)] if (i + k + (q > 0)) % 4 == 2 and 0 < i < 7 else ())
            for i, x in enumerate(c):
                t = (i + k + 3 * (q > 0)) % 5
                b.put(('Bed', 'BunkBed', 'WardBed', 'Bed', 'Toilet')[t], x - 2.2, q * 13.4, z, 0 if q > 0 else 180)
    cells_(0, 0)
    b.wall('y', -31, -6.6, 6.6, 0, 13, [('gap', 0, 6)])
    h = b.ustair(-39.6, 4.4, 0, 3.8, 0, 13, 8, 4)
    b.put('Desk', -40, -14, 0, 180), b.put('Files', -34, -16.6, 0, 180), b.loot('Safe', -45, -9, 0, 90), b.loot('Wardrobe', -32.4, -13, 0, -90)
    b.put('Wheelchair', -10, 1, 0, 50), b.put('Table', 10, 0), b.put('SeatRow', 24, 0), b.loot('Corpse', 2, -3, 0, 20), b.loot('Toolbox', 18, -4.6, 0, 180), b.put('Bath', 41, 15, 0), b.put('Bath', 45, 15, 0), b.loot('MedCabinet', 40, -17, 0, 180), b.loot('Crate', c[1] + 1, 11, 0, 90), b.loot('Corpse', c[4] + 1.8, -12, 0, 0), b.loot('MedCabinet', c[6] + 2, 16.8)
    for x, l in ((-40, 0), (-20, 1), (20, 0), (42, 1)):
        b.lamp(x, 0, 12, l)
    b.part('B')
    b.slab(-X, -Y, X, Y, 13, 'Tiles:grey', holes=[h, (-24, 3, -3.4, 3.4), (9, 32, -3.4, 3.4)])
    for a, d in ((-24, 3), (9, 32)):
        for q in (-1, 1):
            b.rail((a, q * 3.4, 13), (d, q * 3.4, 13))
        b.rail((a, -3.4, 13), (a, 3.4, 13)), b.rail((d, -3.4, 13), (d, 3.4, 13))
    b.shell(-X, -Y, X, Y, 13, 12, [('bars', x) for x in c] + [('win', -40)], [('bars', x) for x in c], [('win', -8), ('win', 0)], [('door', 0), ('bars', 11)])
    cells_(13, 2)
    b.wall('y', -31, -6.6, 6.6, 13, 12, [('gap', 0, 6)]), b.put('Desk', -42, -13, 13, 180), b.put('Bookcase', -36, -16.6, 13, 180), b.put('Sofa', -45.6, -4, 13, 90), b.loot('Safe', -33, -10, 13, -90), b.loot('MedCabinet', 42, 16.8, 13), b.loot('AmmoBox', 42, -13, 13, 20), b.loot('Corpse', c[2] + 1.6, 12, 13, 10), b.loot('Wardrobe', c[5] + 2, -16.4, 13, 180), b.loot('Crate', c[0] + 1.6, -13, 13, 0)
    e = b.fire(48, 15.2, 13)                                 # ends at a door in the east wall
    b.part('C'), b.ring(-X, -Y, X, Y, 12.4), b.slab(-X, -Y, X, Y, 25, 'Wood:old'), b.gable(-X, -Y, X, Y, 25, 12, 'x', 'Rust:zinc', 2)
    b.p.box('Brick:red', -48.6, -7, 25, -47, 7, 42, 'z', True), b.p.poly('Brick:red', [(-48.6, -7, 42), (-48.6, 7, 42), (-48.6, 0, 48)], (-1, 0, 0)), b.p.poly('Brick:red', [(-47, -7, 42), (-47, 7, 42), (-47, 0, 48)], (1, 0, 0))
    b.sign('y', -48, -1, 0, 9.6, 'CLOSED WARD', 16, 2.2, 'Rust:dark', 'Rust:cream')
    return b


def WinterGarden():
    """glass hall with palms and beds for the patients: light, green, no wall stops a bullet for long"""
    b = Arch('WinterGarden', 59, 'Rust:white', None, 'Rust:white', 'Rust:white')
    p = b.p
    b.ground(-18, -32, 18, 32, 'Tiles:sand')
    b.shell(-18, -32, 18, 32, 0, 13, [('glass', -11, 9, 0, 11), ('dbl', 0, 8), ('glass', 11, 9, 0, 11)], [('glass', -11, 9, 0, 11), ('dbl', 0, 8), ('glass', 11, 9, 0, 11)], [('steel', y, 10, 2, 11) for y in (-25, -13, 13, 25)] + [('door', 0)], [('steel', y, 10, 2, 11) for y in (-25, -13, 13, 25)] + [('door', 0)])
    for y, x in ((-21, -9), (-21, 9), (21, -9), (21, 9)):    # beds with palms
        p.box('Stone', x - 5, y - 7, 0, x + 5, y + 7, 1.6, 'z', True), p.rect('Ground', x - 4.6, y - 6.6, x + 4.6, y + 6.6, 1.65)
        for k in (-1, 1):
            b.put('Reeds', x + 2 * k, y + 4 * k, 1.5, 40 * k)
        with p.at(x, y, 1.6):
            h = 9 + (x + y) % 5
            p.tube('Wood:bark', [(0, 0, 0), (.3, 0, h * .5), (.9, .2, h)], [.5, .4, .3], 7), p.solid(-.5, -.5, 0, .8, .5, h)
            for i in range(8):
                a = TAU * i / 8 + x
                P = [(.9 + r * math.cos(a), .2 + r * math.sin(a), h + z) for r, z in ((0, 0), (2.4, 1.2), (4.6, .2))]
                n = (-math.sin(a) * .7, math.cos(a) * .7, 0)
                for u, v in zip(P, P[1:]):
                    w = 1. if u is P[0] else .3
                    for g in (-1, 1):
                        p.poly('Stucco:green', [np.subtract(u, np.multiply(n, .6 if u is P[0] else 1)), np.add(u, np.multiply(n, .6 if u is P[0] else 1)), np.add(v, np.multiply(n, w)), np.subtract(v, np.multiply(n, w))], (0, 0, g))
    b.put('Bench', -2.4, -21, 0, -90), b.put('Bench', 2.4, 21, 0, 90), b.put('RoundTable', -9, 0), b.put('RoundTable', 9, 3), b.put('Barrow', 2, -11, 0, 40), b.put('Wheelchair', -2, 9, 0, 200)
    b.loot('Corpse', 0, -3, 0, 70), b.loot('Toolbox', -15, 6.4, 0, 90), b.loot('Crate', 15, -6, 0, -90), b.loot('Safe', 14.6, 30, 0, 0), b.loot('Wardrobe', -14, 30, 0, 0)
    b.part('B')
    b.barrel(-18, -32, 18, 32, 12, 12, 'Glass', 'Glass', 10, 'Glass')
    for y in range(-32, 33, 8):                              # white ribs
        P = [(-18 * math.cos(math.pi * i / 10), y, 12.2 + 12 * math.sin(math.pi * i / 10)) for i in range(11)]
        b.p.tube('Rust:white', P, .28, 5)
    for i in range(1, 10, 2):
        x, z = -18 * math.cos(math.pi * i / 10), 12.4 + 12 * math.sin(math.pi * i / 10)
        b.p.tube('Rust:white', [(x, -32, z), (x, 32, z)], .16, 4)
    b.sign('x', -32, -1, 0, 9.8, 'WINTER GARDEN', 16, 1.6, 'Rust:white', 'Rust:teal')
    return b


def MedDepot():
    """medical supply depot: high racks, caged pharmacy store under the office deck, loading gates on two sides"""
    b = Arch('MedDepot', 60, 'Rust:steel', 'plain', 'Panel:grey', 'Concrete')
    p = b.p
    b.ground(-38, -24, 38, 24, 'Concrete', 'Concrete')
    b.shell(-38, -24, 38, 24, 0, 22, [('gate', -26, 13, 0, 11, dict(up=11)), ('gate', -8, 13, 0, 11, dict(up=5.4)), ('door', 6), ('steel', 24, 12, 4, 10)], [('gate', -18, 13, 0, 11, dict(up=9)), ('steel', 4, 12, 12, 19), ('door', 30)], [('steel', -8, 12, 12, 19), ('steel', 10, 12, 12, 19)], [('steel', 0, 14, 13, 20)])
    for x in (-30, -20, -10, 0):
        for y in (-6, 6):
            b.put('StoreRack', x, y, 0, 90) if (x, y) != (-20, 6) else b.put('Pallets', x, y)
    b.put('Forklift', -14, 16, 0, 30), b.put('Pallets', -32, 17), b.put('Pallets', 2, 18, 0, 20), b.loot('Crate', -34, -12, 0, 80), b.loot('Crate', -4, -14, 0, 20), b.loot('Corpse', -14, -2, 0, 60), b.loot('Toolbox', 8, 21, 0, 0)
    b.cage(14, -23, 14, 23, 0, 9.4, (20, 5)), b.wall('x', 6, 14.4, 37, 0, 11, [('door', 20, 4.4, 0, 8, dict(mat='Rust:steel'))])
    b.loot('MedCabinet', 24, 5.4), b.loot('MedCabinet', 30, 5.4), b.loot('Safe', 35.6, -4, 0, -90), b.put('MedShelf', 18, -22.6, 0, 180), b.put('MedShelf', 34, -22.6, 0, 180), b.put('MedShelf', 22, -10, 0, 90), b.put('MedShelf', 28, -10, 0, 90), b.loot('AmmoBox', 33, -14, 0, 40), b.put('Desk', 21, 20, 0, 0), b.put('Files', 36.6, 14, 0, -90)
    b.flight(11, 14, 180, 3.8, 0, 11, 13, 'Rust:steel')
    b.part('B')
    b.slab(13.6, -23.4, 37.4, 23.4, 11, 'Parquet', 'Concrete'), b.p.box('Rust:steel', 8.8, -6, 10, 13.6, 1, 11, '', True)
    b.rail((13.8, -23.4, 11), (13.8, -6, 11)), b.rail((13.8, 1, 11), (13.8, 23.4, 11)), b.rail((8.9, -6, 11), (8.9, 1, 11)), b.rail((8.9, -5.9, 11), (13.6, -5.9, 11))
    b.wall('x', 4, 18, 37, 11, 11, [('door', 24)], 0, 'Stucco:cream', 'Stucco:cream'), b.wall('y', 18, 4.4, 23, 11, 11, [('hatch', 14, 10)], 0, 'Stucco:cream', 'Stucco:cream')
    b.put('Desk', 27, 18, 11, 0), b.put('Files', 35, 21.8, 11), b.put('Sofa', 34, 7, 11, -90), b.loot('Safe', 21, 21, 11), b.loot('Wardrobe', 34, -21.8, 11, 180), b.put('Table', 26, -12, 11), b.loot('AmmoBox', 20, -20, 11, 0)
    for x, y, z, l in ((-22, 0, 21, 1), (-4, 0, 21, 0), (27, 13, 21, 1), (26, -10, 21, 0), (24, -8, 10, 1)):
        b.lamp(x, y, z, l, 3, .6)
    e = b.fire(-38, 23, 22, -1)
    b.part('C'), b.flat(-38, -24, 38, 24, 22, 2, gaps=[('W', e, 4)]), b.loot('Crate', 10, 0, 22, 20), b.put('ACUnit', -10, 8, 22.4), b.put('ACUnit', 24, -8, 22.4)
    b.sign('x', -24, -1, -4, 14, 'MEDICAL SUPPLIES', 46, 4, 'Rust:white', 'Rust:teal')
    return b
