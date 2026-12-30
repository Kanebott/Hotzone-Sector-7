"""Stand-in for skimage's marching_cubes, for Blender's own Python, which has numpy only: surface nets with the same call and result."""
import numpy as np


def marching_cubes(D, level=0.):
    D = np.asarray(D, 'f4') - level
    inside = D < 0
    n = np.array(D.shape)
    total, count = np.zeros((*(n - 1), 3), 'f4'), np.zeros(n - 1, 'i2')
    cross = []
    for ax in range(3):
        a = tuple(slice(0, -1) if i == ax else slice(None) for i in range(3))
        b = tuple(slice(1, None) if i == ax else slice(None) for i in range(3))
        I = np.argwhere(inside[a] != inside[b])
        J = I.copy()
        J[:, ax] += 1
        d0, d1 = D[tuple(I.T)], D[tuple(J.T)]
        p = I.astype('f4')
        p[:, ax] += d0 / (d0 - d1)
        u, v = (ax + 1) % 3, (ax + 2) % 3
        cells, good = [], np.ones(len(I), bool)
        for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):                 # the four cells round this edge
            c = I.copy()
            c[:, u] -= du
            c[:, v] -= dv
            ok = ((c >= 0) & (c < n - 1)).all(1)
            good &= ok
            np.add.at(total, tuple(c[ok].T), p[ok])
            np.add.at(count, tuple(c[ok].T), 1)
            cells.append(c)
        cross.append((np.stack(cells, 1)[good], d0[good] < 0))
    use = count > 0
    idx = np.full(n - 1, -1, 'i8')
    idx[use] = np.arange(use.sum())
    P = total[use] / count[use][:, None]
    F = []
    for c, flip in cross:
        q = idx[c[..., 0], c[..., 1], c[..., 2]]
        q[flip] = q[flip][:, ::-1]
        F += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return P, np.concatenate(F), None, None
