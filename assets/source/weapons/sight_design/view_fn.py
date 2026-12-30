import math
from mathutils import Matrix
K=3.57/1000
GAME=Matrix(((0,-1,0,0),(0,0,1,0),(-1,0,0,0),(0,0,0,1)))@Matrix.Scale(K,4)
def pose(x,y,z,p,w,r):
    a,b,c=(math.radians(v) for v in (p,w,r))
    return Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'X')@Matrix.Rotation(b,4,'Y')@Matrix.Rotation(c,4,'Z')
