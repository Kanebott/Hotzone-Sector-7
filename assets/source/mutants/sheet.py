"""blender -b --python sheet.py -- out.jpg columns a.jpg b.jpg ... : pictures side by side"""
import sys
import bpy
import numpy as np
out, cols, *fs = sys.argv[sys.argv.index('--') + 1:]
I = []
for f in fs:
    m = bpy.data.images.load(f)
    I.append(np.array(m.pixels[:], np.float32).reshape(m.size[1], m.size[0], 4)[::-1])
cols, H = int(cols), max(i.shape[0] for i in I)
I = [np.pad(i, ((0, H - i.shape[0]), (0, 0), (0, 0))) for i in I]
rows = [np.concatenate(I[k:k + cols], 1) for k in range(0, len(I), cols)]
W = max(r.shape[1] for r in rows)
A = np.concatenate([np.pad(r, ((0, 0), (0, W - r.shape[1]), (0, 0))) for r in rows], 0)[::-1]
A[..., 3] = 1
m = bpy.data.images.new('S', A.shape[1], A.shape[0])
m.pixels.foreach_set(A.ravel().astype(np.float32))
m.filepath_raw, m.file_format = out, 'JPEG'
m.save(quality=88)
