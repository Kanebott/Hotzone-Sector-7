"""Balaclava and the three masks, worn on a head form. Used by render.py."""
import bpy, bmesh, math, random
from mathutils import Vector, noise

def lin(h):
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92) if x<0.04045 else ((x+0.055)/1.055)**2.4 for x in v)+(1,)

def mat(name,c1,c2,rough=0.8,metal=0.0,kind='plain',scale=5,bump=0.3,spec=0.5,coat=0.0):
    """kind: plain (grain), knit (ribbed wool), weave (canvas), pebble (rubber), scratch (metal)."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new
    b=nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=metal
    b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat
    tc=nt.nodes.new('ShaderNodeTexCoord')
    def tex(t,s,**kw):
        n=nt.nodes.new(t); n.inputs['Scale'].default_value=s
        for k,v in kw.items(): n.inputs[k].default_value=v
        L(tc.outputs['Object'],n.inputs['Vector']); return n
    big=tex('ShaderNodeTexNoise',scale,Detail=9,Roughness=0.72)
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position=0.40; e[0].color=lin(c1); e[1].position=0.64; e[1].color=lin(c2)
    L(big.outputs['Fac'],r.inputs['Fac']); L(r.outputs['Color'],b.inputs['Base Color'])
    rr=nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=max(0,rough-0.18); rr.inputs['To Max'].default_value=min(1,rough+0.18)
    L(tex('ShaderNodeTexNoise',scale*2.3,Detail=6).outputs['Fac'],rr.inputs['Value']); L(rr.outputs['Result'],b.inputs['Roughness'])
    prev=None
    def bumpadd(out,strength,dist):
        nonlocal prev
        p=nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=strength; p.inputs['Distance'].default_value=dist
        L(out,p.inputs['Height'])
        if prev: L(prev.outputs['Normal'],p.inputs['Normal'])
        prev=p
    if kind=='knit':
        w=tex('ShaderNodeTexWave',17,Distortion=1.6,Detail=2); w.bands_direction='X'; bumpadd(w.outputs['Fac'],bump,0.035)
        bumpadd(tex('ShaderNodeTexVoronoi',48).outputs['Distance'],bump*1.6,0.03)
    elif kind=='weave':
        for d in 'XZ':
            w=tex('ShaderNodeTexWave',30,Distortion=0.8); w.bands_direction=d; bumpadd(w.outputs['Fac'],bump,0.012)
        bumpadd(tex('ShaderNodeTexNoise',55).outputs['Fac'],bump,0.02)
    elif kind=='pebble':
        bumpadd(tex('ShaderNodeTexVoronoi',55).outputs['Distance'],bump,0.012)
        bumpadd(tex('ShaderNodeTexNoise',9,Detail=5).outputs['Fac'],bump,0.02)
    elif kind=='scratch':
        bumpadd(tex('ShaderNodeTexNoise',38,Detail=8,Distortion=2.5).outputs['Fac'],bump,0.01)
    else:
        bumpadd(tex('ShaderNodeTexNoise',45).outputs['Fac'],bump,0.02)
    if prev: L(prev.outputs['Normal'],b.inputs['Normal'])
    return m

def smooth(a,b,x):
    t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def g(x,z,cx,cz,sx,sz): return math.exp(-(((x-cx)/sx)**2+((z-cz)/sz)**2))

def head(d, off=0.0, folds=0.0):
    """Point of the head surface in direction d (z up, -y the face), pushed out by off."""
    d=Vector(d).normalized()
    x,y,z=d
    low=smooth(0.05,-0.95,z)
    p=Vector((x*0.80*(1-0.20*low), y*(0.98 if y>0 else 0.90)*(1-0.06*low), z*1.12))
    front=smooth(0.1,0.75,-y)
    push = 0.20*g(x,z,0,-0.10,0.085,0.17) + 0.10*g(x,z,0,-0.19,0.14,0.07) \
         + 0.055*g(x,z,0,0.20,0.55,0.09) - 0.075*(g(x,z,0.27,0.06,0.13,0.09)+g(x,z,-0.27,0.06,0.13,0.09)) \
         + 0.040*(g(x,z,0.42,-0.14,0.20,0.14)+g(x,z,-0.42,-0.14,0.20,0.14)) \
         + 0.045*g(x,z,0,-0.43,0.20,0.07) + 0.12*g(x,z,0,-0.70,0.26,0.13)
    p.y-=push*front
    n=p.normalized()
    w=0.0
    if folds:
        low2=smooth(-0.25,-0.85,z)
        w=folds*(low2*(0.55*math.sin(z*26+x*5+3*noise.noise(d*2.2))+0.45*noise.noise(d*6.0)) + 0.55*noise.noise(d*3.1+Vector((4,1,2))))
    return p+n*(off+w)

def obj(name,verts,faces,m,solid=0.0,sub=0,bev=0.0):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    if solid: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=solid; s.offset=0
    if bev: s=o.modifiers.new('b','BEVEL'); s.width=bev; s.segments=3; s.limit_method='ANGLE'
    if sub: s=o.modifiers.new('u','SUBSURF'); s.levels=sub; s.render_levels=sub
    return o

def shell(m,off=0.0,folds=0.0,keep=lambda d:True,solid=0.0,n=260,fn=None):
    """A piece of the head surface: the directions for which keep() holds."""
    verts=[]; faces=[]; idx={}; rows=n//2
    def vert(i,j):
        k=(i%n,j)
        if k not in idx:
            th=(i%n)/n*2*math.pi; ph=-math.pi/2+math.pi*j/rows
            d=Vector((math.sin(th)*math.cos(ph),-math.cos(th)*math.cos(ph),math.sin(ph)))
            idx[k]=len(verts); verts.append(fn(d) if fn else head(d,off,folds))
        return idx[k]
    for j in range(rows):
        for i in range(n):
            th=(i+0.5)/n*2*math.pi; ph=-math.pi/2+math.pi*(j+0.5)/rows
            if keep(Vector((math.sin(th)*math.cos(ph),-math.cos(th)*math.cos(ph),math.sin(ph)))):
                faces.append((vert(i,j),vert(i+1,j),vert(i+1,j+1),vert(i,j+1)))
    return obj('shell',verts,faces,m,solid)

def D(x,z,back=False):
    """Direction from face coordinates."""
    y=math.sqrt(max(0.0,1-x*x-z*z)); return Vector((x,y if back else -y,z))

def path(dirs,steps=40):
    """Smooth run of directions through the given ones (great-circle pieces)."""
    out=[]
    for a,b in zip(dirs,dirs[1:]):
        a=Vector(a).normalized(); b=Vector(b).normalized()
        for k in range(steps): out.append(a.slerp(b,k/steps))
    out.append(Vector(dirs[-1]).normalized()); return out

def ribbon(m,dirs,width,off,thick=0.025,folds=0.0):
    ds=path(dirs); verts=[]; faces=[]
    for i,d in enumerate(ds):
        t=(ds[min(i+1,len(ds)-1)]-ds[max(i-1,0)]).normalized()
        side=d.cross(t).normalized()
        for k in range(5):
            verts.append(head(d+side*(k/4-0.5)*width,off,folds))
    for i in range(len(ds)-1):
        for k in range(4):
            a=i*5+k; faces.append((a,a+1,a+6,a+5))
    return obj('strap',verts,faces,m,thick,0,0.006)

def cord(m,pts,r):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; c.use_fill_caps=True
    s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,co in zip(s.points,pts): p.co=(*co,1)
    o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def seam(m,dirs,off,r=0.012,folds=0.0): return cord(m,[head(d,off,folds) for d in path(dirs)],r)
def stitches(m,dirs,off,folds=0.0):
    ds=path(dirs,90)
    for i in range(0,len(ds)-4,7): cord(m,[head(d,off,folds) for d in ds[i:i+4]],0.006)

def lathe(m,profile,center,axis,seg=72,ribs=None,bev=0.012):
    """profile: (radius, height along axis). ribs: (count, depth) knurling round the axis."""
    a=Vector(axis).normalized(); u=a.orthogonal().normalized(); v=a.cross(u); c=Vector(center)
    verts=[]; faces=[]
    for r,h in profile:
        for i in range(seg):
            t=i/seg*2*math.pi
            k=1+(ribs[1]*(1 if math.sin(t*ribs[0])>0 else 0) if ribs else 0)
            verts.append(c+a*h+(u*math.cos(t)+v*math.sin(t))*r*k)
    for j in range(len(profile)-1):
        for i in range(seg):
            faces.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
    faces.append(tuple(range(seg))[::-1]); faces.append(tuple(range((len(profile)-1)*seg,len(profile)*seg)))
    return obj('lathe',verts,faces,m,0,0,bev)

def ring(m,center,axis,R,r,sx=1.0):
    a=Vector(axis).normalized(); u=Vector((0,0,1)).cross(a)
    u=u.normalized() if u.length>1e-3 else Vector((1,0,0)); v=a.cross(u)
    return cord(m,[Vector(center)+(u*math.cos(t)*sx+v*math.sin(t))*R for t in [i/96*2*math.pi for i in range(97)]],r)

def bust(m_skin,m_coat,m_coat2):
    """Neck, collar and shoulders under the head, so the item reads as worn."""
    def turn(profile,m,wr,seg=180):
        verts=[]; faces=[]
        for j,(rx,ry,z,cy) in enumerate(profile):
            for i in range(seg):
                t=i/seg*2*math.pi; d=Vector((math.sin(t),-math.cos(t),z))
                w=1+wr*noise.noise(d*3.0+Vector((0,0,j*0.35)))
                verts.append(Vector((math.sin(t)*rx*w,cy-math.cos(t)*ry*w,z)))
        for j in range(len(profile)-1):
            for i in range(seg):
                faces.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
        return obj('turn',verts,faces,m,0.04,1)
    turn([(0.46,0.46,-0.62,0.10),(0.47,0.48,-1.0,0.12),(0.54,0.52,-1.35,0.12)],m_skin,0.03)
    turn([(0.55,0.56,-1.12,0.12),(0.66,0.66,-1.30,0.12),(0.62,0.62,-1.38,0.12),(1.05,0.72,-1.55,0.14),(1.45,0.78,-1.90,0.14)],m_coat,0.07)
    turn([(0.58,0.59,-1.02,0.12),(0.66,0.67,-1.14,0.12),(0.70,0.70,-1.30,0.12)],m_coat2,0.09)

def kit():
    class K: pass
    k=K()
    k.wool=mat('wool','22251c','3d4130',0.92,kind='knit',bump=0.55,spec=0.25)
    k.wool2=mat('wool2','171912','2a2d22',0.95,kind='knit',bump=0.4,spec=0.2)
    k.cloth=mat('shemagh','4a452f','6d6443',0.93,kind='weave',scale=6,bump=0.6,spec=0.2)
    k.thread=mat('thread','6f6b55','8a856a',0.8)
    k.coat=mat('coat','262a1d','474b33',0.9,kind='weave',scale=3.5,bump=0.7,spec=0.25)
    k.coat2=mat('coat2','1b1d15','33362a',0.9,kind='weave',scale=4,bump=0.6,spec=0.2)
    k.skin=mat('skin','6b4534','8a5d47',0.55,kind='pebble',scale=7,bump=0.25)
    k.rubber=mat('rubber','0f100f','222320',0.46,kind='pebble',scale=4,bump=0.35,coat=0.15)
    k.olive=mat('olivrub','202417','383d27',0.5,kind='pebble',scale=4,bump=0.35,coat=0.1)
    k.strap=mat('strap','11120e','23241c',0.85,kind='weave',scale=8,bump=0.7,spec=0.3)
    k.metal=mat('metal','2b2b29','6b675c',0.36,0.95,'scratch',6,0.35)
    k.dark=mat('gunmetal','121314','34342f',0.42,0.85,'scratch',5,0.3)
    k.rust=mat('paint','2f3823','6a4a26',0.55,0.35,'scratch',3.2,0.5)
    k.glass=mat('lens','030605','0d1a17',0.04,0.55,'plain',1.5,0.0,0.9,1.0)
    k.amber=mat('amberlens','0c0904','2c1f0a',0.04,0.7,'plain',1.5,0.0,0.9,1.0)
    k.white=mat('fabric','8f8b7e','c2beb0',0.95,kind='weave',scale=7,bump=0.45,spec=0.2)
    k.red=mat('red','591a14','80291f',0.5,0.2,'scratch',5,0.3)
    return k

def balaclava():
    k=kit(); bust(k.skin,k.coat,k.coat2)
    def slot(d):   # the eye opening
        return d.y<0 and (d.x/0.56)**2+((d.z-0.075)/(0.135+0.02*abs(d.x)))**2<1
    shell(k.wool,0.035,0.022,lambda d:d.z>-0.86 and not slot(d),0.02)
    shell(k.skin,-0.012,0,lambda d:d.y<0 and (d.x/0.66)**2+((d.z-0.075)/0.22)**2<1)
    eyew=mat('eyew','8d8880','a9a49a',0.25); iris=mat('iris','23303a','3d5566',0.1,scale=9)
    for s in (-1,1):
        c=head(D(s*0.25,0.062),-0.062)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085,location=c,segments=32); o=bpy.context.object; o.data.materials.append(eyew); bpy.ops.object.shade_smooth()
        f=Vector((-s*0.02,-1,0)).normalized()
        lathe(iris,[(0.038,0),(0.028,0.008),(0.004,0.011)],c+f*0.078,f,32)
        lathe(k.rubber,[(0.015,0),(0.002,0.006)],c+f*0.089,f,24)
        for up,w in ((1,0.022),(-1,0.016)):   # lids
            seam(k.skin,[D(s*0.11,0.066),D(s*0.19,0.066+up*0.045),D(s*0.31,0.066+up*0.046),D(s*0.40,0.075)],-0.004,w)
        seam(k.wool2,[D(s*0.08,0.155),D(s*0.24,0.183),D(s*0.43,0.160)],0.006,0.016)   # brows
    rim=[D(0.56*math.cos(t),0.075+(0.135+0.02*abs(0.56*math.cos(t)))*math.sin(t)) for t in [i/24*2*math.pi for i in range(25)]]
    seam(k.wool2,rim,0.055,0.034); stitches(k.thread,rim,0.088)
    top=[D(0,-0.0+0.24),D(0,0.7),Vector((0,0,1)),D(0,0.6,True),D(0,-0.3,True)]
    seam(k.wool2,top,0.052,0.014,0.022); stitches(k.thread,[d+Vector((0.05,0,0)) for d in top],0.062,0.022)
    # scarf pulled up over the mouth, hanging in soft folds
    def scarf(d):
        x,y,z=d
        fold=0.050*math.sin(z*34+x*x*9+1.5*noise.noise(d*2.0))*smooth(-0.18,-0.5,z)+0.035*noise.noise(d*4.5)
        hang=smooth(-0.55,-0.95,z)*0.22
        return head(d,0.10+fold+hang)
    edge=lambda x:-0.215+0.07*math.exp(-(x/0.16)**2)-0.04*x*x
    shell(k.cloth,fn=scarf,keep=lambda d:-0.93<d.z<edge(d.x) and (d.y<0.45),solid=0.035)
    cord(k.cloth,[scarf(D(x,edge(x))) for x in [i/40*1.7-0.85 for i in range(41)]],0.026)
    ribbon(k.cloth,[D(0.85,-0.30),D(0.99,-0.12),D(0.7,0.0,True),Vector((0,1,-0.02))],0.11,0.075)
    ribbon(k.cloth,[D(-0.85,-0.30),D(-0.99,-0.12),D(-0.7,0.0,True),Vector((0,1,-0.02))],0.11,0.075)

def harness(k,off,z_top=0.42,anchor=0.62):
    """Head straps with buckles, from the sides of the facepiece round the back."""
    for s in (-1,1):
        for z0,z1 in ((0.30,z_top),(-0.02,0.02),(-0.40,-0.30)):
            a=D(s*anchor,z0); ribbon(k.strap,[a,Vector((s,0.05,(z0+z1)/2)),D(s*0.55,z1,True),Vector((0,1,z1))],0.085,off)
            d=Vector(a).slerp(Vector((s,0.05,(z0+z1)/2)).normalized(),0.22)
            p=head(d,off+0.035); n=p.normalized()
            ring(k.metal,p,n,0.055,0.014,1.25); ring(k.metal,p,n,0.028,0.009,1.8)
    ribbon(k.strap,[D(0,0.72),Vector((0,0,1)),D(0,0.6,True),D(0,0.1,True)],0.09,off)

def filter_can(k,center,axis,r,body):
    a=Vector(axis).normalized(); c=Vector(center)
    lathe(k.dark,[(r*0.52,-0.16),(r*0.52,0.0)],c,a,ribs=(36,0.05))
    lathe(body,[(r*0.82,0.0),(r*0.97,0.03),(r,0.07),(r,0.10),(r*0.95,0.12),(r*0.95,0.15),(r,0.17),(r,0.27),(r*0.97,0.31),(r*0.84,0.33)],c,a)
    lathe(k.metal,[(r*0.86,0.30),(r*0.90,0.345),(r*0.80,0.36),(r*0.76,0.335)],c,a)
    lathe(k.dark,[(r*0.76,0.31),(r*0.74,0.325)],c,a)
    u=a.orthogonal().normalized(); v=a.cross(u)
    for i in range(-3,4):
        h=r*0.21*i; w=math.sqrt(max(0.0,(r*0.76)**2-h*h))
        cord(k.metal,[c+a*0.337+u*h-v*w,c+a*0.337+u*h+v*w],0.011)
    for t in (0.075,0.225): ring(k.metal,c+a*t,a,r*1.008,0.008)

def mask1():
    k=kit(); bust(k.skin,k.coat,k.coat2)
    slot=lambda d:d.y<0 and (d.x/0.60)**2+((d.z-0.09)/0.17)**2<1
    shell(k.wool,0.03,0.018,lambda d:d.z>-0.86 and not slot(d),0.02)
    shell(k.skin,-0.012,0,lambda d:d.y<0 and (d.x/0.70)**2+((d.z-0.09)/0.25)**2<1)
    eyew=mat('eyew','8d8880','a9a49a',0.25)
    for s in (-1,1):
        c=head(D(s*0.25,0.07),-0.062)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.084,location=c,segments=32); o=bpy.context.object; o.data.materials.append(eyew); bpy.ops.object.shade_smooth()
        lathe(k.rubber,[(0.036,0),(0.004,0.012)],c+Vector((0,-0.081,0)),(0,-1,0),24)
        for up in (1,-1): seam(k.skin,[D(s*0.11,0.07),D(s*0.2,0.07+up*0.043),D(s*0.32,0.07+up*0.043),D(s*0.40,0.078)],-0.004,0.022)
        seam(k.wool2,[D(s*0.08,0.165),D(s*0.25,0.19),D(s*0.45,0.165)],0.006,0.018)
    rim=[D(0.60*math.cos(t),0.09+0.17*math.sin(t)) for t in [i/24*2*math.pi for i in range(25)]]
    seam(k.wool2,rim,0.05,0.034); stitches(k.thread,rim,0.082)
    def cup(d):
        x,y,z=d
        dome=g(x,z,0,-0.36,0.34,0.27)
        pleat=0.016*math.sin(z*48)*(1-g(x,z,0,-0.3,0.14,0.2))
        return head(d,0.045+0.20*dome+pleat*smooth(-0.62,-0.45,z))
    inside=lambda d:d.y<0 and (d.x/0.60)**2+((d.z+0.37)/(0.27-0.05*abs(d.x)))**2<1
    shell(k.white,fn=cup,keep=inside,solid=0.025,n=420)
    rim=[D(0.60*math.cos(t),-0.37+(0.27-0.05*abs(0.6*math.cos(t)))*math.sin(t)) for t in [i/32*2*math.pi for i in range(33)]]
    cord(k.strap,[cup(d) for d in path(rim,10)],0.024)
    cord(k.metal,[cup(D(x,-0.12-0.9*x*x))+Vector((0,-0.012,0)) for x in [i/20*0.36-0.18 for i in range(21)]],0.02)
    for s in (-1,1):
        p=cup(D(s*0.24,-0.40)); n=(p-Vector((0,0,-0.35))).normalized()
        lathe(k.dark,[(0.12,-0.04),(0.125,0.05),(0.10,0.07)],p,n,ribs=(24,0.04))
        lathe(k.metal,[(0.082,0.06),(0.075,0.085)],p,n)
        for i in (-1,0,1): cord(k.dark,[p+n*0.09+n.orthogonal().normalized()*i*0.035+n.cross(n.orthogonal()).normalized()*t for t in (-0.055,0.055)],0.008)
        ribbon(k.strap,[D(s*0.55,-0.27),Vector((s,0.0,0.05)),D(s*0.5,0.2,True),Vector((0,1,0.22))],0.055,0.07)
        ribbon(k.strap,[D(s*0.53,-0.47),Vector((s,0.05,-0.42)),Vector((0,1,-0.35))],0.055,0.07)

def mask2():
    k=kit(); bust(k.skin,k.coat,k.coat2)
    shell(k.wool2,0.02,0.02,lambda d:d.z>-0.86,0.0)
    snout=lambda d:0.20*g(d.x,d.z,0,-0.34,0.30,0.24)*smooth(0,0.5,-d.y)
    face=lambda d:head(d,0.085+snout(d)+0.006*noise.noise(d*5))
    top=lambda x:0.46-0.20*x*x
    inside=lambda d:d.y<0.0 and -0.80<d.z<top(d.x) and abs(d.x)<0.86-0.45*smooth(-0.35,-0.8,d.z)
    shell(k.rubber,fn=face,keep=inside,solid=0.04,n=420)
    pts=[D(x,top(x)) for x in [i/30*1.6-0.8 for i in range(31)]]
    cord(k.rubber,[face(d) for d in pts],0.045)
    for s in (-1,1):
        cord(k.rubber,[face(D(s*(0.80-0.45*smooth(-0.35,-0.8,z))*min(1,1.0),z)) for z in [top(0.8)-i/30*(top(0.8)+0.77) for i in range(31)]],0.04)
        d=D(s*0.33,0.085); a=Vector((s*0.30,-1,0.03)).normalized(); c=face(d)+a*0.0
        lathe(k.rubber,[(0.285,-0.12),(0.275,0.03),(0.245,0.055)],c,a)
        lathe(k.metal,[(0.245,0.04),(0.250,0.095),(0.225,0.115),(0.200,0.095),(0.200,0.07)],c,a)
        lathe(k.glass,[(0.205,0.06),(0.190,0.085),(0.130,0.103),(0.010,0.112)],c,a,bev=0)
        for i in range(8):
            u=a.orthogonal().normalized(); v=a.cross(u); t=i*math.pi/4+0.3
            lathe(k.dark,[(0.016,0),(0.012,0.012)],c+a*0.108+(u*math.cos(t)+v*math.sin(t))*0.225,a,12)
    c=face(D(0,-0.36)); a=Vector((0,-1,-0.22)).normalized()
    lathe(k.rubber,[(0.30,-0.14),(0.27,0.02),(0.24,0.06)],c,a)
    lathe(k.metal,[(0.245,0.04),(0.255,0.09),(0.23,0.115)],c,a,ribs=(40,0.035))
    filter_can(k,c+a*0.24,(0.06,-1,-0.30),0.36,k.rust)
    for s in (-1,1):   # exhale valves low on the cheeks
        d=D(s*0.42,-0.50); p=face(d); n=(d+Vector((0,-0.2,-0.1))).normalized()
        lathe(k.dark,[(0.11,-0.03),(0.105,0.06),(0.085,0.08)],p,n,ribs=(20,0.05))
        lathe(k.metal,[(0.06,0.07),(0.045,0.09),(0.005,0.095)],p,n)
    harness(k,0.06,0.48,0.78)

def mask3():
    k=kit(); bust(k.skin,k.coat,k.coat2)
    shell(k.wool,0.055,0.028,lambda d:d.z>-0.86 and not (d.y<0 and (d.x/0.80)**2+((d.z+0.15)/0.72)**2<1),0.03)
    hoodrim=[D(0.80*math.cos(t),-0.15+0.72*math.sin(t)) for t in [i/32*2*math.pi for i in range(33)]]
    seam(k.coat2,hoodrim,0.085,0.055); stitches(k.thread,hoodrim,0.14)
    bulge=lambda d:0.24*g(d.x,d.z,0,-0.38,0.33,0.27)*smooth(0,0.5,-d.y)+0.04*g(d.x,d.z,0,0.08,0.6,0.3)
    face=lambda d:head(d,0.11+bulge(d))
    el=lambda d,rx,rz,cz:(d.x/rx)**2+((d.z-cz)/rz)**2
    visor=lambda d:d.y<0 and abs(d.x/0.64)**2.6+abs((d.z-0.085)/(0.27-0.05*math.exp(-(d.x/0.14)**2)*(d.z<0.085)))**2.6<1
    shell(k.olive,fn=face,keep=lambda d:d.y<0 and el(d,0.79,0.72,-0.15)<1 and not visor(d),solid=0.045,n=460)
    shell(k.amber,fn=lambda d:head(d,0.135+bulge(d)*0.6+0.035*max(0,1-el(d,0.64,0.27,0.085))),keep=visor,solid=0.01,n=520)
    def sq(t,p=2/2.6): return math.copysign(abs(math.cos(t))**p,math.cos(t)),math.copysign(abs(math.sin(t))**p,math.sin(t))
    vr=[]
    for i in range(81):
        cx,cz=sq(i/80*2*math.pi); x=0.64*cx
        vr.append(D(x,0.085+(0.27-(0.05*math.exp(-(x/0.14)**2) if cz<0 else 0))*cz))
    cord(k.dark,[head(d,0.15+bulge(d)*0.8) for d in vr],0.050)
    cord(k.metal,[head(d,0.19+bulge(d)*0.8) for d in vr],0.014)
    for i in range(0,80,10):
        p=head(vr[i],0.195+bulge(vr[i])*0.8); lathe(k.metal,[(0.026,0),(0.02,0.018)],p,p.normalized(),16)
    cord(k.dark,[face(D(0.79*math.cos(t),-0.15+0.72*math.sin(t))) for t in [i/64*2*math.pi for i in range(65)]],0.032)
    c=face(D(0,-0.40)); a=Vector((0,-1,-0.20)).normalized()
    lathe(k.dark,[(0.25,-0.10),(0.23,0.06),(0.19,0.09)],c,a)
    lathe(k.metal,[(0.17,0.08),(0.175,0.12),(0.14,0.135)],c,a,ribs=(30,0.04))
    u=a.orthogonal().normalized(); v=a.cross(u)
    for i in range(-2,3):
        w=math.sqrt(max(0,0.13**2-(i*0.05)**2)); cord(k.dark,[c+a*0.14+v*i*0.05+u*t for t in (-w,w)],0.012)
    for s in (-1,1):
        p=face(D(s*0.42,-0.42)); ax=Vector((s*0.78,-0.66,-0.30)).normalized()
        lathe(k.olive,[(0.20,-0.12),(0.17,0.08)],p,ax)
        filter_can(k,p+ax*0.17,ax,0.27,k.rust)
    lathe(k.red,[(0.035,0),(0.028,0.03),(0.004,0.035)],head(D(0.5,0.45),0.16),D(0.5,0.45),20)
    harness(k,0.11,0.55,0.80)
