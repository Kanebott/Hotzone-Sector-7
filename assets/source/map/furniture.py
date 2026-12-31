"""Furniture and vehicles that can be searched. Nothing is modelled twice: an invisible box goes round what already stands there, with the Type from src/shared/Config/Containers.luau.
spots(B) finds every one, also those inside furnished rooms (interior.compose) and flats (block_north.fits); reachable(B, L) keeps what a player can walk up to."""
import math
import numpy as np
import block_north as north
import interior
import props
import walk

TYPE = dict(Lockers='Locker', Toilet='Toilet', Desk='Desk', SchoolDesk='Desk', LabTable='LabTable', Files='Files', Bookcase='Bookcase', Fridge='Fridge', Stove='Stove', Sink='Cupboard', MedShelf='MedShelf', StoreShelf='Shelf', StoreRack='Shelf', Sofa='Sofa',
            Television='Cabinet', Pram='Pram', Suitcases='Suitcase', Kiosk='Counter', TicketBooth='Counter', TicketCounter='Counter', MeatCounter='Counter', Stall0='Counter', Stall1='Counter', Stall2='Counter', WorkBench='Workbench', TurnBench='Workbench',
            TrashCan='Trash', Dumpster='Trash', CarA='Car', CarB='Car', CarC='Car', Carcass='Car', Ambulance='Ambulance', ArmyTruck='ArmyTruck', CargoBox='Cargo',
            DepositBoxes='Locker', GlassCase='Counter', Checkout='Counter', FreezerChest='Fridge', BreadOven='Stove', BreadShelf='Shelf', WeaponRack='ArmyTruck', BookTable='Bookcase', WashMachine='Trash')
_box = {}


def size(P, n):
    """box round one piece in its own coordinates"""
    if n not in _box:
        p = P[n] if n in P else props.ALL[n]()
        a = np.array([c[:6] for c in p.col]) if p.col else np.array([[*np.concatenate([f[0] for F in p.faces.values() for f in F]).min(0), *np.concatenate([f[0] for F in p.faces.values() for f in F]).max(0)]])
        _box[n] = a[:, :3].min(0), a[:, 3:].max(0)
    return _box[n]


def parts(name):
    """furniture baked into one piece: name, x, y, turn"""
    if name.startswith('Room_'):
        t = name[5:].rstrip('0123456789')
        return interior.ROOMS[t][int(name[5 + len(t):])]
    if name.startswith('Fit') and name[-1] in 'LR':
        s = 1 if name[-1] == 'L' else -1
        return [(n, x * s, y, r * s) for n, x, y, r in north.SETS[int(name[3:-1])]]
    return ()


def spots(B):
    """[(type, x, y, z of the middle, sx, sy, sz, turn)]"""
    out = []

    def add(n, x, y, z, r):
        lo, hi = size(B['P'], n)
        m, a = (lo + hi) / 2, math.radians(r)
        out.append((TYPE[n], x + math.cos(a) * m[0] - math.sin(a) * m[1], y + math.sin(a) * m[0] + math.cos(a) * m[1], z + m[2], *np.maximum(hi - lo, .6), r % 360))
    for q in B['puts']:
        n, x, y, z, r = q[:5]
        if n in TYPE:
            add(n, x, y, z, r)
        a = math.radians(r)
        for m, u, v, w in parts(n):
            if m in TYPE:
                add(m, x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v, z, r + w)
    return [tuple(float(v) if i else v for i, v in enumerate(t)) for t in out]


def reachable(B, bid, L):
    """without the ones nobody can get to. A row of school desks counts once per pair, so a class room does not bristle with prompts"""
    seen, z0 = walk.reached(B, bid)
    keep, desks = [], []
    for t in L:
        if not seen[walk.near(t[1:4], z0, max(t[4], t[5]) / 2 + 3, t[6] / 2 + 3.5)].any():
            continue
        if t[0] == 'Desk' and t[4] < 4.5:
            if any(math.dist(t[1:4], d) < 6 for d in desks):
                continue
            desks.append(t[1:4])
        keep.append(t)
    return keep
