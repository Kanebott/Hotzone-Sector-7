"""Reads mesh parts out of Roblox Studio's binary .rbxm files. Rojo 7.6.1 stops at property types newer than itself; this one skips them."""
import struct
import numpy as np


def lz4(b, size):
    o, i = bytearray(), 0
    while i < len(b):
        t = b[i]
        i += 1
        n = t >> 4
        if n == 15:
            while True:
                n += b[i]
                i += 1
                if b[i - 1] != 255:
                    break
        o += b[i:i + n]
        i += n
        if i >= len(b):
            break
        d = b[i] | b[i + 1] << 8
        i, n = i + 2, t & 15
        if n == 15:
            while True:
                n += b[i]
                i += 1
                if b[i - 1] != 255:
                    break
        for _ in range(n + 4):
            o.append(o[-d])
    assert len(o) == size
    return bytes(o)


def chunks(b):
    assert b[:8] == b'<roblox!'
    i = 32
    while i < len(b):
        kind, c, u = b[i:i + 4], *struct.unpack('<II', b[i + 4:i + 12])
        d = b[i + 16:i + 16 + (c or u)]
        i += 16 + (c or u)
        if c and d[:4] == b'\x28\xb5\x2f\xfd':
            import zstandard
            d = zstandard.ZstdDecompressor().decompress(d, max_output_size=u)
        elif c:
            d = lz4(d, u)
        yield kind.rstrip(b'\0').decode(), d


def strings(d, i, n):
    out = []
    for _ in range(n):
        k = struct.unpack('<I', d[i:i + 4])[0]
        out.append(d[i + 4:i + 4 + k])
        i += 4 + k
    return out, i


def words(d, i, n):                                          # bytes of all numbers are interleaved, highest first
    return np.frombuffer(d[i:i + 4 * n], np.uint8).reshape(4, n).T.copy().view('>u4')[:, 0].astype(np.uint32), i + 4 * n


def floats(d, i, n):
    w, i = words(d, i, n)
    return ((w >> np.uint32(1)) | (w << np.uint32(31))).astype(np.uint32).view(np.float32).astype(float), i


def vectors(d, i, n):
    A = []
    for _ in range(3):
        a, i = floats(d, i, n)
        A.append(a)
    return np.stack(A, 1), i


def turn(k):
    e = np.vstack([np.eye(3), -np.eye(3)])
    r, u = e[(k - 1) // 6], e[(k - 1) % 6]
    return np.stack([r, u, np.cross(r, u)], 1)


def numbers(d, i, n):                                        # running sums of signed numbers
    w, i = words(d, i, n)
    w = w.astype(np.int64)
    return np.cumsum((w >> 1) ^ -(w & 1)).tolist(), i


def tree(path):
    """every instance as {class, Name, parent, children, ...} with its text, links, sizes and CFrames: (position, 3 x 3)"""
    kinds, refs = {}, {}
    for kind, d in chunks(open(path, 'rb').read()):
        if kind == 'INST':
            c = struct.unpack('<I', d[:4])[0]
            (name,), i = strings(d, 4, 1)
            n = struct.unpack('<I', d[i + 1:i + 5])[0]
            kinds[c] = [{'class': name.decode(), 'parent': None, 'children': []} for _ in range(n)]
            refs.update(zip(numbers(d, i + 5, n)[0], kinds[c]))
        elif kind == 'PROP':
            L = kinds[struct.unpack('<I', d[:4])[0]]
            n = len(L)
            (p,), i = strings(d, 4, 1)
            p, t, i = p.decode(), d[i], i + 1
            if t == 1 and (p == 'Name' or p.endswith(('Id', 'Map'))):
                v = [s.decode() for s in strings(d, i, n)[0]]
            elif t == 0x22:
                src, i = words(d, i, n)
                m = struct.unpack('<I', d[i:i + 4])[0]
                u = iter(strings(d, i + 4, m)[0])
                v = [next(u).decode() if s == 2 else '' for s in src]        # 1 = link, stored doubled
            elif t == 0x0e:
                v = list(vectors(d, i, n)[0])
            elif t == 0x10:
                R = []
                for _ in range(n):
                    k, i = d[i], i + 1
                    if k:
                        R.append(turn(k))
                    else:
                        R.append(np.array(struct.unpack('<9f', d[i:i + 36])).reshape(3, 3))
                        i += 36
                v = list(zip(vectors(d, i, n)[0], R))
            else:
                continue
            for q, x in zip(L, v):
                q[p] = x
        elif kind == 'PRNT':
            n = struct.unpack('<I', d[1:5])[0]
            a, i = numbers(d, 5, n)
            b, i = numbers(d, i, n)
            for x, y in zip(a, b):
                if y in refs:
                    refs[x]['parent'] = refs[y]
                    refs[y]['children'].append(refs[x])
    return list(refs.values())


def meshparts(path):
    """[{Name, MeshId, CFrame: (position, 3 x 3), InitialSize, size}]"""
    L = [q for q in tree(path) if q['class'] == 'MeshPart']
    for q in L:
        q['MeshId'] = q.get('MeshContent') or q.get('MeshId', '')
    return L
