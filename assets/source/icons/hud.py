"""python hud.py [-- Name ...] : renders the touch button pictures of the HUD with bpy. Output: HZ_OUT or ./out."""
import bpy, math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as r
from mathutils import Matrix, Vector

def scene_objects():
    return set(bpy.context.scene.objects)

def place(objs, matrix):
    bpy.context.view_layer.update()
    for o in objs: o.matrix_world = matrix @ o.matrix_world
    bpy.context.view_layer.update()

def bounds(objs):
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
    return Vector(map(min,zip(*pts))), Vector(map(max,zip(*pts)))

def gun(name, length, at, pitch=0.0):
    """A game weapon, muzzle to the right. Import it before building anything else."""
    before=scene_objects(); r.weapon(name); objs=list(scene_objects()-before)
    lo,hi=bounds(objs); mid=(lo+hi)/2; k=length/max(hi-lo)
    place(objs, Matrix.Translation(at) @ Matrix.Rotation(-pitch,4,'Y') @ Matrix.Rotation(-math.pi/2,4,'Z') @ Matrix.Scale(k,4) @ Matrix.Translation(-mid))
    return objs

def cloth(m, parts, folds=0.035, name='body'):
    """Melts tapered pieces [(a,ra,b,rb)] into one creased garment."""
    objs=[]
    for a,ra,b,rb in parts:
        a=Vector(a); b=Vector(b); d=b-a
        bpy.ops.mesh.primitive_cone_add(radius1=ra,radius2=rb,depth=d.length,location=(a+b)/2,vertices=32)
        o=bpy.context.object; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); objs.append(o)
        for p,rad in ((a,ra),(b,rb)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=rad,location=p); objs.append(bpy.context.object)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join()
    o=bpy.context.object; o.name=name
    md=o.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=0.03; md.use_smooth_shade=True
    tex=bpy.data.textures.new('f','CLOUDS'); tex.noise_scale=0.22; tex.noise_depth=1
    dm=o.modifiers.new('d','DISPLACE'); dm.texture=tex; dm.strength=folds; dm.mid_level=0.5; dm.texture_coords='GLOBAL'
    o.data.materials.clear(); o.data.materials.append(m)
    return o

def strap(m, pts, rad=0.04):
    return r.tube(m,[tuple(p) for p in pts],rad)

def head(n, at, tilt):
    before=scene_objects()
    r.sph(n.black,0.25,(0,0,0),(1,0.95,1.08))
    for sy in (-0.1,0.1):
        r.tor(n.steel,0.085,0.022,(0.225,sy,0.03),(0,math.pi/2,0)); r.sph(n.glass,0.08,(0.215,sy,0.03),(0.5,1,1))
    r.cyl(n.rubber,0.11,0.14,(0.26,0,-0.13),(0,math.pi/2,0),0.025)
    r.cyl(n.steel,0.085,0.05,(0.34,0,-0.13),(0,math.pi/2,0),0.012)
    for i in range(3): r.tor(n.black,0.03+i*0.022,0.006,(0.368,0,-0.13),(0,math.pi/2,0))
    mid=scene_objects()
    r.helmet()
    helm=list(scene_objects()-mid)
    place(helm, Matrix.Translation((0,0,0.11)) @ Matrix.Rotation(math.pi/2,4,'Z') @ Matrix.Scale(0.32,4))
    place(list(scene_objects()-before), Matrix.Translation(at) @ Matrix.Rotation(tilt,4,'Y'))

def boot(n, ankle, toe_dir):
    a=Vector(ankle); t=Vector(toe_dir).normalized(); up=Vector((-t.z,0,t.x))
    if up.z<0: up=-up
    cloth(n.leather,[(a+up*0.14,0.14,a-up*0.02,0.15),(a-up*0.03,0.14,a+t*0.3-up*0.06,0.11)],0.01,'boot')
    ang=-math.atan2(t.z,t.x)
    r.box(n.rubber,(0.62,0.32,0.09),a+t*0.12-up*0.17,(0,ang,0),bev=0.035)
    for i in range(5): r.box(n.black,(0.06,0.33,0.05),a+t*(-0.12+i*0.12)-up*0.22,(0,ang,0),bev=0.012)
    for i in range(3):
        p=a+up*(0.13-i*0.06)+t*(0.09+i*0.05)
        r.tube(n.tan,[(p.x,-0.15,p.z),(p.x+0.03,-0.17,p.z-0.01),(p.x+0.06,-0.14,p.z-0.02)],0.014)

