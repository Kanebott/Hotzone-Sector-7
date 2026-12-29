"""python render.py [-- Name ...] : renders the inventory icons with bpy (pip install bpy). Output: HZ_OUT or ./out."""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix, noise
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
OUT=os.environ.get('HZ_OUT',os.path.join(ROOT,'assets','source','icons','out')); REPO=os.path.join(ROOT,'UPLOAD TO ROBLOX')
random.seed(7)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, c1, c2=None, rough=0.75, metal=0.0, scale=9, bump=0.25, fine=60, emit=None, estr=2.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    def lin(h): 
        v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
        return [((x/12.92) if x<0.04045 else ((x+0.055)/1.055)**2.4) for x in v]+[1]
    c2=c2 or c1
    tc=nt.nodes.new('ShaderNodeTexCoord')
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=0.7
    nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position=0.42; r.color_ramp.elements[0].color=lin(c1)
    r.color_ramp.elements[1].position=0.60; r.color_ramp.elements[1].color=lin(c2)
    nt.links.new(n.outputs['Fac'],r.inputs['Fac']); nt.links.new(r.outputs['Color'],b.inputs['Base Color'])
    n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=fine
    nt.links.new(tc.outputs['Object'],n2.inputs['Vector'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=0.04
    nt.links.new(n2.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value=lin(emit); b.inputs['Emission Strength'].default_value=estr
    return m

def done(o,m,bev=0.0,sub=0,smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev:
        md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=4; md.limit_method='ANGLE'
    if sub:
        md=o.modifiers.new('s','SUBSURF'); md.levels=sub; md.render_levels=sub
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    return o

def box(m,size,loc=(0,0,0),rot=(0,0,0),bev=0.08,sub=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot)
    o=bpy.context.object; o.data.transform(Matrix.Diagonal((*size,1))); return done(o,m,bev,sub)
def cyl(m,r,d,loc=(0,0,0),rot=(0,0,0),bev=0.03,v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v)
    return done(bpy.context.object,m,bev)
def sph(m,r,loc=(0,0,0),s=(1,1,1),seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=seg,ring_count=32)
    o=bpy.context.object; o.data.transform(Matrix.Diagonal((*s,1))); return done(o,m)
def ico(m,r,loc=(0,0,0),s=(1,1,1),sub=2,jit=0.0,smooth=False):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r,subdivisions=sub,location=loc)
    o=bpy.context.object
    for v in o.data.vertices: v.co*=1+random.uniform(-jit,jit)
    o.data.transform(Matrix.Diagonal((*s,1))); return done(o,m,smooth=smooth)
def tor(m,R,r,loc=(0,0,0),rot=(0,0,0),s=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=64,minor_segments=20)
    o=bpy.context.object; o.data.transform(Matrix.Diagonal((*s,1))); return done(o,m)
def tube(m,pts,r,res=8):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.use_fill_caps=True
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,co in zip(s.bezier_points,pts): p.co=co; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def text(m,t,size,loc,rot=(math.pi/2,0,0),ext=0.012):
    c=bpy.data.curves.new('f','FONT'); c.body=t; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; c.offset=size*0.015
    o=bpy.data.objects.new('f',c); o.location=loc; o.rotation_euler=rot; bpy.context.collection.objects.link(o); c.materials.append(m); return o
def prism(m,pts,depth,bev=0.04,y=0):
    bm=bmesh.new(); vs=[bm.verts.new((x,y-depth/2,z)) for x,z in pts]; f=bm.faces.new(vs)
    ex=bmesh.ops.extrude_face_region(bm,geom=[f])
    bmesh.ops.translate(bm,verts=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,depth,0))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(o); return done(o,m,bev)

def shoot(name, w=512, h=512, az=25, el=16, margin=0.06, samples=48):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.film_transparent=True
    sc.view_settings.view_transform='AgX'
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True
    bg=wd.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(0.35,0.37,0.4,1); bg.inputs['Strength'].default_value=0.55
    def sun(e,col,dirv,ang=0.3):
        l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=col; l.angle=ang
        o=bpy.data.objects.new('s',l); sc.collection.objects.link(o)
        o.rotation_euler=Vector(dirv).normalized().to_track_quat('Z','Y').to_euler()
    sun(3.6,(1,0.93,0.82),(-0.6,-0.7,0.75))
    sun(1.0,(0.75,0.82,1),(0.9,-0.5,0.1))
    sun(3.0,(0.85,0.9,1),(0.4,0.8,0.55))
    a=math.radians(az); e=math.radians(el)
    d=Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'
    co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
    q=d.to_track_quat('Z','Y'); co.rotation_euler=q.to_euler()
    dg=bpy.context.evaluated_depsgraph_get()
    pts=[]
    R=q.to_matrix(); right=R.col[0]; up=R.col[1]
    for o in sc.objects:
        if o.type in ('MESH','CURVE','FONT'):
            ev=o.evaluated_get(dg); me=ev.to_mesh()
            pts+=[ev.matrix_world@v.co for v in me.vertices]; ev.to_mesh_clear()
    xs=[p.dot(right) for p in pts]; ys=[p.dot(up) for p in pts]
    cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
    wx=max(xs)-min(xs); hy=max(ys)-min(ys)
    cam.sensor_fit='HORIZONTAL'
    cam.ortho_scale=max(wx, hy*w/h)*(1+2*margin)
    co.location=right*cx+up*cy+d*50; cam.clip_end=200
    sc.render.filepath=f'{OUT}/{name}.png'
    bpy.ops.render.render(write_still=True)

# ---------- shared materials, made per scene ----------
def M():
    class N: pass
    n=N()
    n.olive=mat('olive','3b3f2c','5a5a40',0.9,0,6,0.5,45)
    n.olive2=mat('olive2','2b2e22','464733',0.9,0,7,0.5,45)
    n.tan=mat('tan','6e6047','91805f',0.9,0,6,0.45,45)
    n.khaki=mat('khaki','55523a','77704f',0.92,0,8,0.5,70)
    n.black=mat('black','141414','262624',0.6,0,10,0.2,60)
    n.rubber=mat('rubber','1b1c1a','2e2f2b',0.5,0,8,0.15,40)
    n.steel=mat('steel','3c3e40','71706a',0.35,0.9,14,0.15,60)
    n.gun=mat('gun','1e2022','45413a',0.42,0.85,11,0.2,60)
    n.brass=mat('brass','8a6a2c','b8964a',0.35,0.95,12,0.1,40)
    n.gold=mat('gold','a57a22','d9b04a',0.28,1.0,9,0.15,30)
    n.red=mat('red','5c1a16','80302a',0.55,0.35,7,0.3,50)
    n.white=mat('white','b9b5a8','d8d3c4',0.7,0,9,0.2,50)
    n.cloth=mat('cloth','8c877a','b4ae9d',0.95,0,12,0.7,35)
    n.blue=mat('blue','1f3f5e','3f6f96',0.3,0.8,9,0.1,40)
    n.alu=mat('alu','8d9296','c2c4c2',0.3,0.95,14,0.1,70)
    n.paper=mat('paper','9b8a66','c4b18a',0.95,0,5,0.25,80)
    n.ink=mat('ink','1b140e','2a2118',0.9,0,8,0,10)
    n.leather=mat('leather','3a2618','5c3d26',0.55,0,9,0.45,35)
    n.glass=mat('glass','0c1210','1f2c27',0.08,0.6,3,0,10)
    n.wood=mat('wood','4a2a15','7a4a25',0.55,0,4,0.2,20)
    return n

def pouch(m,x,z,w,h,y,d=0.28,flap=True):
    box(m.olive,(w,d,h),(x,y,z),bev=0.09)
    if flap:
        box(m.olive2,(w*1.04,d*1.12,h*0.3),(x,y-0.01,z+h*0.38),bev=0.06)
        box(m.black,(w*0.16,0.05,h*0.26),(x,y-d*0.62,z+h*0.24),bev=0.02)

def vest(heavy):
    m=M(); base=m.olive if heavy else m.khaki
    def body(y,d,z0=0):
        prism(base,[(-1.05,-1.25),(1.05,-1.25),(1.05,0.25),(0.78,0.5),(0.78,1.25),(0.36,1.25),(0.3,0.75),(0,0.62),(-0.3,0.75),(-0.36,1.25),(-0.78,1.25),(-0.78,0.5),(-1.05,0.25)],d,0.12,y)
    body(0,0.5); body(0.75,0.4)
    for sx in (-1,1):
        box(m.olive2,(0.36,1.0,0.14),(sx*0.57,0.37,1.3),bev=0.06)
        box(m.olive2,(0.2,0.8,0.55),(sx*1.08,0.36,-0.7),bev=0.07)
    for i in range(4):
        box(m.olive2,(1.7,0.04,0.09),(0,-0.27,0.25-i*0.2),bev=0.02)
    if heavy:
        for x in (-0.62,0,0.62): pouch(m,x,-0.78,0.55,0.72,-0.38)
        pouch(m,0,0.25,0.95,0.42,-0.33,0.18,False)
    else:
        box(m.olive2,(1.5,0.1,0.6),(0,-0.28,-0.75),bev=0.05)

def backpack(kind):
    m=M()
    base={0:m.khaki,1:m.olive,2:m.olive,3:m.tan}[kind]
    w,h={0:(1.3,1.6),1:(1.6,2.1),2:(1.8,2.4),3:(1.8,2.5)}[kind]
    box(base,(w,0.9,h),(0,0,0),bev=0.38)
    box(m.olive2,(w*0.96,0.95,h*0.22),(0,0,h*0.4),bev=0.2)
    pouch(m,0,-h*0.2,w*0.72,h*0.4,-0.5,0.36)
    if kind>=1:
        for sx in (-1,1): pouch(m,sx*(w/2+0.1),-h*0.2,0.34,h*0.42,0,0.55)
        for sx in (-0.3,0.3):
            box(m.black,(0.1,0.06,h*0.34),(sx*w,-0.49,h*0.2),bev=0.02)
            box(m.steel,(0.17,0.09,0.1),(sx*w,-0.5,h*0.12),bev=0.02)
    if kind>=2:
        cyl(m.olive2,0.27,w*1.15,(0,0,h/2+0.22),(0,math.pi/2,0),0.08)
        for sx in (-0.4,0.4): tor(m.black,0.28,0.035,(sx*w,0,h/2+0.22),(0,math.pi/2,0))
    if kind==3:
        for sx in (-1,1): tube(m.steel,[(sx*w*0.6,0.45,-h*0.62),(sx*w*0.6,0.45,h*0.55),(sx*w*0.3,0.45,h*0.72)],0.05)
        cyl(m.tan,0.22,w*1.1,(0,-0.1,-h/2-0.2),(0,math.pi/2,0),0.06)
    tube(m.black,[(-0.25,0,h/2),(0,0,h/2+(0.3 if kind<2 else 0.02)),(0.25,0,h/2)],0.05)

def helmet():
    m=M()
    o=sph(m.olive,1.0,(0,0,0),(1.0,1.12,0.9))
    bm=bmesh.new(); bm.from_mesh(o.data)
    dead=[v for v in bm.verts if v.co.z < -0.12 - (0.25 if v.co.y>0.2 else 0) + (0.22 if v.co.y<-0.5 else 0)]
    bmesh.ops.delete(bm,geom=dead,context='VERTS'); bm.to_mesh(o.data); bm.free()
    sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=0.08
    tor(m.olive2,0.99,0.045,(0,0,0.08),(0,0,0),(1.0,1.12,1))
    box(m.black,(0.34,0.14,0.3),(0,-1.1,0.3),(0.3,0,0),0.04)
    for sx in (-1,1):
        box(m.black,(0.08,0.9,0.14),(sx*1.0,0.05,0.12),bev=0.03)
        tube(m.black,[(sx*0.9,-0.3,0),(sx*0.72,-0.55,-0.7),(0,-0.62,-0.98)],0.045)
    box(m.olive2,(0.5,0.3,0.14),(0,0.1,0.9),bev=0.06)

def headset():
    m=M()
    pts=[(math.cos(a)*1.0,0,math.sin(a)*1.05) for a in [math.radians(x) for x in range(5,180,25)]]
    tube(m.olive2,pts,0.1)
    for sx in (-1,1):
        sph(m.olive,0.52,(sx*1.02,0,-0.15),(0.55,0.95,1.15))
        tor(m.black,0.38,0.13,(sx*0.82,0,-0.15),(0,math.pi/2,0),(1.15,0.95,1))
        cyl(m.steel,0.07,0.6,(sx*1.02,0,0.3))
    tube(m.black,[(-1.15,-0.25,-0.4),(-0.9,-0.8,-0.75),(-0.3,-0.95,-0.8)],0.035)
    sph(m.black,0.12,(-0.3,-0.95,-0.8),(1.4,1,1))

def balaclava():
    m=M()
    sph(m.olive2,0.85,(0,0,0.25),(0.92,0.98,1.12))
    cyl(m.olive2,0.56,0.9,(0,0.08,-0.62),bev=0.15)
    box(m.black,(1.05,0.3,0.36),(0,-0.72,0.34),bev=0.14)
    box(m.glass,(0.95,0.14,0.27),(0,-0.86,0.34),bev=0.1)
    sph(m.khaki,0.62,(0,-0.3,-0.18),(1.1,1.0,0.72))
    for i in range(3): tube(m.olive,[(-0.6,-0.55-i*0.02,-0.35-i*0.2),(0,-0.88+i*0.1,-0.42-i*0.2),(0.6,-0.55,-0.35-i*0.2)],0.05)

def gasmask(tier):
    m=M()
    if tier==1:
        sph(m.cloth,0.95,(0,0,0),(1.05,0.62,0.78))
        for i in range(-1,2): tube(m.white,[(-0.85,-0.35,i*0.28),(0,-0.62,i*0.3),(0.85,-0.35,i*0.28)],0.025)
        cyl(m.black,0.22,0.2,(0,-0.62,-0.05),(math.pi/2,0,0),0.04)
        for sx in (-1,1): tube(m.black,[(sx*0.9,0,0.35),(sx*1.3,0.4,0.2),(sx*1.0,0.6,-0.4),(sx*0.8,0,-0.4)],0.045)
        return
    base=m.rubber if tier==2 else m.olive2
    sph(base,0.95,(0,0,0),(0.95,0.75,1.1))
    if tier==2:
        for sx in (-1,1):
            tor(m.steel,0.29,0.07,(sx*0.38,-0.68,0.3),(math.pi/2,0,sx*0.25))
            cyl(m.glass,0.29,0.08,(sx*0.38,-0.69,0.3),(math.pi/2,0,sx*0.25))
    else:
        tor(m.steel,0.62,0.07,(0,-0.66,0.28),(math.pi/2,0,0),(1.15,1,0.62))
        sph(m.glass,0.62,(0,-0.45,0.28),(1.1,0.55,0.6))
    cyl(m.black,0.33,0.3,(0,-0.78,-0.45),(math.radians(72),0,0),0.06)
    cyl(m.olive,0.4,0.28,(0,-1.02,-0.54),(math.radians(72),0,0),0.05)
    for k in range(3): tor(m.steel,0.405,0.018,(0,-0.96-k*0.07,-0.52-k*0.023),(math.radians(72),0,0))
    if tier==3:
        for sx in (-1,1):
            cyl(m.gun,0.27,0.3,(sx*0.72,-0.6,-0.35),(math.radians(75),0,sx*0.7),0.05)
    for sx in (-1,1):
        box(m.black,(0.16,0.7,0.1),(sx*0.92,0.2,0.3),bev=0.03)
        box(m.black,(0.16,0.7,0.1),(sx*0.86,0.2,-0.3),bev=0.03)

def cross(m,x,y,z,s,mm):
    box(mm,(s,0.05,s*0.34),(x,y,z),bev=0.015); box(mm,(s*0.34,0.052,s),(x,y,z),bev=0.015)

def medkit(doctor=False, ifak=False):
    m=M()
    if doctor:
        box(m.leather,(2.2,1.0,1.2),(0,0,0),bev=0.32)
        box(m.leather,(1.8,0.7,0.35),(0,0,0.66),bev=0.17)
        box(m.brass,(2.24,1.02,0.08),(0,0,0.34),bev=0.02)
        tube(m.leather,[(-0.5,0,0.82),(-0.25,0,1.2),(0.25,0,1.2),(0.5,0,0.82)],0.08)
        box(m.brass,(0.3,0.1,0.22),(0,-0.53,0.3),bev=0.03)
        cyl(m.white,0.34,0.05,(0,-0.51,-0.15),(math.pi/2,0,0),0.01); cross(m,0,-0.55,-0.15,0.42,m.red)
    else:
        box(m.red,(2.0,0.75,1.55),(0,0,0),bev=0.2)
        box(m.black,(2.03,0.77,0.05),(0,0,0.4),bev=0.01)
        tube(m.gun,[(-0.45,0,0.75),(-0.4,0,1.05),(0.4,0,1.05),(0.45,0,0.75)],0.08)
        for sx in (-0.65,0.65): box(m.steel,(0.2,0.1,0.28),(sx,-0.4,0.4),bev=0.03)
        cross(m,0,-0.39,-0.1,0.78,m.white)

def can():
    m=M()
    cyl(m.blue,0.6,1.9,bev=0.09)
    for z in (0.98,-0.98): cyl(m.alu,0.53,0.1,(0,0,z),bev=0.03)
    tor(m.alu,0.52,0.035,(0,0,1.04))
    box(m.alu,(0.16,0.34,0.035),(0,-0.05,1.06),bev=0.012)
    cyl(m.white,0.615,0.5,(0,0,-0.45),bev=0.01)
    text(m.ink,'REAR',0.34,(0,-0.645,-0.45))
    for sx,sz in ((-0.2,0.5),(0.2,0.5)):
        prism(m.white,[(sx-0.14,sz-0.1),(sx+0.14,sz-0.1),(sx+(0.1 if sx>0 else -0.1),sz+0.28)],0.04,0.008,-0.6)
    sph(m.white,0.26,(0,-0.55,0.3),(1.1,0.35,0.95))
    for sx in (-0.09,0.09): sph(m.ink,0.04,(sx,-0.65,0.36))

def bandage():
    m=M()
    cyl(m.cloth,0.55,1.9,(0,0,0),(0,math.pi/2,0),0.14)
    pts=[]
    for i in range(0,72):
        a=i*math.pi/10; r=0.06+i*0.0065
        pts.append((0.96,math.cos(a)*r,math.sin(a)*r))
    tube(m.khaki,pts,0.018)
    box(m.cloth,(1.85,0.9,0.05),(0,0.35,-0.55),(0.06,0,0),0.015)
    for x in (-0.45,0.45): tor(m.khaki,0.552,0.016,(x,0,0),(0,math.pi/2,0))

def magazine():
    m=M()
    n=14; pts=[]
    R=3.0
    for i in range(n+1):
        a=math.radians(-24*i/n); pts.append((R*math.cos(a)-R-0.32+0*i, R*math.sin(a)+1.2))
    for i in range(n,-1,-1):
        a=math.radians(-24*i/n); pts.append(((R+0.7)*math.cos(a)-R-0.32, (R+0.7)*math.sin(a)+1.2))
    prism(m.gun,pts,0.32,0.05)
    for k in (0.12,0.35,0.58):
        tube(m.gun,[((R+k)*math.cos(math.radians(a))-R-0.32,-0.175,(R+k)*math.sin(math.radians(a))+1.2) for a in (-3,-12,-21)],0.035)
    cyl(m.brass,0.11,0.5,(0.05,0,1.3),(0,math.pi/2,0),0.03)
    sph(m.brass,0.1,(0.35,0,1.3),(1.6,1,1))

def ammobox():
    m=M()
    box(m.olive,(2.3,1.0,1.0),(0,0,0),bev=0.08)
    box(m.olive2,(2.4,1.08,0.28),(0,0,0.55),bev=0.07)
    for x in (-0.8,0.8): box(m.steel,(0.14,1.12,0.34),(x,0,0.55),bev=0.02)
    text(m.ink,'7.62x39',0.3,(-0.1,-0.51,0.02)); text(m.ink,'120 PCS',0.2,(-0.1,-0.51,-0.3))
    box(m.gold,(0.3,0.03,0.12),(0.85,-0.51,-0.28),bev=0.01)

def mre():
    m=M()
    o=box(m.paper,(1.4,0.45,1.95),(0,0,0),bev=0.2)
    for z in (1.0,-1.0): box(m.paper,(1.45,0.08,0.18),(0,0,z),bev=0.02)
    text(m.ink,'MRE',0.58,(0,-0.235,0.25))
    text(m.ink,'MEAL, READY-TO-EAT',0.11,(0,-0.235,-0.22)); text(m.ink,'INDIVIDUAL  No. 7',0.1,(0,-0.235,-0.42))
    box(m.ink,(0.9,0.02,0.03),(0,-0.23,-0.08),bev=0.0)

def grenade():
    m=M()
    sph(m.olive,0.75,(0,0,0),(1,1,1.2))
    for z in (-0.4,0,0.4): tor(m.black,0.745*math.sqrt(max(0.05,1-(z/0.9)**2)),0.025,(0,0,z))
    for k in range(6):
        a=k*math.pi/6
        tor(m.black,0.755,0.018,(0,0,0),(math.pi/2,0,a),(1,1.2,1))
    cyl(m.gun,0.3,0.34,(0,0,1.0),bev=0.05)
    box(m.steel,(0.5,0.28,0.1),(0.2,0,1.22),bev=0.03)
    tube(m.steel,[(0.4,0,1.2),(0.8,0,0.7),(0.82,0,0.0)],0.07)
    tor(m.steel,0.24,0.035,(-0.42,-0.05,1.12),(math.pi/2,0,0))

def flare():
    m=M()
    rot=(0,math.radians(48),0); d=Vector((math.sin(math.radians(48)),0,math.cos(math.radians(48))))
    cyl(m.red,0.22,2.3,(0,0,0),rot,0.04)
    cyl(m.black,0.245,0.42,d*1.28,rot,0.05); cyl(m.white,0.228,0.3,d*-0.35,rot,0.01); cyl(m.steel,0.23,0.16,d*-1.18,rot,0.03)

def knife():
    m=M()
    prism(m.steel,[(-0.2,0),(1.55,0.02),(2.0,0.2),(1.5,0.42),(-0.2,0.4)],0.07,0.025)
    box(m.gun,(1.2,0.1,0.05),(0.65,0,0.27),bev=0.01)
    box(m.gun,(0.14,0.34,0.7),(-0.27,0,0.2),bev=0.04)
    cyl(m.black,0.2,1.15,(-0.9,0,0.2),(0,math.pi/2,0),0.06)
    for k in range(6): tor(m.rubber,0.2,0.03,(-0.45-k*0.18,0,0.2),(0,math.pi/2,0))
    cyl(m.gun,0.23,0.16,(-1.55,0,0.2),(0,math.pi/2,0),0.04)
    for o in bpy.context.scene.objects:
        o.matrix_world=Matrix.Rotation(math.radians(-42),4,'Y')@o.matrix_world

def radaway():
    m=M()
    yellow=mat('yel','a8791c','d4a02c',0.4,0.1,6,0.15,40)
    cyl(yellow,0.62,1.5,bev=0.14)
    cyl(m.white,0.63,0.85,(0,0,-0.08),bev=0.01)
    cyl(m.black,0.45,0.34,(0,0,0.9),bev=0.05)
    cyl(m.ink,0.3,0.03,(0,-0.64,-0.05),(math.pi/2,0,0),0.0)
    for k in range(3):
        a=math.radians(90+120*k)
        prism(yellow,[(0,-0.05)]+[(math.cos(a+t)*0.24,-0.05+math.sin(a+t)*0.24) for t in (-0.5,-0.25,0,0.25,0.5)],0.03,0.004,-0.66)
    text(m.ink,'RAD-AWAY',0.19,(0,-0.66,-0.4))

def filt():
    m=M()
    cyl(m.olive,0.85,0.8,bev=0.08)
    cyl(m.steel,0.7,0.1,(0,0,0.45),bev=0.02)
    cyl(m.black,0.42,0.3,(0,0,0.6),bev=0.04)
    for k in range(3): tor(m.steel,0.43,0.02,(0,0,0.55+k*0.08))
    for k in range(3): tor(m.gun,0.855,0.025,(0,0,-0.22+k*0.2))
    cyl(m.gold,0.86,0.1,(0,0,0.28),bev=0.01)

def scrap():
    m=M()
    rust=mat('rust','4a2817','6b6258',0.6,0.7,4,0.6,30)
    for i,(s,l,r) in enumerate([((2.1,0.5,0.14),(0,0,-0.5),(0,0.1,0.2)),((1.3,0.9,0.1),(0.2,0.2,-0.2),(0.2,-0.3,-0.4)),((1.7,0.22,0.22),(-0.1,-0.3,0.0),(0,0.45,0.3))]): box(rust,s,l,r,0.03)
    tube(m.steel,[(-0.9,0,-0.3),(-0.3,-0.2,0.4),(0.5,0,0.2),(0.9,-0.2,0.5)],0.07)
    tor(rust,0.35,0.12,(0.55,-0.45,-0.25),(1.1,0.2,0))
    cyl(m.gun,0.3,0.25,(-0.6,-0.4,-0.3),(1.2,0,0.4),0.03)

def toolset():
    m=M()
    box(m.red,(2.3,0.8,0.9),(0,0,0),bev=0.08)
    box(m.gun,(2.36,0.86,0.2),(0,0,0.5),bev=0.06)
    tube(m.steel,[(-0.6,0,0.6),(-0.5,0,1.05),(0.5,0,1.05),(0.6,0,0.6)],0.08)
    for x in (-0.7,0.7): box(m.steel,(0.2,0.1,0.3),(x,-0.43,0.35),bev=0.03)

def repairkit():
    m=M()
    box(m.olive2,(2.0,0.6,1.3),(0,0,0),bev=0.16)
    tube(m.black,[(-0.4,0,0.65),(-0.3,0,0.9),(0.3,0,0.9),(0.4,0,0.65)],0.07)
    a=math.radians(40)
    for sg,col in ((1,m.steel),(-1,m.steel)):
        box(col,(0.16,0.08,1.0),(0,-0.36,-0.02),(0,sg*a,0),0.04)
    tor(m.steel,0.17,0.075,(0.36,-0.36,0.41),(math.pi/2,0,0))
    box(m.gold,(0.36,0.14,0.3),(-0.34,-0.36,0.38),(0,-a,0),0.05)

def banknotes():
    m=M()
    green=mat('note','5b6448','8a8a63',0.95,0,6,0.2,80)
    for i in range(12):
        box(green if i%4 else m.paper,(2.2,1.15,0.06),(random.uniform(-.04,.04),random.uniform(-.04,.04),i*0.062),(0,0,random.uniform(-.05,.05)),0.008)
    box(m.paper,(0.4,1.22,0.8),(0,0,0.37),bev=0.02)
    cyl(m.ink,0.3,0.01,(-0.65,0,0.75),bev=0)
    cyl(green,0.24,0.012,(-0.65,0,0.757),bev=0)
    text(m.ink,'100',0.3,(0.65,0,0.757),(0,0,0))

def watch():
    m=M()
    for sg in (1,-1):
        for k in range(6):
            box(m.alu,(0.55,0.17,0.1),(0,k*0.04*0,sg*(0.8+k*0.19)),(0,0,0),0.03) if False else None
            box(m.alu,(0.55,0.1,0.17),(0,k*k*0.025,sg*(0.78+k*0.18)),(sg*k*0.12,0,0),0.03)
    cyl(m.alu,0.72,0.28,(0,0,0),(math.pi/2,0,0),0.08)
    tor(m.steel,0.66,0.05,(0,-0.14,0),(math.pi/2,0,0))
    cyl(m.white,0.6,0.04,(0,-0.14,0),(math.pi/2,0,0),0)
    for k in range(12):
        a=k*math.pi/6
        box(m.ink,(0.035,0.02,0.11),(math.sin(a)*0.48,-0.17,math.cos(a)*0.48),(0,a,0),0.003)
    box(m.ink,(0.05,0.02,0.34),(0.11,-0.18,0.09),(0,math.radians(50),0),0.005)
    box(m.ink,(0.03,0.02,0.46),(-0.09,-0.19,0.17),(0,math.radians(-28),0),0.003)
    cyl(m.alu,0.1,0.18,(0.8,0,0),(0,math.pi/2,0),0.03)

def dossier():
    m=M()
    folder=mat('folder','8d7443','ab9059',0.9,0,6,0.25,60)
    box(folder,(1.7,0.12,2.2),(0,0.08,0),bev=0.02)
    box(m.paper,(1.62,0.08,2.12),(0.05,-0.02,0.04),bev=0.01)
    box(folder,(1.7,0.05,2.2),(-0.02,-0.1,-0.03),(0,0.02,0),0.015)
    box(folder,(0.55,0.05,0.2),(-0.45,-0.1,1.14),bev=0.02)
    stamp=mat('stamp','6e1c17','8d2a22',0.8,0,20,0,10)
    for dz in (0.2,-0.2): box(stamp,(1.25,0.012,0.045),(0,-0.135,0.2+dz),(0,0.14,0),0)
    text(stamp,'SEALED',0.3,(0,-0.14,0.2),(math.pi/2,0.14,0))
    cyl(stamp,0.18,0.06,(0.35,-0.15,-0.55),(math.pi/2,0,0),0.02)
    tube(m.ink,[(-0.86,-0.14,-0.55),(0.35,-0.17,-0.55),(0.86,-0.14,-0.55)],0.018)

def goldicon():
    m=M()
    def arch(r,z0,top):
        return [(-r,z0)]+[(math.cos(math.radians(a))*r, top+math.sin(math.radians(a))*r) for a in range(180,-1,-15)]+[(r,z0)]
    prism(m.gold,arch(0.85,-1.1,0.45),0.22,0.06)
    prism(m.wood,arch(0.66,-0.9,0.42),0.05,0.015,-0.13)
    tor(m.gold,0.33,0.05,(0,-0.18,0.45),(math.pi/2,0,0))
    sph(m.gold,0.19,(0,-0.17,0.42),(1,0.5,1.2))
    prism(m.gold,[(-0.45,-0.82),(0.45,-0.82),(0.22,0.14),(-0.22,0.14)],0.09,0.04,-0.17)
    box(m.gold,(0.08,0.05,0.6),(0,-0.24,-0.35),bev=0.015); box(m.gold,(0.4,0.05,0.08),(0,-0.24,-0.22),bev=0.015)

def blueprint():
    m=M()
    bp=mat('bp','143a63','1f5285',0.9,0,7,0.2,60); line=mat('line','9fc0d8','c5dcea',0.9,0,7,0,10)
    box(bp,(2.1,0.05,1.55),(0,0,0),bev=0.01)
    cyl(bp,0.2,1.55,(1.12,-0.02,0),bev=0.02); cyl(bp,0.2,1.55,(-1.12,-0.02,0),bev=0.02)
    for x in [i*0.28 for i in range(-3,4)]: box(line,(0.008,0.01,1.4),(x,-0.03,0),bev=0)
    for z in [i*0.28 for i in range(-2,3)]: box(line,(1.8,0.01,0.008),(0,-0.03,z),bev=0)
    tor(line,0.38,0.022,(-0.3,-0.045,0.08),(math.pi/2,0,0))
    box(line,(0.7,0.015,0.04),(0.4,-0.045,-0.3),bev=0); box(line,(0.04,0.015,0.5),(0.55,-0.045,0.15),bev=0); box(line,(0.45,0.015,0.04),(0.45,-0.045,0.4),bev=0)

def cloth():
    m=M()
    for i in range(4):
        box(m.khaki if i%2 else m.tan,(1.8-i*0.08,1.3-i*0.06,0.24),(random.uniform(-.06,.06),0,i*0.25),(0,0,random.uniform(-.12,.12)),0.11)

def splint():
    m=M()
    for x in (-0.3,0.3): box(m.wood,(0.28,0.14,2.4),(x,0,0),(0,x*0.06,0),0.05)
    for z in (-0.7,0,0.7): box(m.cloth,(1.0,0.24,0.26),(0,0,z),(0,random.uniform(-.1,.1),0),0.1)

def painkiller():
    m=M()
    amber=mat('amber','6a3a12','8d5a20',0.2,0.3,5,0,10)
    cyl(amber,0.55,1.35,bev=0.14); cyl(m.white,0.56,0.7,(0,0,-0.1),bev=0.01); cyl(m.white,0.45,0.32,(0,0,0.82),bev=0.05)
    cross(m,0,-0.57,0.0,0.3,m.red)
    for x,y in ((0.85,-0.3),(1.05,0.05),(0.8,0.3)):
        cyl(m.white,0.16,0.09,(x,y,-0.62),bev=0.035)

def artifact(kind):
    m=M()
    rock=mat('rock','1c1a19','3a3432',0.85,0.1,3,0.8,18)
    def glow(c,s=6.0): return mat('g'+c,c,c,0.3,0,3,0,10,emit=c,estr=s)
    if kind=='EmberCore':
        ico(glow('ff5a12',2.5),0.72,sub=3,jit=0.06)
        for i in range(14):
            v=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1))).normalized()*0.72
            ico(rock,0.34,v,(1,1,1),2,0.3)
    elif kind=='SparkShard':
        cy=glow('35c8ff',1.6)
        for (x,z,h,r,t) in ((0,0.2,1.9,0.32,0.05),(-0.45,-0.25,1.2,0.22,-0.45),(0.5,-0.3,1.1,0.2,0.55)):
            prism(cy,[(x-r,z-h/2+0.2),(x,z-h/2),(x+r,z-h/2+0.25),(x+r*0.6+math.sin(t),z+h/2-0.3),(x+math.sin(t)*1.2,z+h/2),(x-r*0.7+math.sin(t),z+h/2-0.35)],r,0.07)
        ico(rock,0.6,(0,0.1,-0.95),(1.4,1,0.55),2,0.25)
    elif kind=='ShadowStone':
        ico(mat('void','0b0810','1d1230',0.12,0.5,3,0.3,8),1.0,(0,0,0),(1,0.8,1.15),2,0.22)
        v=glow('7a2cff',3.0)
        tube(v,[(-0.5,-0.76,0.5),(0.05,-0.86,0.1),(-0.1,-0.86,-0.2),(0.4,-0.72,-0.6)],0.028)
        tube(v,[(0.05,-0.86,0.1),(0.55,-0.7,0.3)],0.02)
    elif kind=='LifeVein':
        ico(mat('flesh','4a1420','7a2a30',0.3,0,5,0.5,20),0.85,(0,0,0),(0.95,0.8,1.1),4,0.05,True)
        g=glow('3dff7a',1.6)
        for pts in ([(-0.2,0,1.0),(-0.55,-0.6,0.3),(-0.2,-0.75,-0.2),(-0.4,-0.55,-0.7)],[(0.2,0,1.0),(0.3,-0.72,0.4),(0.55,-0.6,-0.1),(0.15,-0.65,-0.75)],[(-0.2,-0.75,-0.2),(0.25,-0.75,-0.35)]): tube(g,pts,0.045)
    elif kind=='IronHeart':
        iron=mat('iron','2a2725','5e4a3a',0.45,0.9,5,0.6,20)
        for sx in (-0.42,0.42): sph(iron,0.6,(sx,0,0.3),(1,0.8,1))
        prism(iron,[(-0.98,0.12),(0,-1.05),(0.98,0.12),(0.5,0.45),(-0.5,0.45)],0.72,0.25)
        for z in (0.35,-0.15): tor(m.gun,0.9 if z>0 else 0.62,0.07,(0,0,z),(0,0,0),(1.1,0.65,1))
        for x,z in ((-0.55,0.35),(0.55,0.35),(0,-0.45)): sph(m.brass,0.09,(x,-0.55,z))
        sph(glow('ff2a1a',3),0.14,(0,-0.55,0.08))
    elif kind=='SilentBlade':
        blade=mat('obs','07090d','1b2430',0.08,0.85,3,0.15,8)
        prism(blade,[(-0.28,-0.5),(0,-0.75),(0.3,-0.45),(0.34,0.5),(0.12,1.45),(-0.05,1.15),(-0.34,0.4)],0.14,0.05)
        tube(glow('9ab8ff',2.0),[(0.02,-0.09,-0.4),(0.1,-0.09,0.4),(0.1,-0.09,1.2)],0.018)
        cyl(m.cloth,0.17,0.75,(-0.02,0,-1.05),(0,0.03,0),0.05)
        for k in range(4): tor(m.ink,0.175,0.022,(-0.02,0,-0.82-k*0.15))
    for o in bpy.context.scene.objects:
        o.rotation_euler.rotate_axis('X',0) 

