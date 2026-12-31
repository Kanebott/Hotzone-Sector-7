"""Where a player can walk in a block, on a 1 stud grid with the rules of check_block.py, straight from the pieces. Fast with numba (pip install numba), works without."""
import math
import numpy as np
try:
    from numba import njit
except ImportError:                                          # the same with plain numpy, some seconds slower
    njit = None

N, O, H = 1440, 720, 150


def fast(f):
    return njit(cache=True)(f) if njit else f


def turn(r):
    a = math.radians(r)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])


@fast
def fill(V, c, R, h, wedge, z0, up):
    e0 = abs(R[0, 0]) * h[0] + abs(R[0, 1]) * h[1]
    e1 = abs(R[1, 0]) * h[0] + abs(R[1, 1]) * h[1]
    for x in range(max(0, int(np.floor(c[0] - e0)) + O), min(N, int(np.ceil(c[0] + e0)) + O)):
        for y in range(max(0, int(np.floor(c[1] - e1)) + O), min(N, int(np.ceil(c[1] + e1)) + O)):
            dx, dy = x - O + .5 - c[0], y - O + .5 - c[1]
            u, v = R[0, 0] * dx + R[1, 0] * dy, R[0, 1] * dx + R[1, 1] * dy
            if abs(u) > h[0] + 1e-4 or abs(v) > h[1] + 1e-4:
                continue
            top = c[2] + h[2]
            if wedge:
                top = c[2] + h[2] * (u * up[0] / h[0] if up[0] != 0 else v * up[1] / h[1])
            for z in range(max(0, int(np.floor(c[2] - h[2] - z0))), min(V.shape[2], int(np.ceil(top - z0)) + 1)):
                if c[2] - h[2] - 1e-4 <= z + z0 + .5 <= top + 1e-4:
                    V[x, y, z] = 1


@fast
def flood(S, starts):
    seen, q, h, t = np.zeros(S.shape, np.uint8), np.empty((int(S.sum()) + 10, 3), np.int32), 0, 0
    for i in range(len(starts)):
        a, b, k = starts[i, 0], starts[i, 1], starts[i, 2]
        if not seen[a, b, k]:
            seen[a, b, k] = 1
            q[t, 0], q[t, 1], q[t, 2] = a, b, k
            t += 1
    while h < t:
        x, y, z = int(q[h, 0]), int(q[h, 1]), int(q[h, 2])
        h += 1
        for i in range(4):
            a, b = x + (1 if i == 0 else -1 if i == 1 else 0), y + (1 if i == 2 else -1 if i == 3 else 0)
            if not (0 <= a < N and 0 <= b < N):
                continue
            for k in range(min(z + 2, S.shape[2] - 1), max(0, z - 9) - 1, -1):
                if S[a, b, k]:
                    if not seen[a, b, k]:
                        seen[a, b, k] = 1
                        q[t, 0], q[t, 1], q[t, 2] = a, b, k
                        t += 1
                    break
    return seen


def fill_np(V, c, R, h, wedge, z0, up):
    e = abs(R[:2, :2]) @ h[:2]
    x0, y0 = (max(0, int(np.floor(c[i] - e[i])) + O) for i in (0, 1))
    x1, y1 = (min(N, int(np.ceil(c[i] + e[i])) + O) for i in (0, 1))
    if x0 >= x1 or y0 >= y1:
        return
    dx, dy = np.arange(x0, x1)[:, None] - O + .5 - c[0], np.arange(y0, y1)[None] - O + .5 - c[1]
    u, v = R[0, 0] * dx + R[1, 0] * dy, R[0, 1] * dx + R[1, 1] * dy
    top = c[2] + h[2] * ((u * up[0] / h[0] if up[0] != 0 else v * up[1] / h[1]) if wedge else np.ones_like(u))
    a, b = max(0, int(np.floor(c[2] - h[2] - z0))), min(V.shape[2], int(np.ceil(c[2] + h[2] - z0)) + 1)
    z = np.arange(a, b) + z0 + .5
    V[x0:x1, y0:y1, a:b] |= ((abs(u) <= h[0] + 1e-4) & (abs(v) <= h[1] + 1e-4))[..., None] & (z >= c[2] - h[2] - 1e-4) & (z <= top[..., None] + 1e-4)


def flood_np(S, starts):
    seen, Z = np.zeros(S.shape, np.uint8), S.shape[2]
    q = np.unique(starts.reshape(-1, 3), axis=0).astype(np.int64)
    seen[tuple(q.T)] = 1
    while len(q):
        new = []
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = q + (a, b, 0)
            p = p[(p[:, 0] >= 0) & (p[:, 0] < N) & (p[:, 1] >= 0) & (p[:, 1] < N)]
            k = p[:, 2:3] + np.arange(2, -10, -1)
            hit = (k >= 0) & (k < Z)
            hit &= S[p[:, :1], p[:, 1:2], np.clip(k, 0, Z - 1)]
            ok = hit.any(1)
            p, k = p[ok], k[ok, hit[ok].argmax(1)]
            go = seen[p[:, 0], p[:, 1], k] == 0
            g = np.column_stack([p[go, :2], k[go]])
            seen[tuple(g.T)] = 1
            new.append(g)
        q = np.unique(np.concatenate(new), axis=0)
    return seen


if njit is None:
    fill, flood = fill_np, flood_np


def standable(B, bid):
    """grid of cells with a floor and room for a player; doors count as open"""
    z0 = -50 if bid == 'Sewers' else -24
    V = np.zeros((N, N, H), np.uint8 if njit else bool)
    for n, x, y, z, r, g, *_ in B['puts']:
        if g == 'Doors':
            continue
        p, R = B['P'][n], turn(r)
        col = [c[:6] for c in p.col]
        if g == 'Containers' and col:
            b = np.array(col)
            col = [(*b[:, :3].min(0), *b[:, 3:].max(0))]
        for c, up in [(c, None) for c in col] + list(p.ramps):
            lo, hi, a = np.array(c[:3], float), np.array(c[3:6], float), math.radians(up or 0)
            fill(V, R @ ((lo + hi) / 2) + (x, y, z), R, np.maximum((hi - lo) / 2, .025), up is not None, z0, np.array([round(math.cos(a)), round(math.sin(a))], float))
    V = V.astype(bool)
    W = V.copy()
    W[1:] |= V[:-1]
    W[:-1] |= V[1:]
    W[:, 1:] |= V[:, :-1]
    W[:, :-1] |= V[:, 1:]
    room = ~V[:, :, :H - 6] & ~V[:, :, 1:H - 5]
    for k in range(2, 5):
        room &= ~W[:, :, k:k + H - 6]
    S = np.zeros((N, N, H), bool)
    S[:, :, 1:H - 6] = room[:, :, 1:] & V[:, :, :H - 7]
    return S, z0


def near(p, z0, r=2.5, up=5):
    return tuple(slice(max(0, int(a)), int(b) + 1) for a, b in ((p[0] + O - r, p[0] + O + r), (p[1] + O - r, p[1] + O + r), (p[2] - z0 - up, p[2] - z0 + up)))


def reached(B, bid):
    """cells a player gets to from the spawns"""
    S, z0 = standable(B, bid)
    L = []
    for m in B['marks']:
        if m[0] == 'PlayerSpawns':
            w = near(m[2:5], z0, 1, 2)
            z = np.argwhere(S[w])
            if len(z):
                L.append(z[0] + [a.start for a in w])
    return flood(S, np.array(L, np.int32)), z0