def soldier(n, chest, hip, neck, tilt, arms, legs):
    """Side view, facing right. arms and legs: [(elbow, hand)] and [(knee, ankle, toe direction)], near side first."""
    V=Vector; chest=V(chest); hip=V(hip)
    spine=(chest-hip).normalized(); front=V((spine.z,0,-spine.x))
    cloth(n.olive,[(hip,0.25,(chest+hip)/2,0.25),((chest+hip)/2,0.26,chest,0.31)],0.06)
    for i,(elbow,hand) in enumerate(arms):
        y=-0.3 if i==0 else 0.3; s=chest+spine*0.08+V((0,y,0)); e=V((elbow[0],y*1.1,elbow[1])); h=V((hand[0],y*0.45,hand[1]))
        cloth(n.olive,[(s,0.17,e,0.12),(e,0.125,e.lerp(h,0.82),0.09)],0.045)
        cloth(n.black,[(e.lerp(h,0.86),0.085,h+(h-e).normalized()*0.06,0.085)],0.012,'glove')
        r.tor(n.olive2,0.095,0.03,e.lerp(h,0.82),(0,math.atan2((h-e).x,(h-e).z),0))
    for i,(knee,ankle,toe) in enumerate(legs):
        y=-0.16 if i==0 else 0.18; k=V((knee[0],y*1.15,knee[1])); a=V((ankle[0],y*1.15,ankle[1]))
        cloth(n.khaki,[(hip+V((0,y,0)),0.21,k,0.15),(k,0.15,a.lerp(k,0.12),0.12)],0.05)
        boot(n,a,(toe[0],0,toe[1]))
        r.sph(n.black,0.12,(k.x+0.07,y*1.15-0.08,k.z+0.02),(0.9,0.9,1.15))
        r.tor(n.olive2,0.155,0.03,k.lerp(hip,0.14),(0,math.atan2((hip-k).x,(hip-k).z),0))
    # plate carrier with pouches, belt and pack, all turned with the spine
    before=scene_objects()
    r.box(n.olive2,(0.5,0.66,0.56),(0.02,0,0),bev=0.14)
    for i in range(3):
        r.box(n.tan,(0.13,0.17,0.27),(0.29,-0.21+i*0.21,-0.13),bev=0.03)
        r.box(n.olive,(0.14,0.18,0.08),(0.3,-0.21+i*0.21,0.02),bev=0.025); r.sph(n.brass,0.018,(0.375,-0.21+i*0.21,0.01))
    for z in (0.17,0.08,-0.01): r.box(n.black,(0.4,0.02,0.035),(0,-0.336,z),bev=0.008)
    r.box(n.tan,(0.22,0.14,0.22),(0.02,-0.38,-0.14),bev=0.05)
    r.cyl(n.black,0.06,0.2,(0.2,-0.3,0.2)); r.cyl(n.black,0.012,0.3,(0.2,-0.3,0.4))
    r.box(n.khaki,(0.34,0.56,0.66),(-0.38,0,0.04),bev=0.13)
    r.box(n.khaki,(0.14,0.4,0.3),(-0.56,0,-0.1),bev=0.06)
    r.cyl(n.olive,0.13,0.64,(-0.37,0,0.45),(math.pi/2,0,0),0.04)
    for sy in (-0.18,0.18): r.tor(n.black,0.135,0.02,(-0.37,sy,0.45),(math.pi/2,0,0))
    ang=math.atan2(spine.x,spine.z)
    place(list(scene_objects()-before), Matrix.Translation(chest.lerp(hip,0.22)) @ Matrix.Rotation(ang,4,'Y'))
    before=scene_objects()
    r.cyl(n.black,0.265,0.12,(0,0,0),bev=0.02,v=32)
    for x,y in ((0.2,-0.2),(-0.05,-0.29),(-0.24,-0.14)): r.box(n.olive2,(0.14,0.12,0.18),(x,y,-0.04),bev=0.03)
    place(list(scene_objects()-before), Matrix.Translation(hip+spine*0.08) @ Matrix.Rotation(ang,4,'Y'))
    for y in (-0.25,0.25):
        strap(n.black,[V((0,y,0))+chest+spine*0.0+front*0.24, V((0,y,0))+chest+spine*0.28+front*0.05, V((0,y,0))+chest+spine*0.12-front*0.3],0.045)
    head(n,neck,tilt)