def mutant_or_none(): pass

WEAPONS=['AssaultRifle','LightMachineGun','BoltRifle','Carbine','Shotgun','DoubleBarrel','ServicePistol','Revolver','MachinePistol','Knife','Crowbar','Axe']
def weapon(name):
    bpy.ops.import_scene.gltf(filepath=f'{REPO}/Models/HZ_Weapons.glb')
    keep=[o for o in bpy.data.objects if o.name.startswith(f'HZ_{name}_')]
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o)
    m=bpy.data.materials.new('w'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    def img(s,data=False):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{REPO}/Weapon pictures/HZ_{name}_{s}.jpg')
        if data: t.image.colorspace_settings.name='Non-Color'
        return t
    nt.links.new(img('C').outputs['Color'],b.inputs['Base Color'])
    nt.links.new(img('R',True).outputs['Color'],b.inputs['Roughness'])
    nt.links.new(img('M',True).outputs['Color'],b.inputs['Metallic'])
    nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(img('N',True).outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],b.inputs['Normal'])
    for o in keep:
        o.data.materials.clear(); o.data.materials.append(m)
    import json
    parts=json.load(open(os.path.join(ROOT,'assets','source','weapons','meshes.json')))
    for o in keep:
        c=parts[o.name]['c']; o.matrix_world=Matrix.Translation((c[0],-c[2],c[1]))
    bpy.context.view_layer.update()

