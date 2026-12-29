"""python hud.py [-- Name ...] : renders the touch button pictures of the HUD with bpy. Output: HZ_OUT or ./out."""
import bpy, math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as r
from mathutils import Matrix

def limb(m,pts,radius):
    """Straight pieces with round joints."""
    for a,b in zip(pts,pts[1:]):
        c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=radius; c.bevel_resolution=8
        s=c.splines.new('POLY'); s.points.add(1)
        for p,co in zip(s.points,(a,b)): p.co=(co[0],co[1] if len(co)>2 else 0,co[-1],1)
        o=bpy.data.objects.new('l',c); bpy.context.collection.objects.link(o); c.materials.append(m)
    for p in pts: r.sph(m,radius,(p[0],p[1] if len(p)>2 else 0,p[-1]))

def soldier(n,head,chest,hip,arms,legs):
    hx,hz=head
    r.sph(n.cloth,0.27,(hx,0,hz))
    r.sph(n.olive,0.33,(hx,0,hz+0.08),(1.08,1.08,0.8))
    limb(n.olive,[chest,hip],0.27)
    for a in arms: limb(n.olive2,[chest]+a,0.125)
    for l in legs:
        limb(n.khaki,[hip]+l,0.155)
        foot=l[-1]; limb(n.black,[foot,(foot[0]+0.24,foot[1]-0.02)],0.14)

def run():
    n=r.M()
    soldier(n,(0.55,1.55),(0.28,0.95),(-0.08,0.2),
        [[(0.82,0.62),(1.14,1.05)],[(-0.34,0.93),(-0.62,0.48)]],
        [[(0.62,-0.18),(0.6,-0.98)],[(-0.5,-0.42),(-1.28,-0.36)]])

def duck():
    n=r.M()
    soldier(n,(0.34,0.92),(0.08,0.36),(-0.4,-0.26),
        [[(0.56,0.02),(0.98,0.28)]],
        [[(0.56,-0.2),(0.48,-0.98)],[(-0.02,-0.94),(-0.88,-0.92)]])
    r.box(n.gun,(1.25,0.14,0.17),(0.92,-0.3,0.34),bev=0.03)
    r.box(n.gun,(0.12,0.12,0.3),(0.9,-0.3,0.14),(0,0.25,0),bev=0.03)

def aim():
    """A rifle scope."""
    n=r.M(); x=(0,math.pi/2,0)
    r.cyl(n.gun,0.3,2.2,(0,0,0),x)
    r.cyl(n.gun,0.52,0.7,(1.2,0,0),x,0.06); r.cyl(n.blue,0.42,0.06,(1.57,0,0),x)
    r.cyl(n.gun,0.44,0.6,(-1.2,0,0),x,0.06); r.cyl(n.black,0.36,0.06,(-1.52,0,0),x)
    r.cyl(n.black,0.2,0.36,(0,0,0.4)); r.cyl(n.steel,0.22,0.1,(0,0,0.6))
    r.cyl(n.black,0.18,0.3,(0,-0.38,0),(math.pi/2,0,0))
    for px in (-0.5,0.5):
        r.cyl(n.black,0.36,0.2,(px,0,0),x); r.box(n.black,(0.22,0.3,0.34),(px,0,-0.4),bev=0.04)
    r.box(n.black,(1.5,0.4,0.14),(0,0,-0.6),bev=0.03)

def ping():
    """A field radio calling out."""
    n=r.M()
    r.box(n.olive,(1.0,0.55,1.6),(0,0,0),bev=0.12)
    r.box(n.black,(0.74,0.06,0.5),(0,-0.29,-0.35),bev=0.03)
    for i in range(4): r.box(n.steel,(0.62,0.04,0.045),(0,-0.33,-0.53+i*0.12),bev=0.01)
    r.box(n.blue,(0.68,0.05,0.38),(0,-0.29,0.38),bev=0.03)
    r.cyl(n.black,0.13,0.28,(-0.24,0,0.93)); r.cyl(n.black,0.075,1.3,(0.26,0,1.45)); r.sph(n.red,0.11,(0.26,0,2.12))
    for R in (0.42,0.7):
        for side in (1,-1):
            limb(n.gold,[(0.26+side*R*math.cos(a),0,2.12+R*math.sin(a)) for a in [math.radians(v) for v in (-42,-21,0,21,42)]],0.055)

