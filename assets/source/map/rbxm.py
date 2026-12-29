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


def meshparts(path):
    """[{Name, MeshId, CFrame: (position, 3 x 3), InitialSize, size}]"""
    kinds, out = {}, {}
    for kind, d in chunks(open(path, 'rb').read()):
        if kind == 'INST':
            c = struct.unpack('<I', d[:4])[0]
            (name,), i = strings(d, 4, 1)
            kinds[c] = name.decode(), struct.unpack('<I', d[i + 1:i + 5])[0]
        elif kind == 'PROP':
            c = struct.unpack('<I', d[:4])[0]
            cls, n = kinds[c]
            if cls != 'MeshPart':
                continue
            (p,), i = strings(d, 4, 1)
            p, t, i = p.decode(), d[i], i + 1
            if t == 1 and p in ('Name', 'MeshId'):
                v = [s.decode() for s in strings(d, i, n)[0]]
            elif t == 0x22 and p in ('MeshContent', 'MeshId'):
                src, i = words(d, i, n)
                m = struct.unpack('<I', d[i:i + 4])[0]
                u = iter(strings(d, i + 4, m)[0])
                v = [next(u).decode() if s == 2 else '' for s in src]        # 1 = link, stored doubled
            elif t == 0x0e and p in ('InitialSize', 'size'):
                v = list(vectors(d, i, n)[0])
            elif t == 0x10 and p == 'CFrame':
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
            for q, x in zip(out.setdefault(c, [{} for _ in range(n)]), v):
                q['MeshId' if p == 'MeshContent' else p] = x
    return [q for L in out.values() for q in L]