JOBS={
 'VestLight':lambda:vest(False),'VestHeavy':lambda:vest(True),
 'MaskT1':lambda:gasmask(1),'MaskT2':lambda:gasmask(2),'MaskT3':lambda:gasmask(3),
 'BackpackSmall':lambda:backpack(0),'BackpackT1':lambda:backpack(1),'BackpackT2':lambda:backpack(2),'BackpackT3':lambda:backpack(3),
 'Helmet':helmet,'Headset':headset,'Balaclava':balaclava,
 'Medkit':medkit,'DoctorsKit':lambda:medkit(True),'Can':can,'Bandage':bandage,'Magazine':magazine,'Ammo':ammobox,'MRE':mre,
 'Grenade':grenade,'Flare':flare,'PocketKnife':knife,'RadAway':radaway,'Filter':filt,'ScrapMetal':scrap,'Toolset':toolset,'RepairKit':repairkit,
 'OldBanknotes':banknotes,'SilverWatch':watch,'SealedDossier':dossier,'GoldIcon':goldicon,'Blueprint':blueprint,
 'Cloth':cloth,'Splint':splint,'Painkiller':painkiller,
}
for k in ['EmberCore','SparkShard','ShadowStone','LifeVein','IronHeart','SilentBlade']: JOBS[k]=(lambda k=k:artifact(k))
ANGLE={'Helmet':(35,10),'Magazine':(15,8),'PocketKnife':(8,8),'Flare':(10,8),'OldBanknotes':(20,42),'Cloth':(25,30),'Bandage':(35,20),'Can':(15,12),'MRE':(18,8),'Balaclava':(30,6),'MaskT1':(28,8),'MaskT2':(28,6),'MaskT3':(28,6),'Ammo':(28,24)}
want=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(JOBS)+WEAPONS
for name in want:
    reset(); random.seed(hash(name)%1000 if False else 7)
    if name in WEAPONS:
        weapon(name); tall=name in ('Knife','Crowbar','Axe')
        if tall:
            for o in [o for o in bpy.context.scene.objects if o.type=='MESH']: o.matrix_world=Matrix.Rotation(math.radians(70),4,'X')@o.matrix_world
        shoot(name,1024,420,az=-90,el=0,margin=0.03,samples=48)
    else:
        JOBS[name]()
        az,el=ANGLE.get(name,(25,16))
        shoot(name,384,384,az=az,el=el)
    print('DONE',name,flush=True)