def mats():
    n=r.M()
    n.glass=r.mat('glass','1a2a30','35525c',0.08,0.6,4,0.02,20)
    n.green=r.mat('green','0b2a14','11381c',0.3,0.0,6,0.02,20)
    n.glow=r.mat('glow','6dff8a','a8ffb8',0.4,0,4,0,20,emit='7dff96',estr=2.5)
    n.redglow=r.mat('redglow','ff3a28','ff5a40',0.4,0,4,0,20,emit='ff3a28',estr=4.0)
    n.copper=r.mat('copper','7a3f22','b86a3a',0.3,0.95,12,0.1,40)
    return n

def run():
    gun('AssaultRifle',2.0,(0.45,-0.52,0.72),math.radians(28))
    n=mats()
    soldier(n,(0.26,0,0.82),(-0.12,0,0.14),(0.5,0,1.34),math.radians(10),
        [((0.3,0.34),(0.72,0.72)),((0.72,0.56),(1.02,0.98))],
        [((0.55,-0.18),(0.52,-0.95),(1,0)),((-0.5,-0.46),(-1.18,-0.3),(0.2,-1))])

def duck():
    gun('AssaultRifle',2.1,(0.98,-0.14,0.6))
    n=mats()
    soldier(n,(0.02,0,0.42),(-0.3,0,-0.24),(0.24,0,0.9),math.radians(8),
        [((0.2,0.1),(0.64,0.42)),((0.7,0.2),(1.18,0.5))],
        [((0.5,-0.24),(0.42,-0.92),(1,0)),((-0.02,-0.94),(-0.74,-0.88),(-0.15,-1))])

def aim():
    """A rifle scope with a lit reticle."""
    n=mats(); X=(0,math.pi/2,0)
    def tube_(m,R,d,x,bev=0.04): return r.cyl(m,R,d,(x,0,0),X,bev,64)
    tube_(n.gun,0.29,2.1,0)
    tube_(n.gun,0.5,0.62,1.2,0.06); tube_(n.black,0.53,0.14,1.5); tube_(n.glass,0.43,0.03,1.58,0)
    tube_(n.gun,0.46,0.6,-1.2,0.06); tube_(n.black,0.5,0.16,-1.45); tube_(n.glass,0.39,0.02,-1.54,0)
    for x in (-0.95,-0.86,-0.77): r.tor(n.black,0.462,0.026,(x,0,0),X)
    for x in (0.95,1.34): r.tor(n.brass,0.505,0.014,(x,0,0),X)
    r.tor(n.steel,0.41,0.02,(-1.54,0,0),X)
    r.box(n.redglow,(0.012,0.6,0.016),(-1.56,0,0),bev=0); r.box(n.redglow,(0.012,0.016,0.6),(-1.56,0,0),bev=0)
    r.tor(n.redglow,0.14,0.01,(-1.562,0,0),X)
    r.box(n.gun,(0.42,0.44,0.44),(0,0,0),bev=0.09)
    for rot,loc in (((0,0,0),(0,0,0.38)),((math.pi/2,0,0),(0,-0.38,0))):
        axis=Vector(loc).normalized()
        r.cyl(n.black,0.19,0.26,loc,rot,0.025); r.cyl(n.steel,0.215,0.1,tuple(Vector(loc)+axis*0.17),rot,0.02)
        for i in range(24):
            a=i/24*math.tau; u=axis.orthogonal().normalized(); v=axis.cross(u)
            r.cyl(n.gun,0.018,0.1,tuple(Vector(loc)+axis*0.17+(u*math.cos(a)+v*math.sin(a))*0.215),rot,0.004,8)
        r.sph(n.redglow,0.035,tuple(Vector(loc)+axis*0.23))
    for x in (-0.55,0.55):
        r.tor(n.black,0.31,0.085,(x,0,0),X,(1,1,1))
        r.box(n.black,(0.2,0.3,0.34),(x,0,-0.44),bev=0.04)
        for y in (-0.33,0.33): r.cyl(n.steel,0.04,0.06,(x,y,0),(math.pi/2,0,0),0.008,6)
    r.box(n.black,(1.7,0.4,0.14),(0,0,-0.64),bev=0.025)
    for i in range(11): r.box(n.gun,(0.08,0.46,0.07),(-0.75+i*0.15,0,-0.73),bev=0.012)

