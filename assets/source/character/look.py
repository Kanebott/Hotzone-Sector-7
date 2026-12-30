"""python look.py <folder> [pose]: pictures of the baked game meshes, with "pose" a running step that shows gaps in the joints"""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import bpy
from mathutils import Matrix, Vector as V
bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', 'Outfit.blend'))
import survivor as sv
import joints
folder = sys.argv[1]
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
for o in O.values():
    o.hide_render = False
    for m in o.data.materials:
        m.use_backface_culling = False
if 'pose' in sys.argv:
    A = dict(RightShoulder=-50, RightElbow=-60, LeftShoulder=45, LeftElbow=-50, RightHip=40, RightKnee=50, LeftHip=-50, LeftKnee=70, Waist=-6)
    W = {None: Matrix()}
    for n, (up, joint, at) in joints.TREE.items():
        c = Matrix.Translation(V(at))
        W[n] = W.get(up, Matrix()) @ c @ Matrix.Rotation(math.radians(A.get(joint, 0)), 4, 'X') @ c.inverted()
        O[n].matrix_world = W[n]
    for n in O:
        if n.startswith('Face'):
            O[n].matrix_world = W['Head']
sv.studio((480, 800), 20)


def face(n):
    for q in O:
        if q.startswith('Face'):
            O[q].hide_render = q != n


t = 'pose_' if 'pose' in sys.argv else 'game_'
if 'pose' in sys.argv:
    face('FaceT2'), sv.shoot(os.path.join(folder, t + '1.png'), -60), sv.shoot(os.path.join(folder, t + '2.png'), 130)
else:
    for i, (f, a) in enumerate((('FaceRag', -24), ('FaceRag', 152))):
        face(f), sv.shoot(os.path.join(folder, t + '%d.png' % i), a)
    bpy.context.scene.render.resolution_x = 520
    bpy.context.scene.render.resolution_y = 520
    for f in ('FaceRag', 'FaceT1', 'FaceT2', 'FaceT3'):
        face(f), sv.shoot(os.path.join(folder, t + f + '.png'), 22, (0, 0, -.9), 11, 70, .3)