def bolt():
    """The hex bolt thrown to find anomalies."""
    n=r.M(); steel=n.steel
    parts=[r.cyl(steel,0.72,0.5,(0,0,1.0),bev=0.09,v=6), r.cyl(n.gun,0.5,0.1,(0,0,0.72)), r.cyl(steel,0.34,1.9,(0,0,-0.25),bev=0.06)]
    for i in range(11): parts.append(r.tor(steel,0.34,0.055,(0,0,-0.2-i*0.095),(0.07,0,0)))
    bpy.context.view_layer.update()
    for o in parts: o.matrix_world=Matrix.Rotation(math.radians(42),4,'Y')@o.matrix_world

def reload():
    """Magazine inside two turning arrows."""
    n=r.M(); r.magazine()
    bpy.context.view_layer.update()
    obs=[o for o in bpy.context.scene.objects]
    zs=[(o.matrix_world@v.co) for o in obs if o.type=='MESH' for v in o.data.vertices]
    cx=(min(p.x for p in zs)+max(p.x for p in zs))/2; cz=(min(p.z for p in zs)+max(p.z for p in zs))/2
    R=(max(p.z for p in zs)-min(p.z for p in zs))*0.68; w=R*0.075
    for a0 in (20,200):
        angles=[math.radians(a0+i*10) for i in range(13)]
        pts=[(cx+R*math.cos(a),-0.1,cz+R*math.sin(a)) for a in angles]
        limb(n.gold,pts,w)
        a=angles[-1]; t=(-math.sin(a),math.cos(a)); o=(math.cos(a),math.sin(a)); ex,ez=pts[-1][0],pts[-1][2]
        r.prism(n.gold,[(ex+o[0]*w*3,ez+o[1]*w*3),(ex+t[0]*w*5,ez+t[1]*w*5),(ex-o[0]*w*3,ez-o[1]*w*3)],w*2,bev=0.01,y=-0.1)

def fire():
    """Three rifle cartridges."""
    n=r.M(); copper=r.mat('copper','7a3f22','b86a3a',0.3,0.95,12,0.1,40)
    for x,y,h in ((-0.62,0.1,0.0),(0,-0.15,0.28),(0.62,0.1,0.0)):
        r.cyl(n.brass,0.27,1.4,(x,y,h),bev=0.03)
        r.cyl(n.brass,0.285,0.1,(x,y,h-0.74)); r.cyl(n.gun,0.22,0.1,(x,y,h-0.62))
        bpy.ops.mesh.primitive_cone_add(radius1=0.27,radius2=0.2,depth=0.24,location=(x,y,h+0.82),vertices=48); r.done(bpy.context.object,n.brass,0.01)
        r.cyl(n.brass,0.2,0.16,(x,y,h+1.0))
        r.prism(copper,[(x+px,h+pz) for px,pz in ((-0.19,1.06),(0.19,1.06),(0.17,1.32),(0.11,1.55),(0.03,1.72),(-0.03,1.72),(-0.11,1.55),(-0.17,1.32))],0.3,bev=0.13,y=y)

JOBS={'Run':(run,0,4),'Duck':(duck,0,4),'Aim':(aim,-58,14),'Ping':(ping,22,12),'Bolt':(bolt,0,18),'Reload':(reload,0,4),'Fire':(fire,0,10)}
if __name__=='__main__':
    for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(JOBS)):
        r.reset(); random.seed(7)
        build,az,el=JOBS[name]
        build()
        r.shoot('Hud'+name,384,384,az=az,el=el,samples=48)
        print('DONE',name,flush=True)