def bag():
    """A loaded raid pack."""
    n=mats(); r.backpack(3)
    for z in (0.62,0.42,-0.02):
        r.box(n.olive2,(1.24,0.05,0.09),(0,-0.62 if z<0 else -0.47,z),bev=0.02)
        for i in range(7): r.box(n.black,(0.025,0.02,0.11),(-0.52+i*0.173,-0.65 if z<0 else -0.5,z),bev=0.006)
    for sx in (-0.42,0.42):
        strap(n.black,[(sx,-0.2,1.32),(sx,-0.52,1.05),(sx,-0.54,0.2),(sx,-0.74,-0.05),(sx,-0.74,-0.95),(sx,-0.45,-1.2)],0.055)
        r.box(n.steel,(0.2,0.1,0.14),(sx,-0.8,-0.22),bev=0.025); r.box(n.black,(0.12,0.12,0.06),(sx,-0.82,-0.22),bev=0.01)
    r.box(n.red,(0.42,0.04,0.42),(0,-0.83,-0.55),bev=0.03); r.cross(n,0,-0.86,-0.55,0.3,n.white)
    r.cyl(n.khaki,0.3,1.9,(0,-0.02,1.62),(0,math.pi/2,0),0.1)
    for sx in (-0.55,0.55): r.tor(n.leather,0.305,0.045,(sx,-0.02,1.62),(0,math.pi/2,0))
    r.cyl(n.olive,0.26,0.8,(-1.34,-0.45,-0.35),bev=0.1); r.cyl(n.black,0.14,0.16,(-1.34,-0.45,0.14),bev=0.03)

def ping():
    """A field radio with its scope lit."""
    n=mats()
    r.box(n.olive,(1.15,0.55,1.75),(0,0,0),bev=0.13)
    r.box(n.olive2,(1.22,0.45,0.3),(0,0,-0.78),bev=0.09); r.box(n.olive2,(1.22,0.45,0.22),(0,0,0.82),bev=0.07)
    for x in (-0.48,0.48):
        for z in (-0.78,0.82): r.cyl(n.steel,0.045,0.05,(x,-0.29,z),(math.pi/2,0,0),0.008,6)
    r.box(n.black,(0.92,0.08,0.74),(0,-0.28,0.3),bev=0.04); r.box(n.green,(0.8,0.04,0.62),(0,-0.32,0.3),bev=0.02)
    for R in (0.09,0.18,0.27): r.tor(n.glow,R,0.007,(0,-0.345,0.3),(math.pi/2,0,0))
    r.box(n.glow,(0.54,0.01,0.008),(0,-0.345,0.3),bev=0); r.box(n.glow,(0.008,0.01,0.54),(0,-0.345,0.3),bev=0)
    r.prism(n.glow,[(0,0.3),(0.21,0.47),(0.14,0.53)],0.015,0,-0.345)
    r.sph(n.redglow,0.04,(0.16,-0.35,0.22))
    for i in range(6): r.box(n.black,(0.56,0.06,0.04),(-0.13,-0.29,-0.22-i*0.085),bev=0.012)
    for z in (-0.3,-0.56):
        r.cyl(n.black,0.11,0.12,(0.36,-0.32,z),(math.pi/2,0,0),0.025); r.box(n.white,(0.02,0.02,0.08),(0.36,-0.39,z+0.03),bev=0)
    r.box(n.rubber,(0.16,0.3,0.6),(-0.64,0,0.15),bev=0.05)
    r.cyl(n.black,0.15,0.3,(-0.28,0,1.04),bev=0.03)
    for i in range(12): r.box(n.gun,(0.025,0.02,0.22),(-0.28+0.15*math.sin(i/12*math.tau),-0.15*math.cos(i/12*math.tau),1.08),(0,0,i/12*math.tau),0.005)
    r.cyl(n.steel,0.1,0.2,(0.3,0,1.02),bev=0.02); r.cyl(n.black,0.055,1.1,(0.3,0,1.6))
    for i in range(7): r.tor(n.gun,0.075,0.022,(0.3,0,1.15+i*0.055))
    r.sph(n.redglow,0.075,(0.3,0,2.18))
    for R in (0.34,0.56):
        for side in (1,-1):
            r.tube(n.glow,[(0.3+side*R*math.cos(a),0,2.18+R*math.sin(a)) for a in [math.radians(v) for v in (-40,-20,0,20,40)]],0.035)

def bolt():
    """The thrown bolt: nut screwed on, a strip of rag tied round it."""
    n=mats()
    before=scene_objects()
    r.cyl(n.steel,0.7,0.46,(0,0,1.05),bev=0.09,v=6); r.cyl(n.steel,0.52,0.08,(0,0,1.3),bev=0.03); r.cyl(n.gun,0.52,0.12,(0,0,0.76))
    r.text(n.gun,'8.8',0.34,(0,0,1.345),(0,0,0),0.015)
    r.cyl(n.steel,0.33,2.1,(0,0,-0.3),bev=0.05)
    for i in range(15): r.tor(n.steel,0.335,0.045,(0,0,-0.2-i*0.075),(0.06,0,0))
    r.cyl(n.gun,0.56,0.32,(0,0,-0.72),bev=0.07,v=6); r.tor(n.steel,0.4,0.035,(0,0,-0.55))
    for z in (0.34,0.46,0.58): r.tor(n.cloth,0.36,0.075,(0,0,z),(0.12,0.05,0))
    r.sph(n.cloth,0.17,(-0.36,-0.14,0.46),(1,1,1.2))
    for dz,dy in ((0.0,-0.14),(-0.34,-0.08)):
        o=r.prism(n.white,[(-0.3,0.55),(-0.8,0.5+dz),(-1.15,0.12+dz),(-1.6,0.16+dz),(-1.45,-0.02+dz),(-1.66,-0.2+dz),(-1.05,-0.14+dz),(-0.7,0.2+dz),(-0.32,0.34)],0.04,0.012,dy)
    place(list(scene_objects()-before), Matrix.Rotation(math.radians(40),4,'Y'))

def round_(n,at,length=1.0,tilt=0.0):
    """One rifle cartridge standing on `at`."""
    before=scene_objects()
    r.cyl(n.brass,0.2,0.08,(0,0,0.04),bev=0.012); r.cyl(n.gun,0.16,0.08,(0,0,0.12)); r.cyl(n.brass,0.2,1.0,(0,0,0.66),bev=0.02)
    bpy.ops.mesh.primitive_cone_add(radius1=0.2,radius2=0.14,depth=0.18,location=(0,0,1.25),vertices=48); r.done(bpy.context.object,n.brass,0.008)
    r.cyl(n.brass,0.14,0.2,(0,0,1.43),bev=0.008)
    for z in (1.4,1.5): r.tor(n.gun,0.14,0.008,(0,0,z))
    r.prism(n.copper,[(-0.135,1.52),(0.135,1.52),(0.125,1.72),(0.09,1.95),(0.035,2.13),(-0.035,2.13),(-0.09,1.95),(-0.125,1.72)],0.22,0.1,0)
    r.tor(n.steel,0.085,0.012,(0,0,0.0))
    place(list(scene_objects()-before), Matrix.Translation(at) @ Matrix.Rotation(tilt,4,'Y') @ Matrix.Scale(length,4))

def reload():
    """A loaded magazine inside two turning arrows."""
    n=mats(); before=scene_objects(); r.magazine()
    for i in range(3):
        r.cyl(n.brass,0.085,0.5,(-0.02-i*0.012,0.02,1.24+i*0.14),(0,math.pi/2,0),0.02)
        r.sph(n.copper,0.075,(0.3-i*0.012,0.02,1.24+i*0.14),(1.9,1,1))
    for x in (-0.3,0.3): r.box(n.gun,(0.07,0.34,0.3),(x,0,1.27),bev=0.02)
    lo,hi=bounds(list(scene_objects()-before)); cx,cz=(lo.x+hi.x)/2,(lo.z+hi.z)/2
    R=(hi.z-lo.z)*0.66; w=R*0.1
    for a0 in (18,198):
        angles=[math.radians(a0+i*9) for i in range(15)]
        pts=[(cx+R*math.cos(a),-0.1,cz+R*math.sin(a)) for a in angles]
        r.tube(n.gold,pts,w)
        a=angles[-1]; t=(-math.sin(a),math.cos(a)); o=(math.cos(a),math.sin(a)); ex,ez=pts[-1][0],pts[-1][2]
        r.prism(n.gold,[(ex+o[0]*w*3,ez+o[1]*w*3),(ex+t[0]*w*4.5,ez+t[1]*w*4.5),(ex-o[0]*w*3,ez-o[1]*w*3)],w*2,0.02,-0.1)

def fire():
    """Three cartridges over a gun sight."""
    n=mats(); Y=(math.pi/2,0,0)
    r.tor(n.steel,1.28,0.085,(0,0.5,0),Y); r.tor(n.white,0.98,0.022,(0,0.5,0),Y)
    for i in range(36):
        a=i/36*math.tau; big=i%9==0
        r.box(n.white,(0.03,0.03,0.18 if big else 0.09),(1.12*math.sin(a),0.42,1.12*math.cos(a)),(0,a,0),0.006)
    for i in range(4):
        a=i*math.pi/2; r.box(n.steel,(0.14,0.14,0.55),(1.45*math.sin(a),0.5,1.45*math.cos(a)),(0,a,0),0.04)
    for tilt,x,y,k in ((-0.36,-0.2,0.1,0.93),(0.36,0.2,0.1,0.93),(0,0,-0.15,1.05)):
        round_(n,(x,y,-1.05),k,tilt)

def heart():
    n=mats(); red=r.mat('blood','7a1612','b8302a',0.35,0.2,7,0.2,40)
    pts=[]
    for i in range(48):
        t=i/48*math.tau
        pts.append((16*math.sin(t)**3/13, (13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/13))
    r.prism(red,pts,0.55,bev=0.22)
    r.tube(n.white,[(-1.05,-0.34,0.05),(-0.45,-0.34,0.05),(-0.22,-0.34,0.5),(0.08,-0.34,-0.45),(0.3,-0.34,0.05),(1.05,-0.34,0.05)],0.05)

def rad():
    """A radiation plate."""
    n=mats(); Y=(math.pi/2,0,0); yellow=r.mat('warnyellow','a8801c','d9ac30',0.45,0.4,8,0.2,40)
    r.cyl(yellow,1.0,0.3,(0,0,0),Y,0.08,64); r.tor(n.gun,1.0,0.08,(0,-0.14,0),Y)
    for k in range(3):
        a0=math.radians(90+k*120-30)
        pts=[(0.3*math.cos(a0+math.radians(i*10)),0.3*math.sin(a0+math.radians(i*10))) for i in range(7)]
        pts+=[(0.78*math.cos(a0+math.radians(i*10)),0.78*math.sin(a0+math.radians(i*10))) for i in range(6,-1,-1)]
        r.prism(n.black,pts,0.08,bev=0.012,y=-0.17)
    r.cyl(n.black,0.17,0.1,(0,-0.18,0),Y,0.02)
    for i in range(4):
        a=math.radians(45+i*90); r.cyl(n.steel,0.06,0.08,(0.86*math.cos(a),-0.17,0.86*math.sin(a)),Y,0.015,6)

def weight():
    """A cast iron weight."""
    n=mats()
    r.prism(n.gun,[(-0.95,-0.9),(0.95,-0.9),(0.62,0.55),(-0.62,0.55)],0.75,bev=0.14)
    r.tor(n.gun,0.36,0.13,(0,0,0.72),(math.pi/2,0,0))
    r.box(n.steel,(1.5,0.8,0.16),(0,0,-0.9),bev=0.05)
    r.text(n.white,'KG',0.55,(0,-0.4,-0.2))

def shield():
    """Safe from other players."""
    n=mats(); green=r.mat('shieldg','2f4a26','557d42',0.5,0.3,7,0.3,45)
    def outline(k): return [(x*k,z*k) for x,z in ((-0.95,0.85),(0,1.12),(0.95,0.85),(0.86,-0.12),(0.52,-0.74),(0,-1.15),(-0.52,-0.74),(-0.86,-0.12))]
    r.prism(n.steel,outline(1.0),0.3,bev=0.07); r.prism(green,outline(0.83),0.16,bev=0.04,y=-0.16)
    r.tube(n.white,[(-0.42,-0.29,0.05),(-0.12,-0.29,-0.3),(-0.1,-0.29,-0.3),(0.46,-0.29,0.4)],0.11)
    for x,z in ((-0.8,0.74),(0.8,0.74),(0,-0.98)): r.sph(n.brass,0.07,(x,-0.17,z))

def exit_():
    """A burning signal flare on a marker pole."""
    n=mats(); flag=r.mat('flag','8a2018','c8453f',0.8,0,9,0.6,40)
    r.cyl(n.steel,0.07,2.4,(-0.7,0,0)); r.sph(n.brass,0.13,(-0.7,0,1.25))
    verts=[]; faces=[]; nx,nz=24,12
    for i in range(nx+1):
        for j in range(nz+1):
            u=i/nx; x=-0.66+u*1.7; z=1.12-j/nz*(1.0-0.35*u)-0.1*u
            verts.append((x,0.16*math.sin(u*8)*u,z))
    for i in range(nx):
        for j in range(nz):
            a=i*(nz+1)+j; faces.append((a,a+nz+1,a+nz+2,a+1))
    me=bpy.data.meshes.new('f'); me.from_pydata(verts,[],faces)
    o=bpy.data.objects.new('f',me); bpy.context.collection.objects.link(o); r.done(o,flag)
    for p in (0.45,0.0): r.cyl(n.white,0.09,0.1,(-0.7,0,p-0.5),bev=0.01)
    r.cyl(n.gun,0.34,0.14,(-0.7,0,-1.22),bev=0.04)

def clock():
    """A field stopwatch."""
    n=mats(); Y=(math.pi/2,0,0)
    r.cyl(n.steel,1.0,0.42,(0,0,0),Y,0.12,64); r.cyl(n.white,0.82,0.06,(0,-0.22,0),Y,0.01,64); r.tor(n.brass,0.86,0.05,(0,-0.23,0),Y)
    for i in range(60):
        a=i/60*math.tau; big=i%5==0
        r.box(n.black,(0.035 if big else 0.015,0.02,0.15 if big else 0.07),(0.7*math.sin(a),-0.26,0.7*math.cos(a)),(0,a,0),0)
    r.box(n.black,(0.07,0.03,0.52),(0.13,-0.29,0.2),(0,0.6,0),0.012); r.box(n.red,(0.03,0.03,0.68),(-0.2,-0.3,-0.2),(0,0.8,0),0.008)
    r.cyl(n.black,0.08,0.1,(0,-0.31,0),Y,0.015)
    r.cyl(n.steel,0.16,0.3,(0,0,1.13),bev=0.04); r.cyl(n.gun,0.24,0.18,(0,0,1.32),bev=0.04); r.tor(n.steel,0.22,0.05,(0,0,1.5),Y)
    r.cyl(n.gun,0.12,0.3,(0.72,0,0.82),(0,0.72,0),0.03)

def crate():
    """The relief crate."""
    n=mats()
    r.box(n.olive,(2.1,1.3,1.2),(0,0,0),bev=0.08); r.box(n.olive2,(2.2,1.4,0.26),(0,0,0.7),bev=0.07)
    for x in (-0.82,0.82):
        r.box(n.gun,(0.14,1.44,1.52),(x,0,0.08),bev=0.035)
        for z in (-0.4,0.1,0.55): r.sph(n.steel,0.05,(x,-0.73,z))
    r.box(n.steel,(0.26,0.1,0.34),(0,-0.72,0.46),bev=0.035)
    r.box(n.white,(0.66,0.04,0.66),(0,-0.67,-0.08),bev=0.03); r.cross(n,0,-0.7,-0.08,0.46,n.red)

def warn():
    n=mats(); yellow=r.mat('warnyellow2','b07a18','e0a830',0.45,0.3,8,0.2,40)
    r.prism(n.black,[(-1.3,-0.85),(1.3,-0.85),(0,1.4)],0.3,bev=0.12)
    r.prism(yellow,[(-1.02,-0.68),(1.02,-0.68),(0,1.1)],0.16,bev=0.04,y=-0.16)
    r.prism(n.black,[(-0.15,0.55),(0.15,0.55),(0.08,-0.14),(-0.08,-0.14)],0.1,bev=0.03,y=-0.28)
    r.sph(n.black,0.13,(0,-0.28,-0.42),(1,0.6,1))

JOBS={'Heart':(heart,14,10),'Rad':(rad,14,8),'Weight':(weight,20,16),'Shield':(shield,14,8),'Exit':(exit_,8,6),'Clock':(clock,14,8),'Crate':(crate,28,22),'Warn':(warn,14,8),'Run':(run,0,6),'Duck':(duck,0,6),'Aim':(aim,-48,16),'Bag':(bag,20,12),'Ping':(ping,18,10),'Bolt':(bolt,0,24),'Reload':(reload,0,6),'Fire':(fire,8,8)}
if __name__=='__main__':
    for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(JOBS)):
        r.reset(); random.seed(7)
        build,az,el=JOBS[name]
        build()
        r.shoot('Hud'+name,512,512,az=az,el=el,margin=0.02,samples=64)
        print('DONE',name,flush=True)
