"""Balaclava and the three masks. Used by render.py.

The covers are built round a real head form: the skull, face and neck of the MakeHuman base mesh (CC0 1.0,
makehumancommunity.org, via the npm package ara3d-data), packed at the end of this file. Cloth is a taut
membrane over that head with folds and knitting laid on it; rubber parts are signed distance fields fused into one skin and
meshed with surface nets. Needs only bpy and the numpy that comes with it."""
import bpy, math, random, zlib, base64
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

# ---------- numbers ----------
def sstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def smin(a,b,k):
    h=np.clip(0.5+0.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def unit(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)

def noise3(p,seed=0):
    """Smooth value noise in -1..1 at the points p (...,3)."""
    p=np.asarray(p,float); i=np.floor(p).astype(np.int64); f=p-i; f=f*f*f*(f*(f*6-15)+10); out=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                h=(i[...,0]+dx)*374761393+(i[...,1]+dy)*668265263+(i[...,2]+dz)*2147483647+seed*144665
                h=(h^(h>>13))*1274126177; h=((h^(h>>16))&0xffff)/32767.5-1
                w=(f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2])
                out=out+h*w
    return out
def fbm(p,oct=4,seed=0):
    p=np.asarray(p,float); return sum(noise3(p*2**k,seed+k)*0.5**k for k in range(oct))/1.6

def refine(a,k,axis,wrap=False):
    """Cubic B-spline refinement of a grid by k along one axis."""
    a=np.moveaxis(np.asarray(a,float),axis,0); n=len(a); m=n*k if wrap else (n-1)*k+1
    t=np.arange(m)/k; i=np.floor(t).astype(int); f=(t-i).reshape((-1,)+(1,)*(a.ndim-1))
    w=((1-f)**3/6,(3*f**3-6*f*f+4)/6,(-3*f**3+3*f*f+3*f+1)/6,f**3/6)
    g=lambda j: a[j%n] if wrap else a[np.clip(j,0,n-1)]
    return np.moveaxis(sum(w[q]*g(i+q-1) for q in range(4)),0,axis)

def blur(a,s):
    """Gaussian blur, s in cells."""
    r=int(3*s+1); k=np.exp(-0.5*(np.arange(-r,r+1)/s)**2); k/=k.sum()
    for ax in range(a.ndim):
        b=np.moveaxis(a,ax,0); pad=np.concatenate([np.repeat(b[:1],r,0),b,np.repeat(b[-1:],r,0)])
        a=np.moveaxis(sum(k[j]*pad[j:j+len(b)] for j in range(2*r+1)),0,ax)
    return a

# ---------- the head ----------
_H={}
def head_mesh():
    if 'mesh' not in _H:
        raw=zlib.decompress(base64.b85decode(HEAD.replace('\n',''))); n,m=np.frombuffer(raw,'<u4',2)
        v=np.cumsum(np.frombuffer(raw,'<i2',3*n,8).reshape(3,n),1).T/8000
        f=np.cumsum(np.frombuffer(raw,'<i2',4*m,8+6*n).astype(int)).reshape(m,4)
        _H['mesh']=v,f
    return _H['mesh']

LO=np.array([-1.72,-1.96,-2.2]); HI=np.array([1.72,1.52,1.72]); CELL=0.04
def head_field():
    """Signed distance to the head on a coarse grid."""
    if 'sdf' not in _H:
        v,f=head_mesh(); t=BVHTree.FromPolygons(v.tolist(),f.tolist())
        ax=[np.arange(LO[i],HI[i]+1e-6,CELL) for i in range(3)]; out=np.empty([len(a) for a in ax])
        for i,x in enumerate(ax[0]):
            for j,y in enumerate(ax[1]):
                for k,z in enumerate(ax[2]):
                    q,n,_,d=t.find_nearest((x,y,z)); out[i,j,k]=math.copysign(d,n.dot(Vector((x,y,z))-q))
        # fill the mouth cavity and the eye sockets
        X,Y,Z=np.meshgrid(*ax,indexing='ij'); e=np.sqrt((X/0.52)**2+((Y+0.93)/0.47)**2+((Z+0.45)/0.40)**2)-1; out=np.where((e<0)&(out>0),-out,out); out=np.minimum(out,(e+0.12)*0.4)
        for s in (-1,1): out=np.minimum(out,np.sqrt((X-s*0.293)**2+(Y+1.27)**2+(Z-0.157)**2)-0.155)
        _H['sdf']=out
    return _H['sdf']

def sample(field,p):
    """Trilinear lookup of a coarse field at points."""
    g=np.clip((np.asarray(p)-LO)/CELL,0,np.array(field.shape)-1.001); i=g.astype(int); f=g-i; out=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                w=(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
                out=out+w*field[i[...,0]+a,i[...,1]+b,i[...,2]+c]
    return out
def hit(field,o,d,iso,far=2.0):
    """Outermost point along the rays o+t*d where the field falls to iso."""
    t=np.full(d.shape[:-1],far)
    for _ in range(90): t=t-np.clip((sample(field,o+d*t[...,None])-iso)*0.7,-0.05,0.15)
    return o+d*t[...,None]
def front(field,x,z,iso):
    """Point of the surface seen from the front at (x,z)."""
    o=np.stack(np.broadcast_arrays(np.asarray(x,float),0.0,z),-1); return hit(field,o,np.broadcast_to([0,-1.0,0],o.shape),iso)
def gradient(field,p,e=0.03):
    return unit(np.stack([sample(field,p+np.eye(3)[i]*e)-sample(field,p-np.eye(3)[i]*e) for i in range(3)],-1))

# ---------- meshes ----------
def add(name,v,f,m,uv=None):
    """Mesh object from numpy arrays; f is (n,4) or a list."""
    me=bpy.data.meshes.new(name); v=np.asarray(v,float).reshape(-1,3)
    if isinstance(f,np.ndarray):
        used,f2=np.unique(f,return_inverse=True); f=f2.reshape(f.shape); v=v[used]; uv=None if uv is None else np.asarray(uv,'f').reshape(-1,2)[used]
        me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f').ravel())
        k=f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype('i').ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i'))
        me.update(calc_edges=True); me.validate()
    else: me.from_pydata(v.tolist(),[],f); me.update()
    if uv is not None:
        me.uv_layers.new(name='uv').data.foreach_set('uv',np.asarray(uv,'f').reshape(-1,2)[f.ravel()].ravel())
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    return o

def nets(name,field,lo,cell,m):
    """Surface nets: mesh of the zero set of a dense field (negative inside)."""
    F=field.astype(np.float32); s=F<0; n=np.array(F.shape)
    c=np.zeros(n-1,np.int8)
    for a in (0,1):
        for b in (0,1):
            for d in (0,1): c+=s[a:n[0]-1+a,b:n[1]-1+b,d:n[2]-1+d]
    act=np.argwhere((c>0)&(c<8)); idx=np.full(n-1,-1,np.int32); idx[tuple(act.T)]=np.arange(len(act))
    acc=np.zeros((len(act),3)); cnt=np.zeros(len(act))
    for ax in range(3):
        for a in (0,1):
            for b in (0,1):
                p=act.copy(); o=[i for i in range(3) if i!=ax]; p[:,o[0]]+=a; p[:,o[1]]+=b; q=p.copy(); q[:,ax]+=1
                f0=F[tuple(p.T)]; f1=F[tuple(q.T)]; x=(f0<0)!=(f1<0); t=np.where(x,f0/np.where(x,f0-f1,1),0)
                pt=p.astype(float); pt[:,ax]+=t; acc+=pt*x[:,None]; cnt+=x
    v=acc/cnt[:,None]*cell+lo; quads=[]
    for ax in range(3):
        sl=[slice(1,-1)]*3; sl[ax]=slice(0,-1); a=[slice(1,-1)]*3; a[ax]=slice(1,None)
        s0=s[tuple(sl)]; s1=s[tuple(a)]; e=np.argwhere(s0!=s1); off=np.array([1,1,1]); off[ax]=0; e=e+off
        fl=s[tuple(e.T)]; o1,o2=[(1,2),(2,0),(0,1)][ax]
        g=lambda i,j:(lambda q:idx[tuple(q.T)])(e-np.eye(3,dtype=int)[o1]*i-np.eye(3,dtype=int)[o2]*j)
        q=np.stack([g(1,1),g(0,1),g(0,0),g(1,0)],1); q[~fl]=q[~fl][:,::-1]; quads.append(q)
    q=np.concatenate(quads); q=q[(q>=0).all(1)]
    return add(name,v,q,m)

def grid_faces(nv,nu,wrap=True):
    j,i=np.mgrid[0:nv-1,0:nu if wrap else nu-1]; k=(i+1)%nu
    return np.stack([j*nu+i,j*nu+k,(j+1)*nu+k,(j+1)*nu+i],-1).reshape(-1,4)

def sweep(name,m,pts,up,section,closed=False,uvs=(1,1)):
    """Runs a closed cross-section (k,2: across, up) along a polyline; up is the surface normal at each point."""
    pts=np.asarray(pts,float); up=np.asarray(up,float); n=len(pts); sec=np.asarray(section,float); k=len(sec)
    t=np.roll(pts,-1,0)-np.roll(pts,1,0)
    if not closed: t[0]=pts[1]-pts[0]; t[-1]=pts[-1]-pts[-2]
    t=unit(t); side=unit(np.cross(t,up)); nrm=np.cross(side,t)
    if sec.ndim==2: sec=np.repeat(sec[None],n,0)
    else: k=sec.shape[1]
    v=pts[:,None]+side[:,None]*sec[:,:,:1]+nrm[:,None]*sec[:,:,1:]
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]); 
    if closed: v=np.concatenate([v,v[:1]]); L=np.append(L,L[-1]+np.linalg.norm(pts[0]-pts[-1]))
    w=np.concatenate([v,v[:,:1]],1); nn=len(v); per=np.linspace(0,1,k+1)
    uv=np.stack(np.broadcast_arrays(L[:,None]*uvs[0],per[None]*uvs[1]),-1)
    f=grid_faces(nn,k+1,False)[:,::-1]
    o=add(name,w,f,m,uv)
    if not closed:
        for e in (0,nn-1): add(name+'cap',np.concatenate([v[e],v[e].mean(0)[None]]),[(i,(i+1)%k,k) for i in range(k)],m)
    return o
def rounded(w,h,r=None,k=6):
    """Rounded rectangle section, w by h, sitting on the surface."""
    r=min(w,h)*0.45 if r is None else r; out=[]
    for cx,cy,a0 in ((w/2-r,h-r,0),(-w/2+r,h-r,90),(-w/2+r,r,180),(w/2-r,r,270)):
        for i in range(k+1): a=math.radians(a0+90*i/k); out.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return np.array(out)
def disc(r,k=16): a=np.arange(k)/k*2*math.pi; return np.stack([np.cos(a)*r,np.sin(a)*r],1)
def smooth_path(pts,n=200,closed=False):
    """Catmull-Rom through the points, evenly spaced."""
    p=np.asarray(pts,float); m=len(p); seg=m if closed else m-1; t=np.linspace(0,seg,n*4,endpoint=not closed); i=np.minimum(t.astype(int),seg-1); f=(t-i)[:,None]
    g=(lambda j:p[j%m]) if closed else (lambda j:np.where((j<0)[:,None],2*p[0]-p[1],np.where((j>=m)[:,None],2*p[-1]-p[-2],p[np.clip(j,0,m-1)])))
    a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
    q=0.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
    if closed: q=np.concatenate([q,q[:1]])
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); s=np.linspace(0,L[-1],n,endpoint=not closed)
    return np.stack([np.interp(s,L,q[:,i]) for i in range(q.shape[1])],1)

def frame(axis):
    a=unit(axis); u=np.cross(a,(0,0,1.0)); u=unit(u) if np.linalg.norm(u)>1e-3 else np.array([1.0,0,0]); return a,u,np.cross(u,a)
def lathe(m,profile,center,axis,seg=128,knurl=None,sharp=0.006):
    """Turned part. profile: (radius, height). knurl: (count, depth, from height, to height)."""
    a,u,v=frame(axis); P=[]
    pr=[tuple(p) for p in profile]
    if pr[0][0]>1e-4: pr=[(1e-4,pr[0][1])]+pr
    if pr[-1][0]>1e-4: pr=pr+[(1e-4,pr[-1][1])]
    # round the corners
    out=[pr[0]]
    for p,q,r in zip(pr,pr[1:],pr[2:]):
        p,q,r=map(np.array,(p,q,r)); l1=np.linalg.norm(p-q); l2=np.linalg.norm(r-q); d=min(sharp,l1*0.45,l2*0.45)
        A=q+(p-q)/max(l1,1e-9)*d; B=q+(r-q)/max(l2,1e-9)*d
        for t in (0,0.33,0.67,1): out.append(tuple((1-t)**2*A+2*t*(1-t)*q+t*t*B))
    out.append(pr[-1]); pr=np.array(out)
    if knurl:  # more rings where the knurl runs
        z=[]
        for p,q in zip(pr,pr[1:]):
            c=max(1,int(np.linalg.norm(q-p)/0.03)); z+= [p+(q-p)*i/c for i in range(c)]
        pr=np.array(z+[pr[-1]])
    th=np.arange(seg)/seg*2*math.pi; r=np.repeat(pr[:,:1],seg,1)
    if knurl:
        n,dep,z0,z1=knurl; on=((pr[:,1]>=z0)&(pr[:,1]<=z1))[:,None]; r=r-on*dep*sstep(-0.35,0.35,np.sin(th*n))
    V=np.asarray(center,float)+a*pr[:,1][:,None,None]+(u*np.cos(th)[:,None]+v*np.sin(th)[:,None])[None]*r[...,None]
    return add('lathe',V,grid_faces(len(pr),seg)[:,::-1],m)

def capsule(p,a,b,r):
    a=np.asarray(a,float); b=np.asarray(b,float); d=b-a; h=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-h[...,None]*d,axis=-1)-r
def rod(p,c,axis,r,h0,h1,rnd=0.02,taper=0.0):
    """Cylinder along axis from height h0 to h1, radius r (plus taper per unit height)."""
    a=unit(axis); q=p-np.asarray(c,float); h=q@a; d=np.sqrt(np.maximum((q*q).sum(-1)-h*h,0)); x=d-(r+taper*h)+rnd; y=np.abs(h-(h0+h1)/2)-(h1-h0)/2+rnd
    return np.minimum(np.maximum(x,y),0)+np.sqrt(np.maximum(x,0)**2+np.maximum(y,0)**2)-rnd
def torus(p,c,axis,R,r):
    a=unit(axis); q=p-np.asarray(c,float); h=q@a; d=np.sqrt(np.maximum((q*q).sum(-1)-h*h,0)); return np.sqrt((d-R)**2+h*h)-r

class Solid:
    """Dense distance field round the head to which moulded features are fused."""
    def __init__(s,k=3,lo=(-1.2,-1.96,-1.72),hi=(1.2,0.9,1.5)):
        i=np.round((np.array(lo)-LO)/CELL).astype(int).clip(0); j=np.round((np.array(hi)-LO)/CELL).astype(int); s.cut=tuple(slice(a,b) for a,b in zip(i,j)); s.k=k; s.cell=CELL/k; s.lo=LO+i*CELL
    def fine(s,f):
        f=f[s.cut]
        for ax in range(3): f=refine(f,s.k,ax).astype(np.float32)
        return f
    def start(s,f): s.F=s.fine(f); s.ax=[(s.lo[i]+np.arange(s.F.shape[i])*s.cell).astype(np.float32) for i in range(3)]; return s
    def grid(s): return np.meshgrid(*s.ax,indexing='ij',sparse=True)
    def box(s,c,R):
        sl=tuple(slice(max(0,int((c[i]-R-s.lo[i])/s.cell)),max(0,int((c[i]+R-s.lo[i])/s.cell)+2)) for i in range(3))
        return sl,np.stack(np.meshgrid(*[s.ax[i][sl[i]] for i in range(3)],indexing='ij'),-1)
    def fuse(s,fn,c,R,k=0.05): sl,p=s.box(c,R); s.F[sl]=smin(s.F[sl],fn(p),k)
    def carve(s,fn,c,R,k=0.03): sl,p=s.box(c,R); s.F[sl]=smax(s.F[sl],-fn(p),k)
    def mesh(s,name,m): return nets(name,s.F,s.lo,s.cell,m)

# ---------- materials ----------
def lin(h):
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92) if x<0.04045 else ((x+0.055)/1.055)**2.4 for x in v)+(1,)

class Mat:
    """Small helper for shader graphs. Sockets are passed around; numbers and colours are set."""
    def __init__(s,name,metal=0.0,spec=0.5):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.nt=s.m.node_tree; s.b=s.nt.nodes['Principled BSDF']
        s.b.inputs['Metallic'].default_value=metal; s.b.inputs['Specular IOR Level'].default_value=spec; s.co=s.n('ShaderNodeTexCoord').outputs['Object']; s.nrm=None
    def n(s,t,inp={},**kw):
        q=s.nt.nodes.new(t)
        for k,v in kw.items(): setattr(q,k,v)
        for k,v in inp.items(): s.set(q.inputs[k],v)
        return q
    def set(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.nt.links.new(v,sock)
        else: sock.default_value=v
    def noise(s,scale,detail=6,rough=0.6,dist=0.0,stretch=None):
        co=s.co
        if stretch: co=s.n('ShaderNodeMapping',{'Vector':co,'Scale':stretch}).outputs[0]
        return s.n('ShaderNodeTexNoise',{'Vector':co,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}).outputs['Fac']
    def ramp(s,x,a,b,lo=0.0,hi=1.0):
        return s.n('ShaderNodeMapRange',{'Value':x,'From Min':a,'From Max':b,'To Min':lo,'To Max':hi},interpolation_type='SMOOTHSTEP').outputs[0]
    def math(s,op,a,b=0.0): return s.n('ShaderNodeMath',{0:a,1:b},operation=op,use_clamp=op in('ADD',)).outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        q=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); 
        for k,v in ((0,f),(6,a),(7,b)): s.set(q.inputs[k],v)
        return q.outputs[2]
    def ao(s,dist,inside=False): return s.n('ShaderNodeAmbientOcclusion',{'Distance':dist},samples=8,inside=inside).outputs['AO']
    def up(s): return s.n('ShaderNodeSeparateXYZ',{'Vector':s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs['Z']
    def point(s): return s.n('ShaderNodeNewGeometry').outputs['Pointiness']
    def edge(s,r=0.02):
        """1 on convex edges (bevelled normal against the true one)."""
        a=s.n('ShaderNodeBevel',{'Radius':r},samples=6).outputs[0]; g=s.n('ShaderNodeNewGeometry').outputs['Normal']
        return s.math('SUBTRACT',1.0,s.n('ShaderNodeVectorMath',{0:a,1:g},operation='DOT_PRODUCT').outputs['Value'])
    def bump(s,h,strength,dist):
        q=s.n('ShaderNodeBump',{'Height':h,'Strength':strength,'Distance':dist})
        if s.nrm: s.set(q.inputs['Normal'],s.nrm)
        s.nrm=q.outputs[0]
    def image(s,img,uv_scale=(1,1)):
        uv=s.n('ShaderNodeMapping',{'Vector':s.n('ShaderNodeTexCoord').outputs['UV'],'Scale':(*uv_scale,1)}).outputs[0]
        return s.n('ShaderNodeTexImage',{'Vector':uv},image=img,interpolation='Cubic').outputs[0]
    def out(s,color,rough,**kw):
        s.set(s.b.inputs['Base Color'],color); s.set(s.b.inputs['Roughness'],rough)
        for k,v in kw.items(): s.set(s.b.inputs[k.replace('_',' ')],v)
        if s.nrm: s.set(s.b.inputs['Normal'],s.nrm)
        return s.m

def picture(name,h):
    """Grey image from a height map (rows from the bottom)."""
    im=bpy.data.images.new(name,h.shape[1],h.shape[0],float_buffer=True,is_data=True)
    a=np.ones((*h.shape,4),'f'); a[...,:3]=h[...,None]; im.pixels.foreach_set(a.ravel()); im.pack(); return im

def knit_tile(px=72,rib=2):
    """rib x rib knitting, one repeat: raised V-stitch columns and sunken purl columns. 0..1"""
    n=2*rib; rows=4; y,x=np.mgrid[0:rows*px,0:n*px]/px; H=np.zeros(x.shape)
    for c in range(n):
        for r in range(-1,rows+1):
            if c<rib:      # two leaning strands
                for s in (-1,1):
                    a=0.42; X=x-(c+0.5+s*0.235); Y=(y-(r+0.5))*0.9; U=X*math.cos(a)-s*Y*math.sin(a); V=s*X*math.sin(a)+Y*math.cos(a)
                    d=(U/0.235)**2+(V/0.66)**2; H=np.maximum(H,0.50+0.42*np.sqrt(np.clip(1-d,0,1))*(d<1)+0.035*np.sin((U*9+V*3)*6.28)*(d<0.9))
            else:          # purl loops
                Y=y-(r+0.5)-0.16*np.cos((x-c)*6.283); d=(Y/0.34)**2; H=np.maximum(H,(0.16+0.26*np.sqrt(np.clip(1-d,0,1)))*(d<1)*((x>=c)&(x<c+1)))
    rp=0.5+0.5*np.tanh(2.2*np.cos((x-rib/2)/n*6.283)+0.2); return H*0.7+0.3*rp
def weave_tile(px=16,n=8):
    """Plain weave, n x n threads. 0..1"""
    y,x=np.mgrid[0:n*px,0:n*px]/px; a=np.sin(np.pi*(x%1)); b=np.sin(np.pi*(y%1)); o=((np.floor(x)+np.floor(y))%2)
    return np.where(o>0,a*(0.55+0.45*b),b*(0.55+0.45*a))

# ---------- cloth ----------
def drape(nu=140,nv=120,iso=0.06,soft=1.0,low=-1.6,taut=160):
    """A hood stretched over the head: points (nv,nu,3), rows from the crown down, column 0 at the back."""
    H=smin(blur(head_field(),1.6*soft),blur(head_field(),0.7),0.10); H=smax(H,np.abs(np.arange(LO[0],HI[0]+1e-6,CELL))[:,None,None]-0.80,0.08); u=np.arange(nu)/nu*2*math.pi
    k=int(nv*0.52); lat=np.linspace(88.5,-8,k); P=np.empty((nv,nu,3)); side=np.stack([-np.sin(u),np.cos(u),0*u],1); dn=math.radians(8)
    for j in range(nv):
        if j<k: e=math.radians(lat[j]); P[j]=hit(H,np.array([0,-0.42,0.25]),side*math.cos(e)+np.array([0,0,math.sin(e)]),iso,1.5)
        else:
            t=(j-k+1)/(nv-k); o=np.array([0,-0.42+0.30*float(sstep(0.35,0.95,t)),0.25+(low-0.25)*t]); d=side*math.cos(dn)-np.array([0,0,math.sin(dn)]); r=np.linalg.norm(hit(H,o,d,iso,1.5)-o,axis=1)
            P[j]=o+d*np.minimum(r,0.98-0.18*float(sstep(0.0,0.5,t))+0.42*float(sstep(0.6,1.0,t)))[:,None]     # the hem does not run out over the shoulders
    # pull it tight: a membrane that bridges the hollows but stays off the skin
    w=(sstep(k*0.45,k*0.9,np.arange(nv))*sstep(nv,nv-12,np.arange(nv)))[:,None,None]
    for _ in range(taut):
        Q=P.copy(); Q[1:-1]=(P[:-2]+P[2:]+np.roll(P,1,1)[1:-1]+np.roll(P,-1,1)[1:-1])/4; P=P+(Q-P)*w; P=P+gradient(H,P)*np.clip(iso-sample(H,P),0,0.05)[...,None]
    F=np.fft.rfft(P,axis=1); F[:,4:]=0; return P+(np.fft.irfft(F,nu,1)-P)*sstep(-1.05,-1.45,P[...,2].mean(1))[:,None,None]     # an even bib

def grid_normals(P):
    return unit(np.cross(np.gradient(P,axis=0),np.roll(P,-1,1)-np.roll(P,1,1)))

# ---------- studio ----------
def studio(sc):
    """Softbox key, two cold rims and a weak fill, instead of the plain suns the other icons use."""
    bg=sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(0.30,0.33,0.38,1); bg.inputs['Strength'].default_value=0.25
    def area(loc,to,size,watts,col,sy=None):
        l=bpy.data.lights.new('a','AREA'); l.energy=watts; l.color=col; l.size=size
        if sy: l.shape='RECTANGLE'; l.size_y=sy
        o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(loc)-Vector(to)).to_track_quat('Z','Y').to_euler()
    c=(0,-0.6,-0.1)
    area((-2.6,-5.2,3.4),c,1.6,620,(1.0,0.94,0.85))
    area((3.6,2.6,2.4),c,1.0,620,(0.80,0.90,1.0),2.6)
    area((-3.8,1.6,1.2),c,0.9,480,(0.86,0.93,1.0),2.8)
    area((4.5,-4.0,-0.6),c,3.0,45,(0.75,0.85,1.0))
    sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0.15

# ---------- shared parts ----------
def skin():
    s=Mat('skin',spec=0.4); red=s.noise(3.2,5); fine=s.noise(26,6)
    c=s.mix(s.ramp(red,0.35,0.65),lin('5c463b'),lin('7a6050')); c=s.mix(s.ramp(fine,0.45,0.75,0,0.35),c,lin('4a3027')); c=s.mix(s.ramp(s.ao(0.10),0.35,0.95,0.75,0),c,lin('2a1812'))
    s.bump(s.noise(60,3),0.25,0.01); s.bump(s.n('ShaderNodeTexVoronoi',{'Vector':s.co,'Scale':75.0}).outputs['Distance'],0.2,0.006)
    return s.out(c,0.5,Subsurface_Weight=0.12,Subsurface_Scale=0.05)

def face_in_slot(slot):
    """The wearer: only what shows through an eye opening."""
    v,f=head_mesh(); near=(slot(v)[f].min(1)<3.5)&(v[f][:,:,1].max(1)<-0.6); o=add('face',v,f[near],skin()); md=o.modifiers.new('s','SUBSURF'); md.levels=md.render_levels=2
    hair=Mat('brow',spec=0.3).out(lin('1d1510'),0.6); H=head_field(); r=np.random.default_rng(5); n=2600; t=r.uniform(0,1,n); sd=np.where(r.uniform(size=n)<0.5,-1,1)
    x=sd*(0.10+0.42*t); z=0.345+0.055*np.sin(t*2.4)-0.03*t+r.normal(size=n)*0.020*(1.15-t); q=front(H,x,z,0.0); d=unit(np.stack([sd*(0.35+0.9*t),np.full(n,-0.35),0.75-0.9*t],1)+r.normal(size=(n,3))*0.18); curls('brows',np.stack([q-d*0.004,q+d*0.035,q+d*0.07+np.stack([sd*0.012,0*x+0.012,0*x-0.006],1)],1),hair,0.0028)
    e=Mat('eyeball',spec=0.6); d=e.n('ShaderNodeVectorMath',{0:e.co,1:(0.0,-1.0,0.0)},operation='DOT_PRODUCT').outputs['Value']
    c=e.mix(e.ramp(d,0.905,0.918),lin('7d756e'),lin('14191b')); c=e.mix(e.ramp(d,0.955,0.972),c,lin('4a5553')); c=e.mix(e.ramp(d,0.984,0.988),c,lin('020202')); m=e.out(c,0.07,Coat_Weight=1.0)
    for s in (-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(s*0.293,-1.268,0.157),segments=48,ring_count=32); q=bpy.context.object; q.scale=(0.142,)*3; q.rotation_euler=(0.04,0,0.10); q.data.materials.append(m); bpy.ops.object.shade_smooth()

def yarn(name,dark,light,tile,scale,sheen=0.5,depth=0.02,dirt='4a4334'):
    s=Mat(name,spec=0.15); h=s.image(tile,scale); big=s.noise(2.6,7,0.65)
    c=s.mix(s.ramp(big,0.36,0.66),dark,light); c=s.mix(s.ramp(h,0.15,0.75,0.86,0.0),c,(0.003,0.003,0.003,1))
    c=s.mix(s.ramp(s.noise(70,3),0.45,0.8,0,0.5),c,s.mix(0.5,light,lin('8a8672')))       # melange fibres
    c=s.mix(s.ramp(s.noise(1.7,8,0.7,0.6),0.56,0.76,0,0.55),c,lin(dirt))                 # dust
    s.bump(h,0.9,depth); s.bump(s.noise(95,3,0.7),0.35,0.012)
    return s.out(c,0.92,Sheen_Weight=sheen,Sheen_Roughness=0.45,Sheen_Tint=(0.75,0.75,0.7,1))

def fuzz(P,N,n,length,m,seed=3,keep=None):
    """Loose fibres standing off a knitted surface."""
    r=np.random.default_rng(seed); j=r.integers(2,P.shape[0]-2,n); i=r.integers(0,P.shape[1],n)
    if keep is not None: k=keep[j,i]; j=j[k]; i=i[k]; n=len(j)
    p=P[j,i]; d=unit(N[j,i]*0.8+r.normal(size=(n,3))*0.75); L=length*r.uniform(0.3,1,n)[:,None]; q=unit(d+r.normal(size=(n,3))*0.7)
    pts=np.stack([p,p+d*L*0.5,p+d*L*0.5+q*L*0.5],1)
    return curls('fuzz',pts,m,0.0009)
def curls(name,pts,m,rad):
    n=len(pts); c=bpy.data.hair_curves.new(name); c.add_curves([3]*n); c.attributes['position'].data.foreach_set('vector',pts.astype('f').ravel())
    a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.full(n*3,rad,'f'))
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); c.materials.append(m); return o

def rolls(Q,a,freq,z0,z1,sag=0.10,seed=0):
    """Folds of slack cloth sagging round the neck: height above the taut sheet."""
    nu=Q.shape[1]; ph=(np.arange(nu)/nu-0.5)*2*math.pi; z=Q[...,2]; c=np.stack([np.sin(ph)[None]*1.0+0*z,np.cos(ph)[None]+0*z,z*1.6],-1)
    s=z+sag*np.cos(ph)[None]+0.13*noise3(c*1.5,seed)+0.05*noise3(c*4,seed+1); w=np.cos(s*freq)*0.5+0.5; m=sstep(-0.45,0.35,noise3(c*1.9+3,seed+2))
    fine=np.cos((s*2.3+0.25*noise3(c*2.2,seed+5))*freq)*0.5+0.5
    return a*(w**1.6*(0.35+0.65*m)+0.22*fine**2*(1-m))*sstep(z0,z1,z)
def cloth_uv(Q,ribs,turns):
    """u counts repeats round the head, v runs along the cloth."""
    nv,nu=Q.shape[:2]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=2).mean(1))]); 
    return np.stack(np.broadcast_arrays(np.arange(nu+1)/nu*ribs,L[:,None]*turns),-1)
def closed_grid(Q): return np.concatenate([Q,Q[:,:1]],1)

def contour(S,c,n=240):
    """Outline S=1 of a field on the cloth grid, walked round the middle c (row, column)."""
    out=[]
    for a in np.arange(n)/n*2*math.pi:
        t=np.linspace(0,1,900)*np.array(S.shape).max()*0.6; r=c[0]+np.sin(a)*t; k=c[1]+np.cos(a)*t; ok=(r>=0)&(r<S.shape[0]-1); r=r[ok]; k=k[ok]
        v=S[r.astype(int),k.astype(int)%S.shape[1]]; j=int(np.argmax(v>1)); out.append((r[j],k[j]))
    return np.array(out)
def on_grid(Q,rc):
    r=np.clip(rc[:,0],0,Q.shape[0]-1.001); k=rc[:,1]; i=r.astype(int); j=np.floor(k).astype(int); a=(r-i)[:,None]; b=(k-j)[:,None]; n=Q.shape[1]
    return Q[i,j%n]*(1-a)*(1-b)+Q[i+1,j%n]*a*(1-b)+Q[i,(j+1)%n]*(1-a)*b+Q[i+1,(j+1)%n]*a*b

def thread(m,pts,nrm,r=0.008,on=0.042,off=0.026,lift=0.0):
    """A line of stitches."""
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]); s=0.0
    while s+on<L[-1]:
        t=np.linspace(s,s+on,7); p=np.stack([np.interp(t,L,pts[:,i]) for i in range(3)],1); q=unit(np.stack([np.interp(t,L,nrm[:,i]) for i in range(3)],1))
        p=p+q*(lift+r*0.9*np.sin(np.linspace(0,math.pi,7)))[:,None]; sweep('stitch',m,p,q,disc(r,8)); s+=on+off

def balaclava():
    slot=lambda P:np.where(P[...,1]<-0.3,np.abs(P[...,0]/0.63)**2.3+np.abs((P[...,2]-0.195+0.05*np.abs(P[...,0]))/0.205)**2.3,99)
    P=drape(iso=0.062,soft=1.2,low=-1.62)
    k=6; Q=refine(refine(P,k,0),k,1,True); S=refine(refine(slot(P).clip(0,6),k,0),k,1,True); nv,nu=S.shape; ribs=46
    N=grid_normals(Q); N*=np.sign((N[nv//3]*(Q[nv//3]-[0,-0.4,0.2])).sum())
    ph=np.abs(np.arange(nu)/nu-0.5)*2*math.pi; jaw=np.exp(-((Q[...,2]+0.62-0.35*(ph-0.9))/0.30)**2)*np.exp(-((ph-1.0)/0.42)**2)   # pull lines from the jaw to the ear
    Q=Q+N*(rolls(Q,0.12,15.0,-0.78,-1.05)*sstep(1.0,0.86,np.arange(nv)/nv)[:,None]+0.016*jaw*np.cos((Q[...,2]*1.0-0.55*ph)*34+2*noise3(Q*2.5))+0.006*fbm(Q*3.0,3,9))[...,None]
    N=grid_normals(Q); N*=np.sign((N[nv//3]*(Q[nv//3]-[0,-0.4,0.2])).sum())
    rib=np.tanh(2.0*np.cos((np.arange(nu)/nu*ribs-0.25)*2*math.pi)); fade=sstep(0.04*nv,0.16*nv,np.arange(nv))
    D=Q+N*(rib[None]*fade[:,None]*0.0085+0.003*fbm(Q*9,3))[...,None]
    tile=picture('knit',knit_tile()); wool=yarn('wool',lin('2d2f25'),lin('595947'),tile,(1,1)); hemw=yarn('hem',lin('1f2117'),lin('3d3e2e'),tile,(1,1),0.4)
    uv=cloth_uv(Q,ribs,1/0.030/4)
    f=grid_faces(nv,nu+1,False); G=closed_grid(D); keep=(closed_grid(S[...,None])[...,0].ravel()[f]>0.93).all(1); add('hood',G,f[keep],wool,uv)
    fuzz(D,N,80000,0.024,wool,keep=S>1.05)
    face_in_slot(slot)
    rc=contour(S,(np.unravel_index(np.argmin(S+99*(np.abs(np.arange(nu)-nu/2)>nu/5)),S.shape)[0],nu/2)); p=on_grid(Q,rc); n=unit(on_grid(N,rc)); 
    soft=lambda a,s:(lambda b:np.stack([blur(b[:,i],s) for i in range(3)],1)[len(a):2*len(a)])(np.concatenate([a]*3)); p=soft(p,4); n=unit(soft(n,12))
    p=smooth_path(p,420,True); n=unit(np.stack([np.interp(np.linspace(0,1,420),np.linspace(0,1,len(n)+1),np.append(n[:,i],n[0,i])) for i in range(3)],1))
    sweep('hem',hemw,p-n*0.018,n,rounded(0.115,0.052,0.024),True,(1/0.13,1.6))
    e=soft(Q[-3],20); en=unit(soft(N[-3],20)); e=e[::4]; en=en[::4]; sweep('neck',hemw,e-en*0.02,en,rounded(0.13,0.06,0.028),True,(1/0.13,1.6))

def rubber(name,dark,light,dust,rough=0.5,amount=0.5,bump=0.25,spec=0.45):
    """Moulded rubber: worn tone, grime in the hollows, dust on top, fine scuffs."""
    s=Mat(name,spec=spec); big=s.noise(1.9,8,0.65,0.4); c=s.mix(s.ramp(big,0.34,0.68),lin(dark),lin(light))
    cav=s.ramp(s.ao(0.22),0.25,0.90,0.95,0.0); c=s.mix(cav,c,lin('17130c'))
    spots=s.ramp(s.noise(9,8,0.75,0.8),0.55,0.72,0,1); c=s.mix(s.math('MULTIPLY',spots,0.35*amount),c,lin('3a3123'))
    d=s.math('MULTIPLY',s.ramp(s.up(),-0.1,0.9,0.15,1.0),s.ramp(s.noise(3.1,9,0.75,0.5),0.42,0.70,0,amount)); c=s.mix(d,c,lin(dust))
    drip=s.ramp(s.noise(3.3,7,0.7,0.6,(1.7,1.7,0.42)),0.54,0.74,0,0.75*amount); c=s.mix(drip,c,lin('2e281c'))
    stain=s.ramp(s.noise(1.35,9,0.78,0.3),0.50,0.62,0,0.6*amount); c=s.mix(stain,c,s.mix(0.6,lin(dark),lin('2a261b')))
    scr=s.ramp(s.noise(7,5,0.8,3.0,(1,1,0.10)),0.66,0.72,0,0.35); c=s.mix(scr,c,s.mix(0.5,lin(light),lin(dust)))
    r=s.math('ADD',s.ramp(s.noise(5,8,0.7),0.3,0.7,rough-0.12,rough+0.10),s.math('MULTIPLY',d,0.35)); r=s.math('ADD',r,s.math('MULTIPLY',cav,0.15))
    s.bump(s.noise(150,2),bump,0.004); s.bump(s.noise(14,6,0.6),bump,0.012); s.bump(s.noise(4.5,5,0.55,0.8),bump*1.2,0.03); s.bump(scr,0.2,0.003); return s.out(c,r)

def metal(name,base,dirt,rough=0.35,wear=0.6):
    s=Mat(name,metal=1.0); c=s.mix(s.ramp(s.noise(5,8,0.7),0.35,0.7),lin(base),s.mix(0.45,lin(base),lin('0c0b0a')))
    rust=s.ramp(s.noise(4.2,9,0.75,0.7),0.52,0.68,0,wear); cav=s.ramp(s.ao(0.07),0.35,0.95,0.9,0.0); g=s.math('MAXIMUM',rust,cav)
    c=s.mix(g,c,lin(dirt)); s.bump(s.noise(24,6,0.6,2.0),0.25,0.004); s.bump(rust,0.4,0.004)
    return s.out(c,s.ramp(s.math('ADD',s.noise(18,6),s.math('MULTIPLY',g,0.6)),0.3,1.1,rough-0.1,0.85),Metallic=s.ramp(g,0.2,0.8,1.0,0.1))

def paint(name,dark,light,rough=0.45,chips=0.5,primer='5a3a24'):
    """Painted steel, chipped on the edges down to primer and bare metal."""
    s=Mat(name,spec=0.4); c=s.mix(s.ramp(s.noise(2.4,8,0.65),0.35,0.68),lin(dark),lin(light)); n=s.noise(16,8,0.72)
    e=s.math('ADD',s.ramp(s.edge(0.016),0.02,0.22,0,0.42),s.math('MULTIPLY',n,1.0)); worn=s.ramp(e,0.70-0.12*chips,0.74-0.12*chips); bare=s.ramp(e,0.80-0.12*chips,0.84-0.12*chips)
    cav=s.ramp(s.ao(0.09),0.30,0.92,0.85,0.0); c=s.mix(cav,c,lin('17130d'))
    run=s.ramp(s.noise(3.5,8,0.7,0.5,(1.6,1.6,0.5)),0.55,0.75,0,0.55); c=s.mix(run,c,lin('4d3420')); c=s.mix(worn,c,lin(primer)); c=s.mix(bare,c,lin('8a867c'))
    s.bump(worn,-0.5,0.004); s.bump(s.noise(45,4),0.15,0.003)
    return s.out(c,s.math('ADD',s.ramp(s.noise(11,6),0.3,0.7,rough-0.1,rough+0.12),s.math('MULTIPLY',cav,0.3)),Metallic=s.math('MULTIPLY',bare,0.9))

def lens(name,tint,deep):
    """Dirty eyepiece glass over a dark inside: clean in the middle, dust at the rim, hairline scratches."""
    s=Mat(name,spec=0.7); dust=s.math('MULTIPLY',s.ramp(s.ao(0.12),0.45,1.0,1.0,0.12),s.ramp(s.noise(6,9,0.75),0.38,0.72)); scr=s.ramp(s.noise(5,4,0.8,4.0,(1,1,0.15)),0.695,0.71,0,0.5)
    f=s.n('ShaderNodeLayerWeight',{'Blend':0.35}).outputs['Facing']; c=s.mix(f,lin(deep),lin(tint)); g=s.math('ADD',s.math('MULTIPLY',dust,0.55),s.math('MULTIPLY',scr,0.25)); c=s.mix(g,c,lin('6f6a59'))
    return s.out(c,s.math('ADD',0.04,s.math('MULTIPLY',g,0.55)),Coat_Weight=0.6,Coat_Roughness=0.03)

def canister(c,axis,r,h,body,trim,dark,rings=3):
    """Screw-in filter: rolled seams, pressed ribs, perforated inlet with a hub."""
    a,u,v=frame(axis); c=np.asarray(c,float); pr=[(r*0.90,0.0),(r*1.03,0.0),(r*1.03,0.045),(r*0.98,0.055)]
    z0=0.055+h*0.13; step=(h*0.62)/max(rings,1)
    for i in range(rings): z=z0+i*step; pr+=[(r*0.98,z),(r*0.93,z+step*0.18),(r*0.93,z+step*0.48),(r*0.98,z+step*0.66)]
    pr+=[(r*0.98,h-0.05),(r*1.03,h-0.04),(r*1.03,h),(r*0.95,h),(r*0.93,h-0.035),(r*0.55,h-0.03),(r*0.53,h-0.005),(r*0.30,h-0.005),(r*0.28,h-0.05)]
    lathe(body,pr,c,a,180,sharp=0.014)
    for R,n in ((0.63,16),(0.76,22),(0.87,28)):
        for i in range(n): t=(i+(R>0.7)*0.5)/n*2*math.pi; lathe(dark,[(0.020*r/0.4,0),(0.020*r/0.4,0.004)],c+a*(h-0.0325)+(u*math.cos(t)+v*math.sin(t))*r*R,a,14,sharp=0.001)
    lathe(trim,[(r*0.24,0),(r*0.22,0.02),(r*0.10,0.028)],c+a*(h-0.05),a,48)

def mask2():
    """GP-5: a pale rubber hood over the whole head, two round eyepieces and one big canister."""
    H=smax(head_field(),np.abs(np.arange(LO[0],HI[0]+1e-6,CELL))[:,None,None]-0.77,0.10); H=smin(blur(H,2.2),blur(H,0.9),0.14); iso=0.055
    s=Solid(3).start(H); s.F-=iso; X,Y,Z=s.grid()
    # moulding seam over the crown, soft creases, thicker cheek pads, rolled neck edge
    s.F-=0.010*np.exp(-(X/0.011)**2)*(Z>-0.2)
    q=np.stack(np.broadcast_arrays(X,Y,Z),-1)[::3,::3,::3].astype(float); cre=noise3(q*np.array([1.5,1.5,4.5])+1.5*noise3(q*1.3,4)[...,None],8); w=sstep(-0.75,-1.05,q[...,2])*0.045+0.007
    d=np.clip(1-np.abs(cre)*3.0,0,1)**1.5*w*1.5
    for ax in range(3): d=refine(d,3,ax)[tuple(slice(0,n) if i==ax else slice(None) for i,n in enumerate(s.F.shape))]
    d=np.pad(d,[(0,a-b) for a,b in zip(s.F.shape,d.shape)],mode='edge'); s.F+=d.astype(np.float32); del q,cre,d
    s.F-=0.030*np.exp(-((Z+1.30)/0.030)**2); s.F=smax(s.F,(np.sqrt((X/0.98)**2+((Y+0.22)/0.80)**2)*0.9-0.9-2.0*sstep(-1.12,-0.80,Z)).astype(np.float32),0.10)
    eyes=[]
    for sg in (-1,1):
        a=unit([sg*0.30,-1,0.02]); c=front(H,sg*0.335,0.135,iso)-a*0.02; c[1]=-1.50; eyes.append((c,a))
        s.fuse(lambda p:rod(p,c,a,0.275,-0.35,0.045,0.03,-0.10),c,0.55,0.09); s.fuse(lambda p:torus(p,c+a*0.030,a,0.262,0.026),c,0.45,0.02)
        # raised tear ridge under each eye
        k=[front(H,sg*x,z,iso) for x,z in ((0.10,-0.20),(0.30,-0.27),(0.52,-0.15))]
        for p0,p1 in zip(k,k[1:]): s.fuse(lambda p:capsule(p,p0,p1,0.030),(p0+p1)/2,0.35,0.06)
    ba=unit([0,-1,-0.42]); bc=np.array([0,-1.50,-0.48]); s.fuse(lambda p:rod(p,bc,ba,0.30,-0.35,0.12,0.04,-0.25),bc,0.7,0.14); s.fuse(lambda p:torus(p,bc+ba*0.115,ba,0.262,0.026),bc,0.5,0.02)
    s.F=smax(s.F,(-1.34-Z),0.02); skinm=rubber('rubber','45463b','6e6d60','8c8168',0.55,1.0); s.mesh('hood',skinm)
    alu=metal('rim','8f8d86','2b2219',0.34,0.45); dark=metal('dark','3a3a38','1c1711',0.45,0.5); green=paint('green','2f3324','474a35',0.48,1.25); glass=lens('glass','2a3a38','030505')
    for c,a in eyes:
        lathe(alu,[(0.262,0.02),(0.268,0.055),(0.262,0.095),(0.240,0.108),(0.215,0.100),(0.207,0.070)],c,a,160,(48,0.004,0.03,0.09),0.010); 
        lathe(glass,[(0.212,0.050),(0.200,0.072),(0.17,0.096),(0.13,0.114),(0.08,0.127),(0.03,0.132)],c,a,96,sharp=0.05)
    p=hit(H,np.array([0,-0.42,-0.10]),unit([0.80,-0.52,-0.32]),iso); n=gradient(H,p); a,u,v=frame(n); t=np.arange(72)/72*2*math.pi; ring=p+n*0.002+(u*np.cos(t)[:,None]+v*np.sin(t)[:,None])*0.085
    sweep('mark',skinm,ring,np.repeat(n[None],72,0),disc(0.007,10),True); cu=bpy.data.curves.new('two','FONT'); cu.body='2'; cu.size=0.13; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=0.007; cu.bevel_depth=0.002; cu.materials.append(skinm)
    o=bpy.data.objects.new('two',cu); bpy.context.collection.objects.link(o); o.matrix_world=Matrix((( -u[0],v[0],a[0],p[0]),(-u[1],v[1],a[1],p[1]),(-u[2],v[2],a[2],p[2]),(0,0,0,1)))
    # valve box: collar, clamp band with its screw, then the canister
    lathe(dark,[(0.270,0.02),(0.276,0.03),(0.276,0.085),(0.270,0.095)],bc,ba,128,None,0.008); f,u,v=frame(ba); t=math.radians(-28); sp=bc+ba*0.057+(u*math.cos(t)+v*math.sin(t))*0.285
    sd=unit(u*math.cos(t)+v*math.sin(t)); lathe(alu,[(0.030,-0.05),(0.030,0.05)],sp+sd*0.012,np.cross(ba,sd),24)
    lathe(alu,[(0.235,0.10),(0.235,0.16),(0.205,0.17),(0.205,0.23)],bc,ba,144,(40,0.010,0.10,0.165),0.008)
    canister(bc+ba*0.20,ba,0.40,0.48,green,alu,dark,3)

def patch(H,iso,a,z,oy=-0.45):
    """Points on the head shell at angle a from the front (turned to +x) and height z."""
    a,z=np.broadcast_arrays(np.asarray(a,float),np.asarray(z,float)); o=np.stack([0*a,0*a+oy,z],-1); return hit(H,o,np.stack([np.sin(a),-np.cos(a),0*a],-1),iso,1.6)

def strap(m,H,iso,way,width,thick=0.022,n=160,uv=(1/0.16,1.0)):
    """Webbing laid over the head through (angle, height) stations."""
    w=smooth_path(way,n); p=patch(H,iso,w[:,0],w[:,1]); nn=gradient(H,p,0.05); nn=unit(np.stack([blur(nn[:,i],5) for i in range(3)],1)); p=np.stack([blur(p[:,i],2) for i in range(3)],1)
    sweep('strap',m,p,nn,rounded(width,thick,0.008,3),False,uv); return p,nn

def buckle(m,p,t,n,w,l,r=0.012):
    """Ladder-lock slide: a rounded frame with a middle bar."""
    t=unit(t); n=unit(n-t*(n@t)); s=np.cross(t,n); cs=[(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]; pts=[]
    for i,(x,y) in enumerate(cs):
        cx,cy=x-math.copysign(0.02,x),y-math.copysign(0.02,y); a0=[180,270,0,90][i]
        for k in range(5): b=math.radians(a0+k*22.5); pts.append(p+s*(cx+0.02*math.cos(b))+t*(cy+0.02*math.sin(b)))
    N=np.repeat(n[None],len(pts),0); sweep('buckle',m,pts,N,disc(r,10),True); 
    for y in (-0.15*l,0.18*l): sweep('bar',m,np.array([p+s*(-w/2)+t*y,p+n*0.006+t*y,p+s*(w/2)+t*y]),N[:3],disc(r*0.9,10))

def fabric(name,dark,light,tile,scale,dirt='4a4030',sheen=0.15,depth=0.012):
    s=Mat(name,spec=0.2); h=s.image(tile,scale); c=s.mix(s.ramp(s.noise(2.2,8,0.68,0.3),0.36,0.66),lin(dark),lin(light)); c=s.mix(s.ramp(h,0.1,0.8,0.7,0.0),c,(0.004,0.004,0.003,1))
    c=s.mix(s.ramp(s.noise(1.5,9,0.75,0.5),0.50,0.70,0,0.65),c,lin(dirt)); c=s.mix(s.ramp(s.ao(0.14),0.25,0.9,0.7,0),c,lin('0d0b08')); c=s.mix(s.ramp(s.point(),0.52,0.60,0,0.35),c,lin(light))
    s.bump(h,0.6,depth); s.bump(s.noise(60,4,0.7),0.3,0.006); return s.out(c,0.88,Sheen_Weight=sheen,Sheen_Roughness=0.5)

def superell(a,z,ra,zc,rz,p): return (np.abs(a/ra)**p+np.abs((z-zc)/rz)**p)**(1/p)
def mask3():
    """Sealed respirator: black facepiece with one wide visor, twin filters, drinking tube, over a proofed hood."""
    H0=smax(head_field(),np.abs(np.arange(LO[0],HI[0]+1e-6,CELL))[:,None,None]-0.79,0.10); H=smin(blur(H0,2.4),blur(H0,0.9),0.14); weave=picture('weave',weave_tile())
    # hood
    P=drape(iso=0.085,soft=1.7,low=-1.62,taut=120); k=6; Q=refine(refine(P,k,0),k,1,True); nv,nu=Q.shape[:2]
    N=grid_normals(Q); N*=np.sign((N[nv//3]*(Q[nv//3]-[0,-0.4,0.2])).sum()); ph=np.abs(np.arange(nu)/nu-0.5)*2*math.pi
    c=Q*np.array([1.0,1.0,1.4]); wr=sstep(0.55,0,np.abs(noise3(c*np.array([1.2,1.2,2.4])+0.9*noise3(c*1.1,3)[...,None],11))); wr2=sstep(0.6,0,np.abs(noise3(c*np.array([2.2,2.2,4.0])+0.7*noise3(c*1.7,5)[...,None],17)))
    bare=sstep(0.90,1.16,superell(np.broadcast_to(ph,Q.shape[:2]),Q[...,2],1.08-0.42*sstep(-0.30,-1.05,Q[...,2]),-0.17,0.92,3.2))
    Q=Q+N*(rolls(Q,0.17,10.0,-0.62,-1.0,0.16,21)*sstep(1.0,0.88,np.arange(nv)/nv)[:,None]*bare+0.050*wr*bare+0.020*wr2*bare+0.012*fbm(Q*1.6,2,2)-0.10*(1-bare))[...,None]; N=grid_normals(Q); N*=np.sign((N[nv//3]*(Q[nv//3]-[0,-0.4,0.2])).sum())
    cloth=fabric('hood','23261a','41432f',weave,(1,1)); L=cloth_uv(Q,84,1/0.068); add('hood',closed_grid(Q),grid_faces(nv,nu+1,False),cloth,L)
    mid=nu//2; line=Q[int(nv*0.02):int(nv*0.45),mid+int(nu*0.0)]; ln=N[int(nv*0.02):int(nv*0.45),mid]; sweep('seam',cloth,line[::3],ln[::3],rounded(0.085,0.016,0.007,3),False,(1/0.068,1.4))
    th=Mat('thread').out(lin('6a664c'),0.8)
    for sg in (-1,1): q=Q[int(nv*0.02):int(nv*0.45),mid+sg*int(0.030*nu/6.28/0.9)]; thread(th,q[::3],ln[::3],0.0055,0.034,0.022,0.012)
    # facepiece
    s=Solid(3).start(H); X,Y,Z=s.grid(); A=np.arctan2(X,-(Y+0.45)); aA=np.abs(A)
    zz=Z+0.0; ra=1.08-0.42*sstep(-0.30,-1.05,zz); E=(superell(aA,zz,ra,-0.17,0.92,3.2)-1)*0.62; E=E.astype(np.float32); iso=0.150
    shell=smax(s.F-iso,E+0.03,0.09); flange=smax(s.F-iso+0.045,E-0.055,0.02)
    vis=lambda a,z:(superell(a,z,0.96-0.10*sstep(0.1,-0.2,z),0.155,0.275-0.075*np.exp(-(a/0.20)**2)*(z<0.155)+0.02*np.abs(a),2.8)-1)*0.27
    V=vis(aA,zz).astype(np.float32); hs=s.fine(blur(H0,3.2)); body=smin(shell,flange,0.02); 
    rim=np.maximum(np.abs(V-0.035)-0.040,np.abs(hs-0.175)-0.045); body=smax(body,-np.maximum(V-0.005,-(hs-0.02)),0.01); s.F=smin(body,rim-0.012,0.03)
    # moulded ribs beside the visor and over the cheeks
    for z0 in (-0.50,-0.60,-0.70): s.F-=0.012*np.exp(-((zz-z0-0.25*(aA-0.8))/0.018)**2)*sstep(0.62,0.70,aA)*(aA<1.3)*(np.abs(s.F)<0.1)
    s.F-=0.010*np.exp(-(X/0.012)**2)*(Z>0.42)
    na=unit([0,-1,-0.16]); nc=np.array([0,-1.74,-0.52]); s.fuse(lambda p:rod(p,nc,na,0.27,-0.4,0.10,0.05,-0.22),nc,0.65,0.12)
    fl=[]
    for sg in (-1,1):
        a=unit([sg*0.86,-0.62,-0.26]); c=np.array([sg*0.50,-1.30,-0.52]); fl.append((c,a)); s.fuse(lambda p:rod(p,c,a,0.27,-0.4,0.10,0.05,-0.25),c,0.7,0.12); s.fuse(lambda p:torus(p,c+a*0.09,a,0.225,0.028),c,0.5,0.02)
    s.F=smax(s.F,(Y+0.38),0.02)
    blk=rubber('black','0f100f','23231f','5d5442',0.42,0.55,0.28); s.mesh('facepiece',blk)
    # visor pane
    g=smax(np.abs(hs-0.165)-0.012,V-0.02,0.004); 
    o=nets('visor',g[:,:g.shape[1]*2//3],s.lo,s.cell,lens('visor','3c2f18','060504'))
    alu=metal('steel','77756f','2b2219',0.36,0.5); dark=metal('gun','2c2c2a','1c1711',0.45,0.4); olive=paint('olive','2e3122','474935',0.48,0.9); plastic=paint('plastic','131413','232320',0.45,0.25,'35352f')
    for c,a in fl:
        lathe(dark,[(0.19,0.06),(0.19,0.15)],c,a,128,(44,0.010,0.08,0.15)); canister(c+a*0.13,a,0.355,0.27,olive,alu,dark,2)
    # speech module with louvres, outlet cap, drinking tube
    lathe(plastic,[(0.245,0.05),(0.255,0.07),(0.255,0.15),(0.235,0.175),(0.205,0.175),(0.195,0.110)],nc,na,160,(36,0.012,0.07,0.14),0.012); lathe(Mat('void').out(lin('040404'),0.9),[(0.20,0.110),(0.20,0.114)],nc,na,48,sharp=0.001); f,u,v=frame(na)
    for i in range(-3,4):
        y=i*0.052; w=math.sqrt(0.19**2-y*y); sweep('slat',plastic,np.array([nc+na*0.150+v*y-u*w,nc+na*0.158+v*y,nc+na*0.150+v*y+u*w]),np.repeat(unit(na+v*0.7)[None],3,0),rounded(0.034,0.012,0.005,3))
    base=nc+na*0.02+v*(-0.26)+u*0.10; w=smooth_path([base+na*-0.05,base+na*0.09-v*0.05,base+u*0.16-v*0.16+na*0.10,base+u*0.42-v*0.17+na*-0.02,base+u*0.66-v*0.02+na*-0.18,base+u*0.72+v*0.16-na*0.28],320)
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))]); sec=disc(1,20)[None]*(0.036+0.007*np.tanh(3*np.sin(L*2*math.pi/0.034)))[:,None,None]; sweep('hose',rubber('hose','151513','2a2925','5d5442',0.5,0.5),w,np.repeat(np.array([[0.1,-0.3,1.0]]),320,0),sec)
    lathe(alu,[(0.050,-0.03),(0.050,0.05)],w[4],w[8]-w[0],48,(20,0.005,-0.03,0.05)); lathe(alu,[(0.050,-0.05),(0.050,0.03)],w[-4],w[-1]-w[-9],48,(20,0.005,-0.05,0.03))
    # harness
    web=fabric('web','1a1b15','33332a',weave,(1,1),'4a4030',0.1,0.010)
    for sg in (-1,1):
        for way,at in (([(0.93,0.36),(1.35,0.50),(1.9,0.62),(2.6,0.66)],0.17),([(1.06,-0.10),(1.5,-0.06),(2.1,0.05),(2.8,0.15)],0.14),([(0.88,-0.62),(1.3,-0.56),(1.9,-0.48),(2.7,-0.30)],0.15)):
            way=[(sg*x,z) for x,z in way]; p,n=strap(web,H,0.150,way,0.115); i=int(at*160); buckle(alu,p[i]+n[i]*0.026,p[i+3]-p[i-3],n[i],0.165,0.13); j=i-12
            lathe(plastic,[(0.075,-0.02),(0.075,0.030),(0.05,0.042)],p[max(j-6,2)]+n[max(j-6,2)]*0.012,n[max(j-6,2)],40)

def mask1():
    """Moulded dust half-mask on its own: pressed cup, nose strip, valve, two elastic straps."""
    fib=Mat('fleece',spec=0.2); big=fib.noise(2.0,8,0.7,0.4); c=fib.mix(fib.ramp(big,0.35,0.68),lin('8a8576'),lin('b3ad9d')); emb=picture('emboss',weave_tile(16,2)); h=fib.image(emb,(44,30))
    c=fib.mix(fib.ramp(fib.noise(1.5,9,0.78,0.5),0.46,0.66,0,0.62),c,lin('5e513b')); c=fib.mix(fib.ramp(fib.noise(6,9,0.8,1.0),0.56,0.72,0,0.45),c,lin('3a3024')); c=fib.mix(fib.ramp(fib.ao(0.16),0.35,0.95,0.85,0),c,lin('2a231a')); c=fib.mix(fib.ramp(fib.noise(90,3),0.4,0.8,0,0.25),c,lin('d8d3c4'))
    fib.bump(h,0.35,0.010); fib.bump(fib.noise(70,5,0.75),0.5,0.010); fib.bump(fib.noise(6,5,0.6),0.35,0.03); fleece=fib.out(c,0.93,Sheen_Weight=0.2)
    n=720; m=260; t=np.arange(n)/n*2*math.pi; r=np.linspace(0,1,m)
    # outline: narrow over the nose, wide on the cheeks, round under the chin
    ct,st=np.cos(t),np.sin(t); R=1/(np.abs(ct/0.80)**2.4+np.abs(st/np.where(st>0,0.86,0.66))**2.0)**(1/2.2); R*=1-0.10*np.exp(-((st-0.62)/0.22)**2)
    def cup(r,t):
        """Point of the cup, r 0..1 from the middle to the seam."""
        Rt=np.interp(t%(2*math.pi),np.append(np.arange(n)/n*2*math.pi,2*math.pi),np.append(R,R[0])); x=r*Rt*np.cos(t); z=r*Rt*np.sin(t); rr=np.clip(r,0,1)
        dome=0.72*(1-rr**2.6)**0.72; nose=0.16*np.exp(-(x/0.13)**2)*sstep(-0.05,0.42,z)*sstep(1.02,0.7,rr); wrap=0.62*np.abs(x)**2.0-0.16*z*(z>0)+0.10*z*(z<0)
        y=-dome-nose+wrap
        panel=0.045*sstep(0.02,-0.02,np.abs(np.abs(z+0.02+0.10*np.abs(x))-0.30)-0.022)*sstep(0.93,0.80,rr)*sstep(0.10,0.2,rr)     # pressed stiffening ribs
        brow=0.014*sstep(0.02,-0.01,np.abs(rr-0.80)-0.015)
        return np.stack([x,y-panel-brow,z],-1)
    T,Rr=np.meshgrid(t,r); G=cup(Rr,T); G[...,1]+=0.012*fbm(G*2.4,4,6)-0.02*np.clip(1-np.abs(noise3(G*np.array([3.0,1,4.5]),4))*4,0,1)**2*sstep(0.35,0.7,Rr)*sstep(1.0,0.9,Rr)
    nr=unit(np.cross(np.gradient(G,axis=0)+1e-9,np.roll(G,-1,1)-np.roll(G,1,1))); L=closed_grid(G); uv=np.stack([L[...,0]+0.5,L[...,2]+0.5],-1); add('cup',L,grid_faces(m,n+1,False),fleece,uv)
    back=G.copy(); back[...,1]+=0.035; add('inside',closed_grid(back),grid_faces(m,n+1,False)[:,::-1],fleece,uv)
    # welded flange with its row of spot welds
    e=G[-1]; out=unit(e-np.array([0,e[:,1].mean(),-0.02]))*np.array([1,0.2,1]); fl=[]
    w=np.linspace(0,1,14); rows=[e+out*(x*0.085)+np.array([0,1,0])*(0.020*x) for x in w]; F1=np.stack([q-np.array([0,0.016,0])*math.sin(math.pi*min(1,x*1.0+0.12))**0.4 for q,x in zip(rows,w)]); F2=np.stack([q+np.array([0,0.022,0]) for q in rows])[::-1]
    F=np.concatenate([F1,F2]); LF=closed_grid(F); add('flange',LF,grid_faces(len(F),n+1,False),fleece,np.stack([LF[...,0]+0.5,LF[...,2]+0.5],-1))
    pit=Mat('weld').out(lin('6b6352'),0.6); fz=e+out*0.045+np.array([0,-0.010,0])
    for i in range(0,n,9): a=unit(fz[(i+3)%n]-fz[i-3]); sweep('weld',pit,np.array([fz[i]-out[i]*0.022,fz[i],fz[i]+out[i]*0.022]),np.repeat([[0,-1.0,0]],3,0),rounded(0.020,0.007,0.003,2))
    curls('nap',(lambda j,i,rg:(lambda p,d:np.stack([p,p+d*0.006,p+d*0.010+rg.normal(size=p.shape)*0.005],1))(G[j,i],unit(np.where((nr[j,i]*[0,1,0]).sum(1,keepdims=True)>0,-1,1)*nr[j,i]+rg.normal(size=(len(j),3))*0.7)))(*(lambda rg:((m*np.sqrt(rg.uniform(0.02,0.98,14000))).astype(int),rg.integers(0,n,14000),rg))(np.random.default_rng(4))),fleece,0.0007)
    alu=metal('strip','98968e','3a3022',0.38,0.35); grey=paint('valve','55564f','6d6e65',0.5,0.15,'82837a'); black=paint('cap','191a18','2a2b28',0.42,0.2,'45453f'); dark=Mat('slot').out(lin('050505'),0.8)
    # nose strip, pinched over the bridge
    x=np.linspace(-0.36,0.36,60); th=np.arctan2(0.62-0.30*x*x*2.2,x); Rt=np.interp(th,t,R); rr=np.sqrt(x*x+(0.62-0.66*x*x)**2)/Rt; p=cup(rr,th); q=np.stack([cup(rr+0.01,th),cup(rr-0.01,th)]); tn=np.gradient(p,axis=0); nn=unit(np.cross(q[0]-q[1],tn)); nn*=np.sign(-nn[:,1:2]); sweep('strip',alu,p+nn*0.004,nn,rounded(0.085,0.020,0.007,3))
    # exhale valve
    vc=cup(np.array(0.30),np.array(-0.62)); q0=cup(np.array(0.34),np.array(-0.62)); q1=cup(np.array(0.30),np.array(-0.50)); a=unit(np.cross(q0-vc,q1-vc)); a=a*-np.sign(a[1]); a=unit(a+np.array([0.15,-0.4,0])); vc=vc-a*0.02
    lathe(grey,[(0.265,-0.05),(0.265,0.035),(0.245,0.050)],vc,a,128,None,0.012); lathe(black,[(0.225,0.03),(0.225,0.105),(0.205,0.125),(0.15,0.130),(0.145,0.115)],vc,a,128,None,0.012); f,u,v=frame(a)
    for i in range(-2,3):
        y=i*0.062; wd=math.sqrt(0.185**2-y*y); 
        sweep('vent',dark,np.array([vc+a*0.1262+v*y-u*wd,vc+a*0.1262+v*y,vc+a*0.1262+v*y+u*wd]),np.repeat(a[None],3,0),rounded(0.026,0.004,0.0018,2)); sweep('fin',black,np.array([vc+a*0.127+v*(y+0.031)-u*wd,vc+a*0.127+v*(y+0.031),vc+a*0.127+v*(y+0.031)+u*wd]),np.repeat(a[None],3,0),rounded(0.022,0.016,0.006,3))
    for i in range(4): b=i*math.pi/2+0.78; lathe(alu,[(0.016,0),(0.014,0.010)],vc+a*0.045+(u*math.cos(b)+v*math.sin(b))*0.245,a,20,sharp=0.003)
    # elastic straps
    el=fabric('elastic','4a4a3e','77745f',picture('elastic',weave_tile(16,4)),(1,1),'4a4030',0.15,0.012)
    for sg in (-1,1):
        for z0,way in ((0.20,[(0.80,-0.02,0.20),(0.98,0.42,0.42),(0.93,1.00,0.72),(0.50,1.42,0.90),(0.0,1.55,0.95),(-0.5,1.42,0.90)]),(-0.24,[(0.77,-0.02,-0.24),(0.95,0.40,-0.30),(0.90,0.95,-0.34),(0.50,1.34,-0.30),(0.0,1.47,-0.28),(-0.5,1.34,-0.30)])):
            e0=min(range(n),key=lambda i:abs(G[-1,i,2]-z0)+(9 if G[-1,i,0]*sg<0 else 0)); st0=G[-1,e0]+out[e0]*0.03+np.array([0,-0.03,0]); pts=[st0-np.array([sg*0.10,0.055,0])]+[st0]+[np.array([sg*x,y+0.05,z]) for x,y,z in way[1:]]; p=smooth_path(pts,190); p=p[p[:,0]*sg>-0.004]
            tn=np.gradient(p,axis=0); up=np.cross(tn,np.array([0,0,1.0])); up=unit(up)*sg; up*=np.sign((up[40]*np.array([sg,0,0])).sum()); sweep('elastic',el,p,up,rounded(0.105,0.020,0.007,3),False,(1/0.055,2.0))
            tab=unit(p[3]-p[0]); lathe(alu,[(0.036,0.0),(0.036,0.030),(0.020,0.040)],p[10]+up[10]*0.012,up[10],32); i=44; buckle(black,p[i]+up[i]*0.016,p[i+2]-p[i-2],up[i],0.165,0.15,0.016)

HEAD=r'''
c-ri|1(X%pvaTC3GnbT5SmEx{xVty*?(R;bjl0vhyKCc(TjS73;qDY#KzXf|nKR-AJ@!5Q?s=!j+56r*?t6E<(={j<YvoFrGvfchKf1t53UFV3{T!DIUsGPZMa6NO_HiVqmtW_23t#55+yvI}A^r*W^L}0l>-aDql~?xj4cNk)*oHHFh2O(t
zQ%d*J-_41m>d+;l<$e4D4OtwtIO+Oc^e+)shpm&LI}KtLXaIMLV3sw{h%7ul=Ies(lC(wKncjrGoTWbNC?8dxDMxGGdzx~;wSJWj$((?!$w$cOu%&d1g&)yMh!W!78r1Yk5UmB&0b86jlqPo+<{ACW%$D9<+`;oADonDddx4OFNDGap2un6
HB^vKzU6zI9U|bb|B^(P!NqtIFXCAIgrnmI$T<>N$=z-N!#swEoNbiN-4ava=h#B9999R0t1l1<E9^jwfC^XyE5#9Jb{bF%&k(#~4O1oUAiC#0f(~?w5B0o{Q&1eTa3Pouhs~5c!cHqszZwPv?ZSg_11jMGCrTf+epjokFufpf173)#3*(@t
nif<&Dm65N!QjTFiKo)}_<L%Wbyyz`_~3e~8zp>JgRM(?Zy=c;bsA0PV?92unsLsbkFEsmaMjZ_;+7dd`*TpSVCBxQ=S4PxYmh)5s4shQiTZ=WNyIc;p0gRP=R}YoJ2f2c@R1}r;S_J<7!HKmoF5`77fk0O>KI+%()@>d0}U`-2VgSHOMv$w
JLQFJa1+kJW~u-_UJFxU1=WCoa-~jCgtE!~H-e_n+YV#E%<zy$a7(cG7$3$3&`0)fCHLkuoE2X2Bznjl5TzOe%waG9hC3x;H^*@(4uLw51dho5_ThK%9Bx4cX9|Y$Ogq1qe0PmdNDn*toZXs-s?#(N&e2kg<4;r!T5$wD<IS!-aGIa<E2s)J
q!O<2UU|lJ5cK_=kQT0UJxFVvfteVqb3zxG2br*@oM*9-j#6`T{vCeeoiK@)!UA3nzwiNAr&GysyEqsozzM0=S@KRaFNVP!!Dpa=bjEYOFVC6|%7P=^(h&wrr+8q!;Uc%J(;sRJ%+yg*ZBZPAANUKq(EsNhe*e#FFT>054Z`3Nytb}ORleal
_=eZP3;vCtatF1E2g!La$m_|}U-g{T>dK3GI0N{kLmuO=_zYgc8@K}tt(9ow1MIJx^BVH295j>S%{rW0&ijWy8J^QyI6D^NNQf|c@=DsR*3)G@(AA7n@Dgn8Z-e)oHM|=uvw_ddTs)r2sqqx1@4LEiOa2jm^cO|Y6L~*&=FIrP%+FP+t13mM
Xp3tS|H!2<gTEa<aC-4?xSEULXR|2hr0GiQp)}bwo$GQwRQ{&e&zZ#0xSuOwlv$9AkTPoN<22SaUv}Qa2L6WF!p^}SqcHcwNv^cqjY_JQx)WV=U6rduK_!0>UbBXCS>pn2#P_aH&P|Ke5M7G;xF2v<_TZBQ50<sJ@?$la2jLgjO?s#Y8AJ7J
oz-)mpHL^fl#mNwT3w;Cn#22Gllv(>)g6s{&TL)8JD$JMd_3hVgsJVZ@Ep5iRoH6g<1+NS>PW?Df$L|k#TD?Y)d~{pnNm>-et~*M4PH;p)KOYbS<Rn#A_t@L4W@_i!D*m>*RPzXa-}!0I(P>*QnztZe0k3-y%gHn$#JGDyX<fxt4UlGO~8)Y
g8Kki8Cw}u0@_5C3Z83L{aOwElo&tLN!UtZT#iHe6?LT;>hJBr?ePhv!B?~&Zc|GbL7EEjLYhR&J;$IH$LY?xRPyKgtnO&;jO*t8s+GAce!nLxEi#rRtaP8Xh8kDxYo0_2p&rYh!7Qd1xd+A%_6+cMG-uESSLwJWUY*d&^^~i)s>Y<Yt4MG4
le*}jU&(6b=Zo}3@6we57V}fuLsxZ2oi6YuzoXl<MwinRu#1aw75+`P*G9lO>F;qoh*s%iL4VcsfKQ{Sq5G|xmv9ZP(OvAx$>9L>mMR;jBRC^8#k#yfm2($Lgpr&WU}apFgv(F|Z>izxSJhL6+J~JbbcDRz&a)4@;C1&CUvJ-j+NUb<N$fzk
0vGwFc)LYj5w9y19L86D*<I;rsC&M;<NHC~)py_lgyTTo=evR~u1^be9eofoCZGDb4>nc}R4OAv_3`>YRl{+rwJKyhQ7^nBKdr)MYO%U1Uws3XeDop8-ON@C)sw*d9~VQQDxhq+yY|5gVy8Q=V7XljX6Q%8B)chB<#Yi@j8jHRcUhg|TVv(3
_rv65yYvvV(U&_x+jRvx;hPP+VG1S}4Q`_&sTp_W0G=b>oyV1uUehf1ltjJsQk6S?tD8k@wsLu0AHQH`s!T;y3+NBwyb)MD@<QxmxGcT4)%*?L!cuC?>C{fjf~ECY{tS~L%xM5+&FVV4F^{_2De%6|$piQZe-^!RLr(GYWw0KCv7C6Z2e-pm
^5S^NFZu^?m17y4ETSyscr+guZ8PLmKUahkuo-OVf(i@ZAn}br913Y57X-jl(Y6q$8ZOa=#T8cYMSjiSI0(ASb?!n-p@jPQ0b;>Rnen1rIWZ*g17R4)>VZ9VM()hB`J`Ow3x_~A@m!M6+{d993+eHNZiLrhEd<MoTom12V2#1LIs>=mk-|DJ
M2XXi-_D2k@DqmP7-UF^uXQ{81ls^1TFx5^!{s_%btt!&I^8Q*j+a{O3A5odw8v*S6{F=k-*k2S3P&Ii-phG&z&PuaE5x74UC;Lm4->WD;C|<yAs*Hh?_jJo*pn7lCM@?{p~Uu0&knn;c}P5CgSE)j$bZAN$~RG-D4u(`L#!$A6x!kiOlDX1
B*$9`Ej)Lrxjof$#V#qIu{heQ?ON|2?DG02@-M<+Io)lo(Nep$a2qzYpSn|FE?>0!BdxYmc>*1;c~sV|lzr2zVO=+G`KR+jag9N)1Zymuf;>0~uh?bWKKSe_;tt|$P7`-uXRmQm)~T^w84AKWI6>#I6~yW5xKBJb0^d_kai~~6pub^fOlq%k
<$!XKMqgA#?J#u)+S=`1`MHyw*NCPcq+)mQY2%ZvdE&jwo`q_%?rKj9o@jiwyEsqmw@LnR4NkbKm+Mc#wbDHN9Q|yix0QEu>fy%rSgpsBFYuW=zdQI#yuYQDF7aSbz`Jbvv_8Ybp@b(dPXI%8Q%TeXqq=KBk}uXH|4D4(%4=Sa+HDVZ@=*_}
nIiJTEe?a?NgIOCuH#u4e>AR&yL<4cgnj0UC|h5k^3*5Y33cDeYqWJX8E5SZW<ca1Jmb0OzVj)+|FQq1b=$722hs|DnYp$%t0(Qp1->@^LH<it0mtpCs#2@Q<_`Fb9#=IXOg4Xq@i@<QN0{`h`zAl*v!3tTmgwqhE^J=ZTXlJNjf}Q3)LPsH
KY<}GGmw85qVPhH@frp}5SEl4NewB4A-?dhqO4II&O4dNqPsi-!f=Q>#7~_sR0WPpbxoDJECxy8iO~5s>8fzPBjkQTRAMYcTwZzKf>WYVt5s^lryi?`>ix&=zC>0x-&o%R?^$;{kIy~ay~%ydvorn~y`==I!6*2M)L95*fO<k_kD(BD6#@>x
!uUp~!P`QZ)xawp_X{T%rHBRgzt;<d=3>~-M_?F_G<MT@)dOFvwzSEg!g~V5Az+r%S2x6>&MQ^lvs;%nKafWywNLV5ys7u<y%eeDxxPYXx)^guvp0n68W+_PVaKHUCZ@H5{f(h9e0HDZ{;&aJ;ui*l$4v|D9or|^iN2AjVN^@qIms<P%_$({
TV-hKiU?W~U)H_T-_~8q-_q037v*vL(s``}w>OLLk*Bq9wP&TTx~GtTk$bW@_!e`J)7h-zG<Dv)EBNYp$DqSm5;`aPXcwcY(9am`#9Pmxyx2~-bZ0NMK(wJDRHQgb0l#4~I^?d+VcrCtgtAd1`VvqtZVb0nm$9H4s*1&LfK@>!;*!u_?qrqY
S`fh>BsKY9A|-(lI9<Ny#=G>E!#xG<v`LHUPtN5iBPh~e)1Dv>*oJO%BbWmpBz>)Rp|jPyg0^@=V*_3N&8>QhzdFvN{OXZ=gg&Hm&}dp6XvP-fFuvwAq(98QM(y~qVCh%f0xn2}%u%nYHdjbqNS}7rMcqtd>zPg_wGAiW2}x2<_^{Mbq-FcB
=-l*)e&$d7V@N*NG~GpS(gSpQ@%W$hDyhUIqM?n=ZtAj{ta7Wt;*Wd2HgSh?2dK<Lcy!=!y->TUD5VOj6Z47g&@$L7{QcTJ%DM?Zxj(@H|4^JjCS-!#a7~`z2DYP-c*fOAHS`^#e%3?Hx}8*VfMke`!JX{%I9~4!NY8bJnhYQFF_jVuxcYKE
F32ExFDZNw2SH{|DG7Cf)Z#QO1M~QX@MI2%7oDtu4%Lc0mAuc#O-V92DyC!5B>lkGkZ!r&>ZHm0eSDj=xf2mpL*=7_0gd!5{Vi!^T;tf-q^q3PG1=*7Nlh7`7PXNq6D?OP4L`y!%I4=J`vMVqI`42AN_sj+U-*t>gqgSkdpLPuqcMceLwh(v
mwA$8oFAaM+Aca9r&7`Y>HXxmjz_CQSjJ9Zx9g_93a4QT{mx&gnw&S0(T|JiX{rOQqVGDM4#uj=SkH-KZRDnfFdAmlXnsM9AO{pSMsRIfkMp>k?As95oJ(1_$(h1ijq7A{b?}In^_Kfx2!mBOc%(0=Y}A)Z%aO0SpGv19>|xx`=plNP0jhF4
$V<s^1&qbbk~P}!8`vT1*_v~5O4U^EF^WBK4l3xn@X*-8Gn}^2QF2kr)ID_--9i^gsAp_eKl%dskn3@xALFZgMo0H@c5wQT2{Fm30;l7Zn2~nqOzNOh%vkP}GeUF{BanuOR=IU8wS?ZmOLpm%&=C7Vf81>E=7%^N24H5stoy=hl3rv}olxEN
NW9=EvpnpP{MAIbXtV05Q>X*5+$o{TLv`-1+ConKiF-=sEUBK+8IBP38phMOx8$r`(1#abEtqZpq2dvtm7b;Yz;azv5@=FfDjZZ;oz{QgH2XH5g5QLBhU*7(3@#~zxe&_nk}@h|H;Uykst-lNBWx{7r9{JP%6eTFr?mMMcY(q}H$9{}XY(|e
!F8psckl;Ml-`movvFsA6`wc{FcF^7A)FK18WkYFcB{#vm|3u{s;GaHoYO_U)!Xrv(-32L860AlDkRRE6dI_FlC%?p7kwN~1E2})ljFAXM93%4wp%Kts8HNPI7HL&h49uwM(6>HI9%Mllr+snsmtDyt5$*^%7{|*4Sqq1btWOa)es4Njb3Uu
FXc(_m^;Bv-*p#JI3_qvRcGgs_(eJXDE)TIJ;#4G)g#J?_o*QMK`oV6viw{5RUTSHDX0Lya%ZS5sk%PYhi;OTYe5Zpr9Kql*3cGQTnWVc<k^eC14<)maawwb_=tRu;p^l`RUVVqlR-<W1tZ}tJ{R9iFG}}RyzZQ&@P*=BN94S}@g<f_&sX^&
4Cga^)f-2Ps3Q%eo%ADh4HyTdg(yvU%k8*_GmgSlHSA>FB!eH*Vd;h<Py=u9Wbn}k+AW#Cf)MBxIxP%XPOf`M)UT>MQ%=ati#USwz(66ujC@u;nI3)+wlx!7q&`%Y%FskgNs|NT%jW`s<PKZ2wyRTZqa{A`Z==tYA}EY|aF@7rIynzB;whBR
(k}suUK;ywyKgp?bj{RP%sBiZp(dHUHXy>6CXo0KegR=Tf@|5IV7mEEp0*3mk8MhIxd<mxiB%0(Mcvg^NcE3vPh~?6@&sO{e~vvC@<BLa4qNmls$9SidZ??Gsuf?(+2c*2=eSC%hH+{1dzD*{4?N+Nci+X5u>tyMU{7b7`w3o)x#bK@yoZZ%
0Qx0Ao#WEDK$v6<A`X$K+KC+?MzTp5&k(1t`Ry@RftKPV@q7sGa1wkZ<Z?rJxh!0Q;=<zJXH@3_*p2svkqS%QofQJ=Bo1_x=gIl|;WN3<JzT{sBuBmE+`{<VB#BfP1@13u<Zw4wA_V`OGr<_l4eN=e!V>J6oYuI)jUfmkXg2>Qidj>3Y%!$e
tl|@AjZqW<!_0e>&xzo-+ziT_TVR&1EUB+N_M#w30@rvegkm;mV?E%?kQFjX9ylsHTMQb?6NQU{%Na#yioyYY=c>fRC|Et_)jUv=_z^izA17Rr%MPf>zd$n{1HFV-dPric#~sy2Ij$+hN~WkL)i+e$2@&m?1EElfZ%d_Tg}m~d;X-ewRR21j
BbD#x4vvkMtWI$qhKZ$)5<?uNhU8$ANA53`*^^3fQZB?lnnk6~GQeQUAWEDC>Ogi_uiL_0Ia^tI{hF~#ylckysgu-pPHIBgI5TJ96=pYb(Q&!w&gjuka2TGpAHp{CE0tHR;VFed5)O5iK{sryJ76hQ*8U7hT$||!qcb$7)1WDv{Ya?yydIB*
)Fo>h40By4FvdcCS_3aBwS5Op;wpU^FXIF2IP7$7q&&t_s6$=g2BomC!($ww4K+(r(m}ZG+C>YEF%Uxa;f!RZTW|x(IjnxfC~GnN>e@@&%_rb@Zo)zuW4(iwctvLxnjR=;zUhjiVy+o*!6_>=k;aOEhuBBY77jb*e-0Tve!5_`5+|4gb1Au1
7;~$+&McKtrS<2)hwev|*|myK>%q`~+xoL(cD2s=!5E_I`;y{5R~UUTCvsL=K_|JDeHSibMZFIHz&PtL+%>jxlo}?rK>QOQaE?L;+^K6|2kh&Ng=qI2%+0BdeX63$WMr4KXW%X|&1sL`={e^cs(SH8^9v2LZW_M^CdP5JPPsX+5XNcR>YR$-
9CA6PK%x`m!6-_BRk;-wg7XjonQ)bO#e#(8uz_+&Cd-8Nxd3kC>1bdW^pjlM!&hBsE=a9WpT1U5ajumK$y9e&ecyAuYj*QjaLsZ`n7J^*=XSrbuPH~(@y&OyvxlQ{{hDBSw_4d@l;?waN-BS$?CW}!$yW~UKp9M~nyNGLeIPqF!V+qo3Xdxc
X(i!zR_B$9Zwl8XSJqJ*l#VYiy*B~oVpsJbU<&T_r`H3$#kd&e6B_&?<hDerW2Op)*Sw1kLVJDQe^Yh0R(nhFZ&Xmv&`tC*9bwiodSgxW!A4&LT1`d$IXp`|^|66I1674~3dZ&Ij7nIUxTN^V<(NW}3!hqVah898&hNRW^QruthtttKXy7SH
Htfg#>Ni!F+u~x{t@r7VPN-fLe1azEEjrA}p|=KirJcHuE+JnO>?M}F7^3@WUr-;8*SEDx?kNe6Ffwru^DqxrxtuZPE;tF{@im<)&K~DUlHJ;C*5}b*nyRuP`D0tCvsleDgd6iH`a<_{vr2+HVHG66VDZ5R)+fw}L;cC(DtlV_QF^=;oKyQL
IlaWwcwKK7j!g&c#H({c*`S<UN;;yIU5C<hFWe2`x*5KpOR55-;L%*j*vA*_W9q3h5LcL=DX)4A^MycCh*DVmSbVW3ci>n$FP`S77CaGsG+wgeZ3ZX-!2sq9>G$(6S-3VUXnEBGzjHO=J{PYhqT4i=+h9D+;`jWB6F9r5OSEx<daIkF#ND9`
WRw&dCv4G^^YJ!u+x?W9gV~2Ksf=7XN=QDBuz=}WPRrD5SOY_#s$40#(DX|2G9{nMOS34L-%=K}hl+70At$e#H<tUmCecCl1~y5Wtp!;`1K)|04d68V3#Fq;g#3vzs*RMATMGY&$ay1phFoWrijb^0L6kcW1WLs%6Dm%@8ziHRq!77IQsMPv
T$AHDjhy!hPjFSSqTR3j2RuK)Owrl){<QAl;vB0eKLxwy_})=BZx3Hdj4})Rnwtmh+M?C%U45-R?jlxK&sce)Kv?dNc8%ifyot)vSM#**3l;Qk_vOPK=15;j^NM`N4I!>WRtNVS%jX^oKMBt~_HS}cmO4F5EoqmT-T#puc|!cDu#5T87jO9N
8nSMe&BFFkS5dp5dj#|o4WDZTxF&KHen4}nq<PWr<rJP9{y2DM{OVt1G<2%UI_)-3^DXYk)v!Em<sem*8i==rQW|_L9uW-nR8m?)-^{Mo6F$%HRT+KVETk*(CUb*z2iBVRoe;by)!G~?J1I>A#^yck>!(MnRp!qzW1SS{Y9oi4{#$Wtj<<yB
p;E@YutKtSOW2yw=KTz(MUbH;qBky^|59+Edz&jfa*i({%`;V5RTBEW>bno)SnHKKQkQj(SrcM&xvSEzRzP55bB=Krm*bI7Nm3PrLj1?qz3erA^Ysg;5qQeKB4&!Wf!#gCrOM(tT>Q4bD9j2t8Z?(G`Fe!hap!bbbrmpAt9jTRGQT*Ka6WN=
&t~^rcWKvc!?I554|=!VoKukBIw6FHc10df1FihRamoCJAsZAfkP&X$WmGG5&VTfkOKaVUn({BKB?-)fisIKkj&m~dT#lnF(g`2<vp95e;q5z8FX<!`D|BN%n9hZ0wyq7?jpTSrxH>D3l<K=C2{nhXY*Oi+bi&rf#Fq!dM1Y|C^1hp^i1u{R
9~`gFsh1{S;fZmr^i1^RNvPo8==1t#_}ltdVm3^V0eBRuN#b)$@4VpyJYO<dm?Xp-lt4ErgL+Q|gw#&3Pw40;_##>m%;-*|`U@i^lD@9VGhwRJ7|ZG9lu>WOw(idf)mYS>hZ>92Ub=2%())dl)df2>eo$4R4;5AoRYOdo2U^ikCOE&sglIVE
l+nGZohnT4T(R!myqi<_D@gKf&xr#1#itAWIc`bN;utegk?6f4+tiwG1)(y0=IA7+d6yL$+dJTbznOcJ|FV0VZ=ENx&+>#PxV=`w3r{ZJ7Ec#nH_tI&n7glkv}-H3w&xma>{G@rBaQ#8=Rm?FGU0{yxA<!~k{3F2j6hd5J_k{fDYNrZ-Cw$X
FaM4~!p(K)E7tZOf<g%aDiWXJ9=r&XV4E&Qw<O_T3urH@6NwFBt?N7-=1@p2nZnCsF_Nd#2>Jey@?m;N=euR@k4kBj3emAi+(*oD;$54ufaJ}=oLZ7e7mJNn3Ei=}5pON9Td7g*V>A%&=v@Bks<wK9lZ6DXK_Mt+?8V~tBIi)RM0Tr8u${|F
EezHf@enNdR@vwnQuv!o4KrTpmNZWCe`d}BwWMB>xLod%>LI4YX^;|*N7d7-Ra-S*y%i^(rn*YKMT#EowpZ#>dbED1=V+DqSAPVo=hHA7CdbWC{gj2*agCfIKlbE?!mk<qQ(T4l7k^5w=blC5(2<P#kc-KE7m=Jfl`2^+T(xnbE4M<mQ7Sb-
=(}CaTJtT9R}JIe!a@Cm8=<<S>hAUdxCMYez&B1U9>9R`NwQjhskNW!A`gTjLf}t0P?YW{nRqzy1J(B1D}#d9#g0*VJbSUAm0nFW(tq7ygoYf|ckx#I9yL^D@$C)@{@T^p68sdWNv?RqhyR>Jgvhln@p1l1yC5sd`g5on0nLrQk}t|*a>y@S
J&d~3a^nHFb7o^X-oQ1n6pWEnaF2KB7NU_s`V-EVj{ZU&VY04G7tH{$tiq}USLRVz5t8ExId6=!5U#18^?K}z-!(X#C+gF5z(@>+^AP*-WFCT(Aq)29Cw$YH4u`M<4TSTuOS8d%N7_wojZx6bDT*#Q#(wdkC33(0c#dAlxl~#G3>V=gIWi+G
)ZseRoCyn^<)Sig_#|xP`}mc*^Ta<VPMaYEH<y*%0*~R7-X-^#82ntG&#Hr*+i4BMjZM5xvc$wsr_^?J+k3!iqmO&yp|<tPKIWU8XsOX0-bRfJ{(@&A9J<kKY_4AEy2dr9hjHGCR*_CT&KC8t)M4El({g68RX5&Ci+BOGF&jf}8p8AGC6rQ&
xC=_BfupPG6>2J#HOM~4jU=!9DlF4RuT!6OJ?>##)#vyatk9eIu}TTcB%fW;*{~9XiYCp3pJ9n4lt;W6`b**-ViwmDYk8|0svmF<bwu*oH|iz)a#L4U#p!3W09D~S!YVUV9<0u#HS-{jfI#8-)3g$UVUk{qNjMj65fvg)<s-6IMaAJ<kO@}v
O`($IQj<gAXC4j*rIMRNYSD`&lEj|D8dZXF7<nj$Dye9A%$uCEd`DS&wCLaqI;ekFbtFx!*6CFX%4F=NM9`CKgRR5FF~9LX-A+<z6#K{v>2N;($_?bWRxp<D%Cj|=D!DH7m78nh2+AUy)DM`Kb6-d&u6&tL_~xE)@NwwI9=<4wuqY-AMyXdq
W?eW5FLIXZ#?TAKa86ju%{)adh3P23*rnGPxx@v|Ln`UAD*nOlkGF4dHaNxg<oVXib7zIo;#C=hvoeY^6@mg#NqV>el!q&_TNPm;*M*WWP%>~a$R?S#E?l9O&>kjJW$~7NyqC9d6RE^?+*VxXhWr`jtludw6WpTjKhMw{uJdbglDD!iF>r)!
9xK=W%0pqNB=&)l*WdDJ^#d1|ia#iSj^mkl5*9)`xnnO}=8VoR_TX>OlD<3W!9QR3@$YhmqR>i+tdCGm6u0IxTwR>b5v?7-_2Hp#<VG%|cPYP6?@+mN4t-Ev;9kP2Gcd9KRqf-6(iw|!t*f%6;wHRFl<g?H)Kyp{WSCOY_HO>gUdolwf!jKz
c;W@K4JYH$PJX)_hjEyzrTBXyILXtnH&4c@m`j^ri;KU-W!TUuD>|3n_0sulCIcm3P5B+A<025Da>+Z>`MN)yvrioOH-2DLGUicrE~MV$1fjUDl72Q&5~%L45|9<*xjQ$duKr+%6wRtBr#h<U`cCsj4CPrWwK`&DgPX$qNoBQ0nmx#6mN5bo
j&XkQxXaO6vyX8q_7bOncAgOKKn0AH@SY3E8eEYy|H|0q&O`b2H`fMXk_SS2J+-O&eH_l)IX$$7e7Fa4VQumDt&oO#;Z>)X8Sd-E7lmi0^F8U7sr*bdYK@$6H9z2v>M93{%Dv#F%Hk+WFRN%O=1|Tf6_L_7MxUUDe#^`8G<$InOt!^A!4cYg
4`1LZ@3#ZZ+4#b`WqgKoqT4B852m1Sxq5^n4g!xL2F}1ZC`WO8pX(UeL~F_$ZLKTD8mm2wfXB4b{SjKxbNGd9oS_|Nsi06Sff-?geUbJ`wan4Uq~}k=Wzm<C5Tn0HUYJK);dfX`K4J2BYJevE#(kt4KR`*o?bN}ykP-tp1!m_W;uEn@Un;T+
mqg-byiIb`0A2&8B(*t`Q<n1|kRE#QNl7ag#LebQeHM|#wg(PzYNrY;g;e?hw1Ge1g^uNZ!gej;vp8UT@WX6s2LvmqGsMGPN%2pG%Rfl&$g8IFWlkbHTvaOWf;ey}+=UaAReI|;cEL|LiVDJWNn9WKg=qJxKj$~Oc^)j&k;3#>rPDMoR{=s@
x3~^wg=z4JM!*wnOKz$4!&K3z$jMZB@W_fS;e$>om?K^?0J^9uI#~8@C9hK(IjPD6=g5-PIp@@Z9S~1zp_qE<<dc1V#h}WG*0qMhR0mh^GAEbp$XdPu$I)^!$PowR^SSsZ;}=+|SL0YN<P?RWP#C_!Ae`o8lHINkgu$FbvT{Y8LOi6QodyO#
ECODKtM)y1_?l{gYxt8WFguIXGCpWm6jeNg`$QQG=bET`E~A5b&7bigoX}TP5=iW1h7OR}NF>@;!g<d@@S}0Z_{NDv7e~-mtO>KV8>+xH%mBHejIJsk<yGZeuQ?a?fQwXD*0Yxm6e@jazJx9Gn^gpw!Z&jsUgt&_4h^Z5DkYBmn!oULqXgV$
vRlcHS2cEs5)PE=*d!YIS+p&ZGfD!uF6#Q8zW<z<pWSa}V+CCTQ>($Mw<kFk)LHd>-!vihE6l2fx&lY6C~U|Zb+FmMey=_SO;x*SbfT;Feo4U>byYjDKSjzHpL|YO+8wl0)upYfCoNDr<adX5tK+m^rH$T(wfU*|;eB!J4?-47<=}eC!_`%f
xSOJPuVE6_`uNJc4t`qb?xOpMK36v1=<ZODUmH^#FxKcVMkTwGxmy=hHRu;yu7?^0X%TLxqoM@!)Bx&^x9PL~9e1h5!4dFWh^qqD#M07N`{4WTl|Vy!VU}pCiB<3n)rHPdgSVii<bEx6))Bne0GCT&*OfKODSwWorCb<Vz<4-};jd~1Tnwy_
RT8$SqW%p23C>9QbS(<g<%3=rJ8=Y*hO>GR76XTR$IthXWW9!FAv3i(MU7JHvHPQbW?J<Lt6}L+vy4pqFfP*D%^VL)X+2z~K)h(xH`3}wNp^eZI8iZA?Yf@DmW@ZOV%*W&&F-XzyF-=YTDqlYwVDS-u@|m|g09)gA4mRSDl^3Vs;*)_<MHQW
u1`h<bFDJfDC6a)KV0{W6y{y!Q4Nj7AHTR-nDNFKIr6Mg`2A^fh|%15qHbYP)%9&4g!nJ{pC_6Q_%%FLSu#1(hZFRh^Fn%mZ|HiR&a>8;5?M=l+fH@x^Kne6W+d9C8<AVz(|e3XL8;ADxB}AiI49gcJF=nCMg8b&N<Lpar}dV~b3pIqb`PiL
S?!wR&l-L#aBQkv+=vc549~KFqao%^2il>kQ?w*rcjhKo`T3X3rCqhH!z#ad0$kkNuKg`t;$iQur4D?wKJK_s!&UfI7_}H=kc{X^b@%30+*b4{1iC^UNX*5glj}+sr4@Rb%I!rhE{Ikvf|^hQvdE_b;0*WV#@tdU%mbq&;ilx`!X4j#o*_UI
?^$jjX*KLm6&oa-`F$!Qy2)e3$4B!7q0aKqNjk9}^o7IH)gkbb=Ll<F<{dB@dP7?wlYBxviQ$r{@Dg4nT#^Ke%N-A;TB5eU$X#TW_lI&rcp<gdOFq$9?ym5kci;$#9pXR4#p0!66&#>EP+OENCuA13@5?RWqjYdhIZsW|?(eIRLlVPV@xd43
fZ-e~9dVa(3QKhm-TeN%Bjxz1qM+ZOwH);LK4a&>pe1)l2=f($@uJQ-z^3=yRa9~^AA)Q!j(dq`oM4bXDJr~`TgalBT*oWyb6f6gyXbgQ$R&TODbBNx$HNceKNDr0zEA4v%5}TQuL6)u?mC$;*$YWRx5T%jg_L5s43H>HXL)}y|1Rf$B2-pY
)~kg)<@W@WTULUF+BV3s7v!lXFv^N4q25}eY^#OWK(eHkHUIu|!M_VPzZOpK1YP)w(DZKEbB8MlfpuX?QM^d*@u8e480tYIdA2uPL-rZI|9peIc3QYAHc>W5@~9`Xs^lN3+jxhmO|IL~O7HPbG`^Zkq6hkRxrzlA!~0k_p#&N3SZt<-q*=vl
<?bg*{wVdZ8D7aY(az(Hai%!C*{`x0C5)uTVilrtNKQ*D>$-``%i1O434}CV_tkMP8fFO9wRNr!c~y6H!U!-Z;9A^1d#b8MEj(>h95z(G=*xVb)`|W;=AF7W#OZ<s%JEFTf}@0kCpjtY&GvEov0WuqBsJzxqZAG$wmVzftO1GM8=<O^XmTF4
&dFyy#M}N_Y6w2{Z&RCbn)Lwt;x~H_w#T@*Jg)i1eU8*Fv-zW;JcLRMjSl6Dw29i$H$6j7*SUN}B@NV-dI4Fv%+LVl3B3%E3hV$;;KMRTb=OpPUQc>_!P)gae|mpS>vw06+|wIzo%y_!*GN+MD!Xj6DK%Ib1_cIkIclKW>(e?l+0={u!rp_^
XOblLjMh_3!JNi=QP}2mM4zQ)r^?CBZG>y0&BMk0^2`3N6qd*@eg8)4xUN+79V!VGBt6%X)%I~$+2c=C2)03A@#d*g8wg>-q!0B@ctWS;F5<a{s;iet;;jsER0($QNPNrr6DoLSCJdLvalu_3H&}z+JK!dC-~s*%ycN26TjBt_upEEDSI7(&
Z>hs%)HhB`kC&I8yDfL~gK^N=V9d8$xH|c2c-#6Wcv}Qkj%dLzX*K9{MXABph1MgZ6IEBWX#rNInktsQVFq4>-+xZG8>hx`?823t3@`CA`2LgFZ{=CG@@Fd@ZBT`E8hfRgUHueW)4ftPC#@G7y|E2H$5q^v{nUhSN<S%>3&YHTSOHGqbYDCS
vdiEGY=akIvX$U^EM2&Z)=>aQy3)ci{}k6|s*hjctSYRUJJ(eLrgD_=3isPZjnC+_ni^}dP)vwxjIY9XEljdKa+0wvup}kY%iMRQt21*Zo=%q%9=paST$S~y=f382);@?g=W+qEq@KP(BW#81aD~;({ez^x88pdw=Pyc66IIu@+<UnZ9|bQ>
=LxtM_I`=ytgt9qr!UW8y%1h1u0<1|C{2WX)CFppdmyhGucoM(_!6?kM3f%F78Rg-`n{u_FsG-Ur&IAN#ja)Qm}He$Nl$&DYV^)W-EanP#Y$Mnxem>6F<!#<)-AUqdfh`0q_u=P9yaqS>cevb;)LVAigv$~syr^cP?uB0tro3&sLDa0SrD7z
G)#iKB~fRMYoY>$_B#3(sNJk!tUAQ^ot)5(qD7x_i=I7^^j%L<V-{Tx_QHL-o3fC<n}54qSFhtcbP`U|9j=wRu(Km^gt<PZOt7EhV{3<w)|KLRSoITuvot8jmx0MD@xjk6yx0A)Nt)>(XGl<Ped}A_Wa;?L18=}jdaM4bH+k~XOMQTrxdu^B
8fiYmIAbsY=a2uW9-7CUhPcQmqXvoFB=e`B9G>1dF}{k*DxK2Scno)qQWQzbN{u&+A^H+j67|R^`Qn=2MUCB6@m|7cY|cCQrpk@WjUOmGZ?--`U1Oqt4$<l;-j@FAXpNSuSHzvZD%hF#$Sx$plExUiLwoE|7^s%&4A@-d!|kHL740hA#e4)k
tq@7CTlqYOK|$j#eV{GQakz?8=miAeRY_$pIMS)eYt$ns;FvgB&Ra&VmQhvYa$H1jf<i_~DD9+#7&TFRbRP}pT;j~NpePqK8uJI86!QxoM^PPqon|&4qg_<!{zoU{4~w6?Py;gFx_=!ia<v>+{cg(gre>D5pW|>dJ_)Rp5aT)NYv9S|Z|hEK
^>#I|6PaD~LXL;6bOc7xcv&Hfw(BKOp065%;Er>GKhh7-&lo4H8!I|lL=TX@o~HYl#rc9RAY^h2)<83-gmIgya)hzL+6PBrk{ZOj#MNV94EbrLYR8xLM!DZ=5aU#b{HiSvgLPa*vA?7m3<2u6-VQI(PrZ2?%~uAU5Vk4Foy`%}Ro-FT<J;8N
2%wtwKGlfNh)Rw(N;+&*f~WpPX1LRZf{cBf52lH$Ugf=*z=_4vA9EEUjwn9E-DEAM<8jU@nbct~v=(P=s=;`t$*}G8oYwpi-*5{j3lA`II5&BWx!GAn`;3!#-5Ef6R9+ozF2+}SK5aBY5+WeV-2)o?n_+f!7~c3lb5hT9D?0~y-}(cvC*&}1
Buw<2!?!x4ijC_QFyFV_FsyBAn;K@O)Kjeoo*q^;BZt3|x1@iK_m2NA{9zCDrh1VDCQ9-;!ZpN^W^*RY4>v`Hc5#1bi*;!&=MwHRg##{&KF11CMRP@(g;n%_O`c|8$N!;e)4G4mnyURzO`2x^6LY44{=cS7^?iTMn4-CqFyUYGrT6^Tbm=Mo
ubeIIlRNG&xxxI$RH@`YW=g~UF;PnWk9ktDe|eg8{-2m7<)HsFCrO?DgE`X0f14m>{!ivdEB|I@wB*l;QTqSeyr?s!gn0bBSy6qR5z7AUoG4g_!Yll{8Br>E_dNdHd}xa!nNt1TY-p|Ra5nSr=0Z1Z;;F8`n+aubf*`f$@8&^cbXut9`MX)r
d#fpobN}5OsD)Dmz8HTu1Bwx<;@5vS|GE6%O@FHV?d0cjs{gsUPu{QBVYci0%qPzHKJh8|Z}Xn@{NJWMA^6{BJ){0@($mlUUp40`_~xIR?G$4FxBneeo$lseGadK0za~0uzWz1O36J<|niKQsuUXF0cYim@x%c1AaVDhvXQw!I6O#Pb1n0jd
IRD2_aMII%G{5QiPfTxG{bP3H`WGiRv#F|{qASw(iA|ILU|!Q*{cF>jsM!Cn%xPNuhf|u?C;xZPXo~;42~FRBH=jBA|JrosnDsw0n;8ZF{bZ&h|8sMh<G%lVDsuw=ZYJ{${<De9mM{POJf>sm|7;qw=Rcgq6vTgJ5_97}nZu0##}uXo{i`#W
Illkr1m=YA-_KuGdH-wr@~=)``ltE#vzIjw{%i8`|A)y-0at2qh9tt#i6Bt?JU^5Xp2-iTxTx^l2+7i!VTR<AG_YS-fQ6h~;to&wy{K!1IMPXOC+v2V`@(46%g?!rP+ev@!y-9Db4jJGq_;=HRn8{P6OJ834SdvA$O^crP+VqCDg3fc*4qOY
g%o1=qiFVLK0^~_?Zbtex`2k=YLoQAKHe!@r0J@W1*S;$-!0c&%0WDeC-FpXj%i`1B<VNYhP(04+)ef6yj+z#u}?jsC@RjCd99Jsnr~`)Lr*B5`PE8gCS^<Xe7(`yK5rD^?3{s989(SA@+6;xq6R`ij8X^r7hd)!XFjFkW)@+p`I1Qw@HP&X
Dr^E{<HvpfTZXVVfOw<4CplW~Wi!v>>q3HWWNo+dK>5TNzMU`t-FBLQ9&&%l)OHvPo&9rlPEQdo%Twuu{~#Qfr#!}QMZtT7l>1J691F{72*tn&7!{ufm%3gOQ&Bo#KMj1$2UT&H$9?%qX!p;7kXjXjuH1$1a~omu$yf!#xra9vF6iUBG_Hel
{J^yai#tX2Q8iAu&4?_3Zv5GqMZ0OOe(j!yEpU{*K~*;bjpp%ZoMp~Je{ARu18{eEb|K^!;J{AYPknGF?SgIO7BvdT2b9=6$)~s`Aw1%oQeh7`ow&k8_(Q&T;qy`%zY86nll80c=fCri9!hXexFWloQQek279sq7n@>nBr4TaR$NT@Ru1`Xx
;~`MxhN`?ATT6|!u&+ve^-+f)jwf>wxG&_YIaJvE1IJl~U=7bOBd9dQ`<fWLXo2U9)aPcHlK@<WhQlP+L+hYXK<eZgRT3X>$qfQV3ZqUEj!iDq8Y<MYoKr)8Vg5*Q`Vdio7u-CqD>vgXwVi+E-*`G#Q(d7ZP7!i$D$F!rYGkE&*bSlMm%{6P
cr)A3OS<8Lq=KhB7ry`8(=16YSL9hDBo9rN{mmm+YbmVpiK{~aJi+TY4C@L-kLNyU$?8nusZ!HQ^n3_^h6OxKzAxty(%G4%^S(+Zi03f5QY%SC3-uDrDW2Mh`*AP58+)tsT%5b}WIYL&DajDxVGY!6$szOknyl8hKYxnVkbDp&%)gRe$!o-)
<dq;eBu`QhR&iQMWMR_PUb*UZ9tpYS>4Ne5zk4)G_-`+dllu>Za=ZeAB%zGpa=27K;p^(7?ENmCTk>5oRaW}>M_tY=0hz_)=BuRkejXvzQ~;(~4PX<ebvc|2)>$PyDPV{$NzaY*zLEUWlO0OJo`jmR10y}b-xHg!ZeRtd@ATE<T@YW4s|I=D
N7xoKS5nrxz+#ezLSh$(OoMdxS?7!UM9eWtoj46#;8$NeijocrX#(Bg*RO+;Pl0^aGy9VF_b4B&PMREAu=S}T4#A;Gr$}Br@Ns?0!|;>;hVA!0jNDEglIMZ4eBeVUHp8dM=L-W*dw(y*VffMV=qUFOF_-nnq=`f)_q@w$_QD3q#|a(X4Ub7N
1X?+@sj3;4P*A@P4i~nL`*sv6V9}7Wl7H2=vcYl{dO&~R4yOkvca7r7@Xg;$80dtV4K_e=Yd(C@XR=k`=d_dx_$%nnu6k<Pv)<Ah4d9?bF`40>`>s)%8#)2jb=N_><a(eeAuiykFF?Q7gD63tcUlMDkJ|+sf}*TTl1?^aU27M9wYK0~JBJE&
!tiSFQ`~0Xz+(1D{9x6`ht|*di#;5*yuUeQQbJnESp)UQL=CB?=+P)+s$E3(V~^Tnm6Y!MqO$ux;b?jpyEgEU+TdS|Pid(0M0Hb}{QL0^oiN8)2jul&)swabua0hMTuh(Z`D(lMFi9zuk|uM?Idh!XPB(oaX+fu%Tx*(>MrTXb$tmd!b22(x
oS@`2oU~3AXR)2jSsj|q@!41Hs`f#9TgoKPYdgd)YAv$zX3rOLBw2SgBzmB6Ju3Fg&A@riV_)Nt_QsF6PjA<+{jJpTbSvCPRAGCED1HViaVxV`MExW>_8ESK1(5^QI?SPLl_m4AXP>EE;wS!P!51h&MM5#19ZQiHW~#a|v-KtF9_hi_u5)&2
4A5spkB4(GW~F|T%j%)e7@M%z-tDB&-E-{VV!X)nmLnk^mOvk=(|mj!JXk?kt-p9(5EYeFSpo0EI7t&9sG8YOoe@GdF&GQ`M!9PmSJezvTfJA^U9a^B9vL$&ppP|?$3iCOY(lM&7ubll!&AQIoOZR2|B1){QC&24XVN9#0L$U%;4ocG-?m3m
JtICabHH)c-ze<vU`DE*!6jt%wg&eyhS>Gsw4%e0QrY&{;_2*Mu`6D?3j6uatGRZ6r*w{qr*E0-<GvVud6S;NwRCF^Op)yCkROlTY#LPX<CLg@C9lS9ursIq;0Zb%SLx}cRmFR~PAdI=hVSxazQ-@cyC2B!`-P)Eh?i%9^rEJFa5Wzkw+xe`
Uho$1i{qc+*L+rv|NgI=yp^v5qGxYKp}e9)6(I*~z(Yb}bNL28ks~*Y&*T?6+b#aTOSoXC(7=AK&VA(T4>@-Qq1#n(+E~B?II(#3YEipQI8Rilsu03LUcfWONoUEcE}?)@qNu+MmGlG~nz?##VV+CFc(`<HH+5fCgwmqBzsM*0a&zt_$G)JV
oRS;!VeTg+W8hGCK}m0As2#VEbA44WgiGs+&Mp*}ZzA;7Sbl#<={W~i6OQO2yB&l#-9;tyrKj5RT3#+<yjH91uf{3L2A$>V4f(BIM-}D*@=SaAg%RxpVNx?hodcrr`iODN%F1nw-_>?I%Ggasp*_!|x}0FwRr%!Z>kIcEGXk^?p=K-|7Vhe&
R~h%M9Nf%Uq3+mkj15#xuCq?AlffyZO3E6v7dM+|WYH0T=0#i!{dtJ)Y^1aca7Ckps_l$6!l)Ds;&bwp)0_ls!L_(QUlcm(t?$7`V*ySSXF91P)DF80`_<2Sr|eER|BB}%dq!Xk6#33RG#<C>nS2b3Q47w<%`mH4q}M}F<D@=?jm2xOQx;vH
L9Nq8pdXBfDKLfhtNAeEn8&W}JPuxG1jk>sJs}dU&CgNy?C79Ws*E``u3JpOAj30X4S~_xra9&f$xz?_Z-fvB*2K1mAIiCYPQF4|Xa|*})#?cr#=*k4Q}~k5&OxdV&ETS%DaRMYG?H#h3j?U<W3o)6($w}<BG)|E5O+1Bt@m6^JMB^rsi;{(
O;&SMmiXD+U)SPXx;>w=7eJ6TJY`@0{x7h+mg~L~Z_gt7(2|e(&PxaM#nnPud4#o>@^q`Q|E={kXo$bO)gjpSt+H|lPOv^(iv#M~<L#{hFRgy|!GI=qklj7e7XN)`rZ2|$jj|^TSM`j6Mgy~=c~q^z8?YGm!%bM=x&=MpusBC{;qwfC{(Z(5
;^Y&B#13)^h=#3@8S7yiD6gui`S=cU@)Dg%RO<%4r<~G>PgzN?egE}MD5e2Wik_l9KJ0}-_yuOc7-5uhkoQPAJ&T?@1DzYbDxifK+KLxAT%x`sJaRz39!l4~7EZV<y?Ico>O8w4737jkQBi$o;IY!dm!;qC!2_D6rtl<LpN&%GN95?|bQc1t
2pr}N;Kl0P7>203bXlk=NCiV;sK-a+E;^}XZ$64v9D|u$4lcUh(Q`<GLpd)TVdW&op_Ghv;bC_CU*)wF(A^jroL+XcFt>#+(v?Z@7Nx~S&P&zGpT*sfytvR$!tPBeDHeylu-cnRUl;8dBZ=}Ghfy-DOoz}QQ^o64%C8G6OIK1Rl~pBZzBxcx
^)uAcZ&h1+8W(^JJSqO1x4RXnt6JsNX<Zh6F}wNmtHl2FI1WeRSI>P+(5rpvz4i5cd~BoY>aRq}eT%`3*|8J8v9q}P;ST?KG9<Yi_0*=D{;lRY&#yXBk{D+U&2gvD2Wh`+qy9?o%x090^P67b$U8}*okXr{(sgwsQzj-I7$2>+sDe?Mj0)BW
T~DXcBmEDI28kEFd*ZD26tddVY-s6PLT}tVlazZsS1P0;j>mcS7uQYPt4ib^uhW=iu|aGLqtVxm#?QvYsL*7G-h`{|#<-jxMTwieD((&CL{wBeFo)xy7W;uI2WF40k+w7|?n24wl@9Z^jJPG0Fo-(}`*#s0ZU@D%0p*pNs|m;8qGZo$k}fT$
4G(~Lr!h3t^P>C1Q%He5Fr72ibpksXm5c<nQ>_Vn=a0u&vl+CJY<3U3!da**`Fko<p|4oXy%BzZ3hy36f@+QD@g45R8yKWkL{2lReWz#tWoy24LnT!l?;^uasr0JwTzq4daYO%1#mJVmo54jfEa)ffLvx(j@n?j`X7fIkm@}B!%@J99c)xz?
721tIyjhhv6JPLMu~r6-($783qKhZ`L>nV+7(I1wcQ!sqmy8sA*q_$3kM}{O+9A%MtO3S0uEf9kkD9-UUkv@iaL={Gc|uFQ&+L|g<0D&#jDhX?goTRZnyYldJ#=MCWg_R}rZKBwj;pker0VX&x^zId=mo*2V2-YB@4zYvvsJIa1G+dpGJx~&
qS#3gZT_rF^A%Sry62f1doOSn)S}k*Sv=_5hcg1+XoIF2L0psf$CrdM=1YB^^14pa2KV6j>;WC2G2OC<;&7`h+8z%DQF9}cDA*C-VfdoPQaY|{Oy>v25Pvs!GU(0A^(k0lUxt0IPqc>0tMTHT8SF~XR_zxenx{6vE9${tu_({fo1q&%()T&Q
91Xo78|B9B5MyWH=|)e!fbC$5?H9e+&)G7LGTuKMm)5o)e^{6Ev3`x;9!}(U;L4f(QTx!^&RyqiOgT>ye_8i?|5VpGYmQmp@ft_<LZhgC(=4Hzn8}<5{FvHuIoEFJ?{Du;#tW@2oXi}GVb~DDY{VL*$RYH4bvxY_?m{Fqg)m5FeKFFzPujC-
pZP%FwJSN5jgvgs7z%kAafvR7yI>v-qw$ai6QHZqPXqAk51f_znThmOic_tq0l&mD7zo#CI={z_P9fu}9%qckxOjA#e9?aEI%8(Ghe%>xiiLDx*QWT7#tVovn)&B=gA+cQS-1xTNd7x6q%fPm!V3C{M~PD%#eIAN`ih4t9w8aIpd9Ds-uwpg
>KE?KwBDcGolTXnyYU=XH|rG@c3t;hb?^5zG&`6d?2GnrzUrOi+;qyBznhuirSFPv;#>$S%&wRY`~aR|e|KTk&leF`ffvvsRT{2E4smyJ*Y_=VH8uzP(~#q)=&{f)DBMU4{}+4T0VP$nv|A_jbWdOya?UyD3}!(=MMT92q8LF?6p?E{K?M{H
V8Vo$P!SXq#H=8q<eYOJ;-v2Blj?o7&q0Cf81B96zW=TFFBbFl&bf9~?Y--y#LtKo=FUlbAm=N+X3C0WH2r{E+kF36g<`M7--{jO0>1(FpbM!B_M!>?dh9OmQ5(p{U-2v8`L5HR@|S82{6^H89sws@o|=G{8m0ZO=IKpiwfnDVn?4J5P2K-3
P1EatLC-WN^*1fkkVC)en2OVAtuFnhU%HWg(=J_0|4H3a#MiLXn3U@WTBS=vozmP;qf|W9CmDZRn{>fn&?T|<|E4CX%<t%tKK)gLwD3>#N3Dv`8NI4BMh8yP7tKK}8W*W6no6m(j*8L~4c1fW5v?d4Q5mZQt<#Fq4?UjJoCfGc>4w&%o=tD*
Md^hW6dOQQ^rCb^cGd*!4MpjL29=sd*Lp?if|ixMoqlqP(gWRD>`dzH6r}^&Zce3zc2W8t!#r90Gp<O@&&BEgp5CW@dN*pLbUtq=jnC`9>U%EFIHB!1(>kH+Y2lsF^b{2Qr}R88*Z6C?orB&2?Z2VbSrqwAr*qdy8lAQ$>2q%6-?TZMlfUV5
E{YbV$$5-U*5eHO%UYbRe!B6$8l3;t;QYU?!I|X$p8n?2zo5O*Indoy{+pT`+a2Ooa$Zv!n=!wmuj&0awKc>4$LMKp{#`9ii~qWgX7Xtonq8;qXUhFw)6QI!_*Zl@rgo}kW|;ri^fDXGKiA3(H;dBAJgEJdM&{N!e_bC_|L~t_W9oXpr;B-0
`#YML+x|ok<7<HyX3pQ%!CapA&l;GP_UZbUE&BgzU;eK4<qhX_-OGqt|EqcV|3ULoDY7T2QH97sP+Co_Oh=gaB`qRyu-lmMkv+tqlJL(?8u%5sv*12_k~<UbqbIpD;68qmI}PsKliV@5^G|Z8z#WJClE^2h&qa}z;1COwmqflu2H_gQU4&ae
-Igzcc+3n*)M7SIa^D#l&k?&*glIvM`HaXnka71VTcaIIvDdaji-LIhNEbsoD|F|=od$P(+6Z@DT46byVK=~B3&M{gJoBXZhvCjT$(;>%Nw|~NUevf|<Z4>Z-zQ6>9*5vA17uFOHR>5z%(Ig<;NGU<5p4z525tt{1#Se^2d)P;jFhIYfz2YN
=yUW-H~4>^Y>Cl0!Yh(4cZ+1RrAjSDN6<TtWnf<|X2&^U6~Y}sd^;(<hw_1kEP44=)=r^KTnjbY!pAL>TG$)8&?-*V>_X1KxF^B66BVN0{~6N|?y^N1P~Oo|h#m(h_Vr!x6et(&f5wzBJc<7%ejER0yq_R1XpmaYz<<W?y_U~Al3lPP1@6?)
-w4s?-*=ygrvo*tAP@e2n72UzioeYPuHoj&#`Gahg)7cG(I?H&qbpJ0hQM{|J2wn&DuOkMu@CF(va}_Fa&6=vA!!$L;Fj=w{LO@4N%S{|<FJ>jpg#h)4Ngj<D)0~R7}BQUcT?Jf@Jh57|1HYqOt=k5Yy{MRDe#kT84%C`o^acojqoxgulgn4
2k5_x?ce-u`1{Cn6I>0DS1zzMYPlZR61`&5QRGts`5r~Q05!;j7II`xL5uctDK(l&_)Do8r31|{`~-Rk_kr?Dr{C6d*~n2uD1iY#3JN9bC>!gbOvFvDM|geo?0U4PA<11car=;1HH^Rrw4=XWAG0%Xr%+J7AJ#*M+e3L<(YI@nLkaj*fnPMD
W0m@r%LU1@RA{Z`(snu8V%0?pqIMrWM%SRsxA}ALA#1xk)yw06Zr*6Uigf+0?zSnMIp1WxZhykltq<*Utg7A{o<{GYepiQoH9Fh+4)L$os~Znv0^FdV?M3J%>vMZL!Y{>a%;9o~b$~nL?-7>&!J6|zjN(7zH~&rlEUJjGImof8`Z`f#jO=36
XaftKm6ovTchP>fhI>EyrV8*7umbRynmrnL>q_diiM#}8ic~AO21!YUD9OXhC5#C3R&I@PScjILgE9S>Ytm}fTOFtY`lmfLM6c=84lzs8=Ufk|Yg#>#%g4OYmeTfdMf_)!oQ?hfl|{S*T#QQLZ)sI4H^dSY%-18KyB7W)<wI;z;Lbn_1L09R
j1epSYx+u74*EaSD&=Tc#SRO_XQY0DFGO7#ZQF}A-HkSLBekkmD2d9$tP%-Ec8Z<K(s~Pe3#o6Q8CI^(kYo-eYa{>7=)28GQ5&;sGjgkqeyfdk1bz}uAy!ouEo-YbA3_{?CnWxvQ~|ScGwOb7e(9(~oaJ+81#qXSea+`!-DpZfn^5a20hfo?
%j=y8eg*VKLNrBDQV}ztECzC7&Qqhj8}+IT+=<m<K|0iE8}_&3zCq0#6Ru#+3tmn$@Vh6?Wc?KXNLY^x=`&z=`ho-Z34X%Fe^!)F{w7gwKE_h&1&I$~U1>UM-3|Hr7;l4Qon->QMr|7)%}pp}zPhoP0+++vkZVo&eTX~;pp9QzXJgiVW5wt$
`)B^fD&*$;EoW&ZF!J^6ebxwc!;+KeZgWMurQd@3HHCZiN$$pQuRY2AnRT&!jK8pY*fwM-4gKt)-kPE+so~0t0^hYN*tJoQ^X-T#p+3se6n!(0##JjdrgZ3=lwEF*1FWH5kk`Sgz^;$5dTJN^oV$|Lma#6jqxM4IccTS0K*s|As`$U>r2Tg^
#_evD?VPrc&f(sOIYafahEnn%&1>`}>TFRbgp5J|wWFu4bI?Aa1FO-VX27+;CO|nOX{278ZQ?Vrs&=dSx(4~#Tv^pocD^dKl7pTj(BLR7<BvfP9<)~@uPjAP=3<`K0XMpeW%rb?7PJ7aK$&l=l_tH*koHY_iHpOX7rHYsKQu@WR+vw2=wA%K
!I@!|i=D$`XwP)M0CDa_KRk^Qdy{WP{FnG%3gX*gJfc(6UvDM&eLHY#2(wikvOqC{@>0V1b;J1CEIV-)Xh;yh6rJim(T<|ZI~Vo)@-LKEI&5!^BFg=<a$2CArGHS)V2UW;C&GLx(y8GWh2ih>sr9kLdbFkB*NW5X(<by^TSUF8p<dfhs#o-+
aLIRH5$TFqX|(qb+T(NJms!MkZ3(dyojPt`g#K;l)OO4Z{X5d{*C&d0B>td2pN8o#3e%M#Rw2bzs8F&Xd>HsVSwACAEC1GToj+AX`Ee8U#3{P`348=&RSx+E>B@yTgb$*;5;V4meD@&Vihq#rfUsV#hUw~@)}9`0Dvti+Fnuxl{rO$|Z?2nF
W*SvLsb0lHw8HY4gZUait-kWQR&w<I;`;G87^lVPhn6TW@WsApwsHzN;I?d((8J75rc(LHcTNf9k%xRU=sj=*rRYLUqdC6pj-`;cm6qV|;D0`ROR8PvC4}6Jy})IIPTfoY2#voO?*wk+$@qN}JJbxdUO~-S_%zvvPN0RDF3bDl2&kyg^MHE~
_R44|yU2U+h>{6KR{2eaDL|XkIHGm{8Sxk$S3A#E@CPzK<SW^-W5<C}wfBjR!Np$t0@B>drF_v86eM#r6LOG`eM$dIn9b)P{WmD<3?-|%*p)Q;9(We;JK)*CZy_f})JPd2x*Q<Usi^-CkM|K>gT8-<GU!s^8|XuEe~f*<CvXO^7jPz8{sOl&
$GAkp4dy}a&-|0I!nvL5(G=hS%%2w!?{@VDSfc@SuA$LYF8CJUHLk}4)!d0ud!vA_aVr`1ycEUd^fz?6+7*872CSiX!1-b_^BZauM4}sj^g|Fn1Qd8IeT7!od@jO%!W@wiS_13<T*(1{u?{Hw#SNa#AM4=E^?i`yw^?N|wS2vq_luR{74x=Q
#i)ZFrCC-fuZg!pH^A5Q^gc!Wh?k0Wl!y5svUWw99nNXdatJNj!LrV<$0{v_NQ!}bKjIe${v7((4dd@p+KyB@h><9%sD#KU8ZF>fnDxt9Wcy-@^YmH1Xa7x@{vJJ`fFsfVk?t|{zNywhdN`Jma9zwme&4GV7px0bS{LECt11p{9}nbDknb?0
AA|6TyaRtTSUAf<s)pE(qEQ|PIt4#OQdB5H_bJ&-qjQn!V~o;;_}!SFMBOh2jb@%e&tosqHTJ;`!F?N_iszy1;%MPE{EiCs16Bi#Iv@FX{&cz;C6_|2_mg}#ybyfg%a~{V+!5f<9lnLW!kFxF6FikB8a{V)Wqvg_+q=@w!b4t18w_xeZUcG>
x!gflp}z*YSJ7GKYA1&~nmXO#+(M1bIO=x}=FwNiskp#Mvf#^fCZzwD=yeX}WiQlop6Z>zE!0M^J^ud8zq#{_3*6<r(=ezCX8R7z=1Ra_hDCkc1@L#cD%^We_iDi1#&K>5Tx_J!<?dQuiTF+7UTT=s7`PJH-(A8h441`!wK2#YgmyiRdHx<>
DShwxyiIq}@^jId2YHR&2)IG-fpycHuZ5f)tea@Ker_?c0c9fd-5MTt8NG|KKdDohNK0*uW6<5EA$w8bSNe9ea{%VV&n)s_x}x%;LmFyMfTT9qe9z8DkEC%!&BETN(TkYRvPS3dCF~-^kiARuc^Y4a*?<`XcYxrbWnN-g8=65+f)beI`}65M
>}iwuTO&#x-FvVeQk48Y+o<fept(j4H+CD*hsGJM*p)aK=x|6hM9iO{{~N<)&<1|UoDPZmQgewTE4DOUfr6exoF1k|S3BoI0_x9?;qM|h33<w(RAU$7Ra3e&X~z)0ibN)=jU6o=RB(*(pu2}(N4dGG%qHl?2YDjoszT1;N>~+#lx2%?#$fjV
PcvpZ?_j;Y2RY!7+KHss9K@?@Mrfwv@<!L7@@VNqs!A8r1Z#kk!SZ$a*UbBDk*bE-N0Fv1zo(^87ycGCEaa=eTcv2}{2t_Cf}}bG`)ez#@MlQqV6e|E!@jH23WPW2EnGlNc{_{tVkVt|UdZ8v#!Twujxm~1Pt5L*At?5Aef|V^iEGkyU~kN?
4~&hX4Yual$918*IvoXPQB3pwd{zj0F&rfp&@%|V3pI_R9#7I;ib{L_OLQILLGIK(z?giEo@s6_b$Vf*U*b;3+^^?W1n+s+&DV+2y*#~!XBef?#v@8cR30s9&GWI6+VX6Y-roi}E`_c`SUX+{xwbQ(ZMJqVrBTLQ=WF!y8R*;Z!1J}_-ezU@
a(dSI(D|7P_#BMr>lmXMJkp%y)SzZ2(F$i1Uute75AwTa8FVOaP*zN*{lL<|-N5p|?ZC>wVu{6EEf%9H36J+gO-jS)6`CGbg8OhZgIan&CF4<pO2K_33hoB!{HVw66YDr0#cG3Fk7<;Oa3@M+0du37lnwt9u?RKuW+k&?sbP89ye%G~>amiv
8Sd(E9|P8oWjOoLHx)3#0ooxZfjY26sK+`Ho;WR@8-`UuJkhkZ$GA@S{yE->eA*)XUGJa$C68l3lLG%89O%)SpA;@w@wEE<r|MlD^;+-;^{$HWZ~ldPSNNOl`%kwkhI()LgLb7LeBDXyDoy`dIXPIn`F~K(F@zueH^#l_e);e8<3`j!-7mU*
>k%ID|Ga(WLfogcq4_NPXL(Q((Sub*?XtpjUusqS^0Zj1>}$%>QMTd(EpUoK{qt11r1}=JaDy2X<P=vjT^Ty?YuhBZ!@LIdtA!jz4<1AKPQ)t@x?O<UH3d&}1QPv9MUmyy;i#%t1xTe^I4FM^a$)4RKST=K(N)FThcbimjv~Aa++S%r_4384
N(Iz<AGo|Ao%E}Wf%K^lECK%<;L0$5BFw)y{Eq_VCbD-@zWHHz3jFiK^fLaQYUMs~enI{|+-Vf_{mJS45LckQ+fOPlGpwH#=6A4&@|@70izqL8T0i8RR&KGdUB$z8e-YN>L_eLFqbK^u4Et9P`$6*mZ`5ll>h<W~sMoV${G$4^yI$bQxr)dn
`SRT)%(%w-S^N#1g*tyrN4(uETHxN=x3td7RA0`rC{17C)kHqqS@dciW@}xfndTqj=0G3mR(NH>!6aFvd8H>qIZ4dYnBteEHfj1=uXK3Ya8U7NS@63MY1epZR8iF{P2Y*X`7G-rM*UHTt)840%U9y|qMij_Pxx)}EN~LS$?fFUD1VBd$9HOj
z`;DNJ?P6>-A~*O+<FStr%hawuF;126STYh5?I++Yj61Jw4PhgkEls|(23RP%eLS{$7`>nJp{^Y(rzwCeUVpdTErbu=gr_d7poJ?%eBFNDXL7%cp~EOML#!IQs|@FeaKhNX_g8%q$o-@M&k^-K8@0upD?a+8`4OlmwPt&y^pB1SB5^+t?<01
lQ&=2y$s6LSGZk3Q+{B_l5_nkk)26RopcxxIfpkRSw<ct+KA=Y!MIio$F~v~?*fdn$bz|;6;^m&=c-c?IV}m!*F}nyQ`ZXAN}YJEgv8B!0PQY^K4sp>XZg2sA6?F}<Q&4oh?b^msOJvMie1WPnCNCK`qC>-t@K9prgx0bLkpL9CS9jT=@-m`
PPBsGgxoPkFW_&z2zAgMe#zg%k7*J59PYE={)c}9*VbR~Z-sQQ#%rN}4F7IAWDcZzTDN&A+>P`Uy36ZAJt6rlguA7l%cA`{iWbF4WZtCGfF6cBO=*XG%oXVgIqi|tsECqc<#f1&dUYT=BRRKq*ife|hgnYHjv!tP?mYBE1~3Phsq}oYFnzj`
<g+l7gLH8&t0ak-(iA4u_eo`**P-QV{C&vy%*~aAzE<IK%oNDuUSIUpG;f@~oEt!H_#S;FT7hO5japbiE4ht2nKGy~$(OZLDM%ZmTI$T1l=f?}YPFp1=A!1qy&P^u10gZL=-sOSzV7Zgr_m%&M=T$`12!2uN>li+#?D$&owvz)=&05XL)!fs
^WK2pnV~z$L3ku|6VO8(LL5E`Po$5k)4<?-@nn?Jg#zT^x11Oj5B-y&e<XBARIkg-4bb`zyN@f4Yzpd?JgI(}puMFLo`cyU@?Kf^A5=T<1msW-^rDvPQ(xt?+WS_!Q&vA_Y!meUa$qyyQeX>UJAV?l0=5Qa`WZ6u&)yxh6zjBux0>?dF6QZ4
4&0gEB)T5)=6MHsu`$vA()-xhiE1^rg46WXSn=~r%v*PkztbAz&w{LQJKS@e+K@MyH$f5(urp;Fkn5dpbQFU5M)=n=PsZM~2H_ptW4r<3o!l(?4A=wsHvDgg|9ij@z?b0v0Q~O-J_Wo9{vW{q7T_1aD}lcNyCHlDNK6~J=OA8t;M>3+@P8NK
1C<^ti-y4cDBRBihXAL-|3dh`18fKU9R5<Tjlg<9X~$gWTGftujt9A(`7>Zo;3v*`lm<Ef1E)Ks!#y4Tec*o9DMgE|XZ`z~I6n*bkM3-LGIxXwxYEwSTCuDof6L!Nwrx%iVB9X`*7PWPxT}&bna{#n{Snv+bK`7!%bS9gD*D9tfL8-&051c6
2J8X+3V5F9^7p_qfeV2p{khy0W0~%ooCEhe-tC+V_f+uQLM1yo9YIas<_XpucI-x0O>mrRZQZKtT&1O;%}+Tc=>~J6*494E-Ax%wkJ|xDyPt6zU>SD-%UCame`~l`09yhZx^HuHU?cS90yU<`c%jn49^*N{YvDghX>hY>v>MZ6{5bqy0S*Jc
3jf~l{|I<4@M~Zz;4iL5ZB82NdBCfIlMsF_{3pTvkQ&o05}oCBz~_M1!~awGU!>|GW12;a3~5IeZ8D@CZ*x~QrUqSrdVdVO2$*m_hxD#d0kAj1r@{XUxTiVC)SMsUq|z93uokl~(mEkuIfeEi>94YwclgZJv7UATs{;1`WnVl1EU)!-$D#l4
^R^f>;qIj^=DjMs4Sfu}6zfs&QS2ON)0s4y7w|mfeLmLx9L$w7fL{SSVCDZH=kk0lLZ^amUaju)M5qt&UG*(T)EX!?`v52!#p!%RX_ZPVs!}G@L6rlgX=_)ApoU2~SFaS&=rDHuvcRLj(!k@ulE7SG7BC-}35)|XfQ7)ch@A1yOvWPj(-Ux8
a7S&AJu5)RlKV3Yl1XbQy_{Ua<sv001O9RNX9Dwqt?iARYgx*D9PZM<qrkGj!@vx?7Ok*cKAKEH?oP5j<yk(Lu;aWRJzw4iU57gzu?vukWoJ>YmCZHn2pxof1sigTb%dMPA7X8t6FJ0{>>yn>*QH(7ajqJ=!FO1Nh+jU^gr;ygJBIX93!ArE
rBDk(xl)@n>|fD{&t>fmaM!a7!g_2%{^d}^3ieU!5ZALyM4Hh%oMxxc0o0?s{WJGKf6qxak67f}i@2+GK277rb{8wSw^Wx}+0|&O)zF>?>U*xe$|~zM^p;rFZB{oF#>&kolz1`1K{;%Z>%{*#3+vE3sBg8G^ZB#^V`R`ma8p%87mrwFk>&t;
sT^>>y-p*fITP!ksneLqI!oObB+%(D2>;gp0=tl<bSwc+=lqItUvfXV(*xj<9n7lYbfz`SmisKsmuR#7SxUn%@?)^)CCuUARX<H;MD7M>@>7zieMHAx$ch|Gc8WBo*Lhd+!boe(vmdxBLT<%~e1eugWv}PgfN$FU(atI8_kNbcm)I6)Sr^p%
dwVaa=@<N&eG_7>vA?jQG?4eYd2V^+Qq!(Y3$0wPVdv>dJs;^Vi=2a+<zoFCRMC*Tu+04<b*X}`Cptxz>K^ZoUm97ViyrK9@GxI_`}i8*HehGq8sIs=IIuSGFt8!87-XFcpb0DqtOG273{(l|04w{u@wbC7H_^7@S4UsI4C`|%;B4R}z*m61
fzJa60Ure31RMo?$3LhfbW3Rlsza8z7kQ0E$eZBz*K!lZ?==OVy%D@+S&ZWi+9<y+JqaG5lh8Z+V)XJDE^fESOq{@t?0wb^w2F5m^Q>#ZCEwxdBsZ<<m{q6^P2~yL?T_&eKF|8v79B#2dV=$Ag1LOe-phAdEoeM_%iH{^G{SCf^`Yr@NzA+)
`$3J>ZO~;#3eCe_*Uq(BPF2M|@HD!X-@;swuhCzO+BdLd{7O<Iq!fO#(EgEcvsT$r>q785pJHEXY}K;m9gfY{fd8~G^5ghjuMZmr_$7C}(Ue!o8JL^L`!JRj-Hz~I;2yy5^6n@8H0x>f$tUWbWP-Z$Mt8GuDOa?Q@cULH?~ra_H9v<sEO3Pn
Wo|3HfYuy5b!qQx(BF1&{}k>!-L+bfiI>wuTuGh!^}vplVX9*V#fiHd@N*RMbtnAysQZrx`Dy&^?snBHXdbv|hZiMn-j1@Xp$_{&5nct~w-jk^28Azg_ob>4xuGZ8e+#2ih@M=nP94BQz`q&R)@n802D$2HXba4YU)0^ERakS4vDVs<+zdl2
fWPo-DE|&{>XoRRs?{X?9fbIDT0I!p1N`~i<POw-t^SOmtJ_p}!T&knP@vrFs0I458LO=Uut0IGtE~DM+zlANw|K0*MvWurk3Gz~5;)I&(EG)j$p5fE)NeF=u450f9<_I49al!GeG2pVh!vq?woZo>66kf3OQM8aMX$4H9r&hN@ZVx-C*crl
lD!2v)V4?J*I~Thc6+h#U~eV|MdJK=vSFkZTJ*EJYgZ5d*Q-^N1_`G<`r{|gBDrnr@GA6Al9!=1Z4mz_^j!<Y{zdWC%^;sHR;Rj);O>BQi}-TH8saY1zf*g$+_mgax6oObGXvC_L{~^sHsrr*kZYM2V)WX<e~Fq8lEYaTr+FCvr3jG`>ZZ>5
G<BOZ9|W_!p9Z>>1NtbtYfiEp6{_8H7ng{bq}z(?M^9xZGb0%^-))P@CT|A}^e9E-d}gBUT4|I}`>)SyK+Bt=UsgFY=u!03&u$0&T?kIOv%)r>Z<+LvJJK6yO@`d3tJChAxU$(*)$G~in8;JS0^{0@hSG@S601CI!PquPn&es6+dGtO04dY0
YY3I_`D4D)?iYDco!%BeqS2IY@(#qBl01lf?vIGv@+PR1$o(SqR^XNB@wdS<)FKz7{)2n9eufsvi?^UQU63=lFuPYo<Q<=9BwgOZ4@9OVHM&yeCTop(bn+`}r295?QnVmK+YMQd%+*{_b;F{{uFs>*+U~1HH<}XiWR>wh+n2lQx#|QRqrh?^
o{n`Y{uO}-fK@b?_W`Q|cLOVH2JP^*@b)Jw?MAwi^n)|PxVlM_qSi?|`gOZo2UKLC+r(gH`6D<Z1z+cW4gXE<2L6)A8*)GTCby~Kf?fnN^E{q~wK|^f!ta6b`HWJr!Uyw2r4M+L@1-BGx|v&0FkW;TMu0w0dQ*IQy61s^b$E(13o@66Jaw8x
fpp%Rzv66^D6a@CO5>ZcR^NsH+nnPJG2}?~W^k4T=+acmAxYbo@|;`E7o4VMb4pjOUZ-wDT*~iLzS4b^<a4Q={g`zxIIu-lWvt&N*kgNmbM=;9A+ORkPb@7gL4AXF3v;bBto=NTXg|8BqI%UM|Jd@un^NQ>Dy8m|%Zr;#)cP2HiKazv^5k)z
Q^xf82-Z<K%=v?kPGy1FSObIf?TA^CHii25y&*0M^^?NKh~E5!9(ynUF&;A$SaE4quB+J&8<F>2m$S^6(o-En`B^47Jyj2zk2*3B8~8`CR<c0pvK3#8dI6jGPik-bJ3--td_@l{zsLKnyvf$r>V3q*<Wim8R@5OfF?ph&#zls^2V94%(&Le9
k`7XI0Vi6>@yJ;`)z9H3y3eaUgBs{-JYSu5Hqb>=&<L`}7OxIM*LZTHqaMOta4@n?ws;Nn^`IxU^wpl6CCAlG-~x<xRfMnfER3<-6>F-mMV^gy(KoC+tsf~ocUXGbxxnfDed638#li;2F)QCSz_YU`B5m~=DjDpbWg`bb$;w9vyf&l`^k9Zv
0{af32M<CLIgWUu0o!dw?b7I3@jt=|%LfOSWXG)P1Um7O6d;9q>sF_^tE(>r?B|xDZk#9>hZWj%wK5*ZUd+4(GdhPGVcyC8mN@t3+4MR0vE}wlpo<auA-i;4^z9ogb(1w6B}>Uv8r?*%a4gc;-iWa`(4xWMZN@9fVGAUVp;#qj;Cj%`HJ;Nf
yDAMbhiGJ1S2v4NB6s@poQ<qSp7HO6JerH~X+W}L9mc-@G4`CcsP`h?&b??lYE)gljMAwFZRV}&ozw;kV`{g=ezC&#tX90#Zeh*mxab_^-HN(L(UU$$%X%T*XG%9QnJTNh^{KR*vlM@$Yx3qSRY`@6Q7w*NN0OyPDrDC`6I>E=U%M$iiqX2u
o&Y)Oe0zZ<cahSm2RQT?-EB_+*W<zeeX9yeD{nWTFA(E=?Dw;+1fOl6Ls>KgK2O8v3Z!_`mb=9oeQC?xUyYX9a@SU)?Z66F0XR>&vkE!Gmb;@G#T>co3HlA(W)^T`;1W}~Z>&kwuL`KseC(!YSxX=XSK`%l%<n>bsHGF3pUs9&y3)@sHN`D2
4CGd!8QyF2l)n1Jy~<-OH!u_Y`?&2d#FM++FCgc>$aMn7#`g!&izx4Qtbpf%1A!BPcLJYPcQ6dPh|Z$BA;${8RUJLQ4Rfn1a0jq*B+$6-PVQ3sUkA8<O#1wa{-&`2;lm=e+?%}!b%eb2Oj4)8kzXK@G2aFL;YN22cBm%UF*hk~$r<z-IJf$s
G#kKl*TD|D$uOz6TaO+$B=&q>WyENNdl_F%tFdpHh%<xhnR54TJ_m22x}Xl%n5p3VZ%a;&baM~#GNZY>47*PYS8g5&_bmI&HP}VvJ|>5~E&d`eTz``PNUTKW5!kyUbR+hqrF<qv^|({g9Kl1~;^w!`o%{n8H|IL%U|naLAA|OvXPRmRzjUT~
QzI_dai8a*==mx%&*<vzMvGj&S?x0~M!v+lx)5}Hsv~;+E6i)Oi|i=9iBY)`bZUx~O1FDk+)u2-{F84{ORXA>x4+@(@Soy)e6@Cr7x^)2f)%m~97YSR61@cMtBK5dz1dGY#Pj@A>ZBzQFG?LDzbyb4(N0UFes*{BIxUxfgu9uRP8adr+)gv)
yJFm4D?xqj`sQeD2QT%L+*uPV1^00WZKMC&`!^dXH%LokMjup~`M^&DrzJPV6Zl;a#tq&OW%D@DkH_IIhTjqRf$RD8eO<abHxAP01Fi6_T{3)AmkRd;q<<1_36nf?5gsF{LpIh=;FfqJ5bupYi0AXa*N$PxfAYW3j$h~-p1~htRbPfSy@k9k
Kph{Vj&wd|?@Umkvq1UY!s`8wXY+KVxg1>XVASbZ<S_&O*CE|3;I*jZTu9*$g4%xsx?CRhUj*KyD(br*oM0K$Ya@2ha!9ug^{Rn-twwmJyt<|1+y?!yU0$*wd^6^2UEw6C2jq%FJPp4+$iTDs0!ZC9_r`wq3fG|v=n-{_Hh|uOUwL{N^5e^B
;{bY%`zZZiI;4{WJRSb8D63XkB==))p|6nBX7HAAb!+hz#M_GhY09n_b4~Q-M%1?=)kcft_Gkv=?;p|o2e9wSO*9AmlDv(nj$J{%V)@Ol=U2h`QzyvXqC3jKPHA&@NUy=oQ@MdH@3@X)XG|cM_B2~*yQ+~$M4;oS*E&ALZy-ij)NVc%r*@$p
X%XbP)%+Siqs~LhLjJm$u0gtgpa%IU?J?BoZNH4-=yeKkk$V|9!kLb&?#q;pUbMQOI8nOT^!X#FBdCzb0b>y39`I_jo!+1plM0Cjra1hR)0Ey<I{bkMf8I3cX5h=f{=nA|^E%*E;H%Ep{2oer&-vVV2RqsT(3`2U4+7sH(Fs3JucGyz(jxy!
nvFhO=8pk>@0X$bFx&6Pe7pxZ0oV^X26!W|DOTqtbT;<#UXanx1pTXw-ug_vqjPvK`a3vZOre(8`D2hi6Fi05tM{uN;d@BkOMMu9Js$WF@M++KsG;1bdjO*~7QOrrk)DwHKIAzHc@BpED2&p57?F{14~3jI7Na!?>*Fylz-qJTSrxy4AK_BK
Qap<4fbTz!(f$!!wtTs<Gj_PeD6y-e+#b)vTq5iSoz$IV(Q5a`%$ULpuuHzo7lX5Z4Rd@oFUI_Rm<MCVUB@Hg-U_Mt3H}1o`7pF-2IxswewnIL7rues<5`f09tEeCuJqwOL2263#heSuW@C+RLD|dE+8#U_`CW{ao<S|qqMyKt4rE73X_LU)
wMLIFLj9(rYz^x{Zmy?b1PFD~fK%b0MswAvsPGW;P~T#R=b}&cV`UNM=`wzY$J0VZ_0rTU&!&(`<kn`KWxnR9v&B@B+YEBvC$ElVR}-E(hB#SRE9H=<L4A-zYxNTPMZTRXp$`c?wvV6Z`w>zB@rtWkjGj8NEQuOK5T1wBn=xt`B&WnVpbxVC
d|t-2fj?u#9#&tC-GFhauO#)h)E6u3B8+Y?q*=)^^{RFsM&M<>2r=fWvxfpD8SCm5Qk>;BNF~%MM)GDMg9_BkVR=D*Q1O`ZQYnd=HU<Yhmv1CZ-6KzOiaKRI7~1~%NWHd{_jl{TttK#Uj)Q+qQ##1vYDUWmy07GExz)N=-D=IGwOHxxQIis(
ULl6Lwh}Vudi2_P;5eGY=O?u9T$FKKS$<$8#moiWs;78#R&T#E5LyiUY9{)n4B9VNI8!l$KR`Uu{1B}`joV`NJdBYUhyHyKGx!nI>3+21S(G*$_#DPXPF^R%eILg13G~%H^7;t#N7m4zNH+vCV=Pa`PLoOv;lB!48zZ+Ct*wA`8-cYjo1Vvf
t%~|>L7l6kmHX5lz`PUrWC=HiUTuQDdLHwrG4k1o7PJGdCb6yf8S+a9mO?7gCtZo2oTbjge*j0HO7CK9JE0_@_X|K@uOzWk6I18T{n3+hkKuLo-ZHB0*vo5I85bKpG()||W%UxJB<9d}+)kal_f)Urbx0ohe2qGF($t#(nPbyI&3mgiH*)G^
W2M?y9r7kV6}y(L?&``L(96K%FfWl8xtc+OE#dyrzYLs`-2a*GOZa@hgyN}I_?2ifbw)qd)s8AV0rE;z<ocN^-XcGjJ8Dr{<)5SFs=H4%@5UM_uV%G}nK^_XKpnm%om+vYTIl!E_G3<$!WbO@<t%|d+$Z{9`owRgS+vx@RNJY}%jCVS%*d#^
yH-xo-WYH-cEC6vP*R1iW_MNe+Cj9wGVqYHU6A0z>b{%2%__jYmw}a?0LqFzjCAQ(&r>kdOJhZEv)_WW^MKz|tBmq;=m)=_7E{`)ewt3N`JXr+SZOrL&vS-aDf9w(&VgD!zv&CdI2Psg;@h<xe%F7EmSUbv@sIGsa9?MaHeS$^+}qAEm!j0S
knUFSmMyVQ-3U&)B|n0-un4170&8F|S}|Jj9n;Z!)iJL{FLE*J`z~hh7_6?lF#Zie`woEG^}^hFo6ZImxA}bZav974p>Np;FGCfy6~0NGwG{MUmXfO<@s~TVS(9XkcITqpMVxI!)I2Qbwxv%X50nN`Y-whr{bgtk{_DuAjkX9Wx@yJ2pUA5_
qATnq&$hbR7S_id^p&yHxet9ln46h5xVx~AGI)G>XR+G3i(UnFX=d&KZ+}#AAwJhMmpa91I?0*ySa&~<Hz2FJccNU#>?l85ogpwEKz+&puLp;fZ3OG!TDLSkZFs0}SMr@2G3@T~nkGR;&>f$3AOTI0<RD>2fUccM2@}$gU6%4tLWa}K{V9r?
BoaoRi557Q=yUbsY&lp_;7g(o_8&P3v}06&a1HK=<+F#@vZ<2~xlgz9Ip!oe1Mv#%KKeX8k8PA!LSDGr38c5kM*LE6ABDefmZihC<CKXN^09c9sbL;n;Jxh?w@m8ly_-yrX>>FmrIeUX`SGf>D=K%%=M`hV)aFpP!Thmxx$W>w>k3<>GhfkW
Iq#TmU1@v#p>>TNxIeJ2g8O~zy3johA>fXzzM=bFgn0apbwlWW8zCOQW!)IMry|7TH?0AodkR84e#1Hs{V!*rB_qqYs{NWZFbtn;-G=a&(U!r$iPjLC)eHCMt-IiU*19`%>yhQ$!hYI11GB0r(mre5V=qQ~#;AAny3)x@yeF+;NcWWWK$vc<
H5~47)>K>Wrb+l~_BtM8jSRydLrjk!w;m1MqpXME9&L>d-H#xq$B$Z>pqbrlgVH0@_zHWawGn-IIo#8%`w(-ibv5SM1@?Ap1N<f4XBfTnfpdZ90_C*#Y~Yu`Gl8qDZ0-nLXK7RuIc&o$>0>YDMOG=eAw9zXZq?I=cnI(X)F_pnu;ljK0JvXA
{M%K}9bu{A^VXACR}Wbt?TYP*e%1)PF5PGuG!b&}z1B0fi}jzPbh3r&T<}yZg<0XKHzL9LZzMz`#7y<ND+sqk`wb^!u`t|G=LfFRT>f6Xm2sEb#)5c1$Afrnu@ZlYpNh*6A}3%<e!%Zf(f&m|OO2Db&kFrJgxI<W_lbDz)oGBN7Wr`N;1Iw!
VuU+|{w+f+Dev2`PkxF2sqiUHjTN^;Bro>10BfmNa)kY2aeO=95DVI6C`&q?vL9iGZ%pmLa+C^p(bEy|fWoI0s*_CzJ79TA4c(eL-D73DV2?U`D8MdRpyKaEIDrQ!O^&j$u@~itO_aS#;tTGAltS1c>|SL<cQIvMM8++McZ2nleTaKl^X<T2
PE2IKD8R^71ZPR$veLi_3;(|)zLf8X1^lhVJEq>a2Je|Gs`eaJZxL-}ucHLXtJ~6Hd!w{0p5&G>BkYG%I&sdkJnnIe*e96(m!l3JSUO#5gP+7a7dn-tthLBlpU0cgj#{C+nzA~=e3o^<-pcK*y>{Sk9KKVFgqW)CXd3FKxCI$&Kl(NWt~tp6
7Ucf|D9j)`n;)^F^aSuz>tXkRH_;l8Jwo`NVfl?>mGm~Y+$)p%rl6i4(tXAk$_Xoa&f$6X1?r_%6@8(8ET?hoBVH136}t>I{fOIH9lSjtXqUOaSi8K{@%7P5DBE0um3bNXhdF#61!rb~-Gq|Z4K>B%+97U=*N?fpF5WnHs{iJAJ@~JWH#*IK
OS~@pH^e)|)~lDr-(Y0qJ!lpDpUF)WZRKC@D~blCg0gQ>Ud<5Em6uZQ;{rPehcTk{)V=GHYP>e6kqBOwYRXoM+{Km?^lWFX-7vPo9OP_JU$mWx6(yF<QZSy4onZcGkjKs@xzDhj_d*80Shzhqcz>`tUMIGnH^v*pERvg&gc))KoPBEeF8v?}
DCHgs>o4w1ti4jG>-I1_slq+T9#VT<-A)$&UC#1oH)m74Yb+P@AeAbrRjbi#rAKP0TK65=DsL3)!8L;~Me9D|y3~N=G*?c+w#i9+qE>7QZ;z)&=0|<Md7>KHQ7i0!kxd&Z9le|*8}Rp7-uIrEv$a&ur6OJ&l4P8v<~gDNA@p%A%*+jZYJSbt
&DK;!2MWUV>8aDdV4u|0{FdKx_tj7~b%f#sZ{X!-c3>Y(Q#a(J>Mpa~hux2!tgN{0z&6WfWe;T|c5L>+^JtIThO)Utq3xv$)EnjB+$ZqF{nvBUYxZE>c_(2seD7<5Yfe$L=a`x~B5BG?f$r*7vdAl$aLWzz;_9C4a;~oE>m!is4a}Y39kj^0
wN-D**Z(ZY^0JQK!Fn8E74kcFBdQCxoLQ_x|2}9Bv$osvW%2sTijAY_!&dZPZ8i3uvdpy|?wYhMbY~>ibM;tt`U?9^b<nyimA#b=^kPg&u~9|A6C6>ms*}7c9-(S6hcB|QC!?(Tv`*Qf5eoysz2F4?M`=ww4fz#v@FjFsQmJ5P(4y_!3UX>q
tgNp=557cS2KMD7m-4F5?2z97=3kkPs~hw=9MIdQ)@s}47S?k6)P44cP%e{O)}4{ZT+sCn>gIQAwI2IHI{DdNjoQ{xcBG<e_H9BbHPlSr6>mW0W82_g5oIstI>@z_(%@#Pzm-C5Zd|=$)zodKdWhM~`pB+DjV-aUm8mRybwZzS$GY4RZ$jl_
8<jPoU>}@~dY%tnbr)BNRm9ww4eq`d1$&gxD4BOMPcl^>obYG$eMmV;$P6id4kY0L=!Z<I41PePtB955HVH30EnNj`H{w}Vp)I%aWuGvCuA0}G;dy>$_!d9tW69rE_a7vF4La4GMu+2BR3dhWf4@B4a!_7@8Fl`+JR@`$FQVKu^iviUFS49m
GtJ4Qy=J*0%DG%l*%Qb3?P!oL<+Sj&_)7?15Iwa%hr@bwL6{lKRIgTo`W#1nip9#pKLY<1MbvATSrPSGYt{?vRhDv*E<NV49Y4m=m{&x)Rc1q^TWK~bqCLCfsVKED9*O<_colFQ`KQNfpEhpmIUoMTV(0wYulcA?YHSwg!oPT|TM_eSnb{Qe
`QGgGC*x=;R}S{w9A!E2P*|TQcpoTBh1jTH%Z;PlXp!Ujjd=#j`^4-~M0vyF<zmN>=L=!`LGO`Yq{#ecn3o{GH_dDRr2ZvNtM{8`=fnech1iQ>y(<-w&i|+RYNI}8k@b1q?2G!mX7&r~QzcASIxJr-B$=37M(ot`M2{us7N!1a9l9t_|EKbf
axfmRm^Y%l@#at`M}<r<?{H*abQLcip)50<E{3!{Tf<%f_k7ymYt&McyFs<!x7{zL_<`!$7Im9Q_AAk(%K5U`!+1o!;_%hJ=<{!Kc2OAli}6mNSQ{9Ja;{SE3pAy_kTrTLik{R_cj5xuIkw{1Ecg=z$jTB$AkkUaOHxDs<18<_woyIogpf<3
5oIw>WQdf|?n__^!VM+FViZkakBhEFPI8j_JqGq2?7`(->6hTW(_cZcza#t7(okmqNy%bz<1Vnn_#?2rx|<c)bMiw>gy@`x-v97;&!hK7#F;0>a(E<gR4kna1E0e>z6<zFOs65hD`GvUk6}AAApH%6405%LHN&Pk%H6<kv0+}P+{}HE-&?@P
jFFhij~YY|xdx3icDQLuj;~`3Wy2e3eCGz`cS1ak9x)zsb-Ij1N_~g>D48&@!`In(4&iqiCESkGk;Z^0X`@CVUA-Io1=vV&5$RM{-J?lY{K7_F<@MK@U-sI9?;i)ryfJv|$MuW7XRKU)(tcOps^{~kb|H_}g$9i9M(e^yJ@0*k9Z$X=kOX(J
AAI2s^~TTv{~g!^P6_R~tq$#m)(zcB7K!#aZwvivhw)?TO`X_V$wJ!#n_MEtY*SWQQ$P>Wm7P(Mb3~He7^ZKhPgeQfiS}pF^+szqhINo1Es@BJI-H*Hqs8FPiO%5<m9~2trGyr?bS1F|@>E3KC-V6Q@JsR{=y6CH$9Rj}xkWpdP&L%rqFi<N
UM!&+;8p`HRO`><d%~NDT_C|Fxtp>XHJZPo&y^%Jj59!s%JUO60{=C-AM5B;oKNk+O|M5ER>8{I4tnq{-_JjxPP6!CK8W1wBcIi(=GA#PT|o8eA<VN3>P2sg^+(-t!NKZJdxzpb8uOzv@7^-lX$1aOZs3Z<G{Z3HUN_EiqV@)6+QRrGV*%#x
0Z`a9lR558<y(wfkn&|iZhoGO7WGqDfLVGsM&*joe&l(yBA!C^VxOJ1o|-@ch(HebC3G(^Y(C#@OwSmggUbF6(gMFTx+JQ)m17SZW@wkkAn~7paIp*Zk>PT1+r{HP%FS?#MUyUxW^U=&aK!HgcPEU(GuWxmh{-6-<e$9>x=91Q@%k`NB*vjS
>g{Q?R-Xka{|$PBPqqKt#b}$zPBx7_jd?y0G;xl_+!GA>riiEBn_X(objEu>MxJx7$4q!j@ze$C{3fAxv9lppe(t#30+dANO^a|>9M5N{b!aQ;UT!@dz|1SnFDq%f97gj%h`W?!r9*rOGpsB>Od}D~1$|x4H$nbwY^-)C@f70)w;kdw<sUF2
gWOg8DcV2WUC*-1l~Fe{%c*-7wP_K?rCDqfWFWBy+R{8LG1J)@t&I6EdZn@PAu)}{$0uj}=*;K)%>$T8oA@#Q!n2gk*M)l3#17sY?X0Bt(sVQb1OA)%BD7a*td7JujB+c{0`!86c_WI^Q}I#cMlDc2`2t=sWdZj|#2ew3qwC|BQU}Og)gjjw
q8H?*!ye4rism{8Qo89BW+8`zJdq|_%j~)8Zt!0J0@^J0mJ>0W0)FCh4(yR-(erdZdhv6<gSVnqU3nypVp+E%MdO40tuQ)=swA3mGP*voD_V=|CWtmhk8_#Ci?OTYnUo!U)fh;xxUU-`qu+~}Jr4D}2eei2e%Dp?{s-pOPo7Q(%`(p0day^N
f)ebf46NHck%@T%-9k0c1OEVmj`A4ZK`&$F?*x^<A0wE-c~p+Ye%05CIxIAFI@kS-@2Ax~OIdr8H-+={-F$~PNx#Nh2>M!5Nz|3lvi*D`%AA8fkR7)M<?#oQqvbu>RAr?tMpqb7dfojLC5yE-hs9dk7ob!_F)yBVKjGKm{s4X5pD)FXE8x<m
N%_t;ZelvT+Nnc3u<mPut=I`1obdPs$Psq{Cj)N*z7D(*I5nE&eu>s}58SUN3>pAz<e0S7v}h9C!_d3q5{s=Fy3Z5g9*pouk?tYPhjEDpbWzmjhv0rZs?%c#A0Ex;3BZRC?@su?63s*TJFGADpuBNN*EeDF7YOeQ_k?I!x(2w>(3Dk$vJ_zH
5KCb+#Ck##r4`fYgnx<C;+0jFL`-FGUaTQ>(${(W_-tL??4BI2ahOjReFeh1=}Wv*{Yzti5L==dVSGp3t_|)s?hEhL3${9~KL4qD*V2!oUJdm9Mbx{FegNUk^gVyG-Yx%T`~K7IO4lR)J}#ki5$!6b6T-{sZW!L|Uo0nItAc!Nt*rn1<;1me
2q(Ri|F4aE(f#t@>BlWv8`OW7*0hNBZPS_|{D9WzPukZqM5%RpXlJ}2w33qouBm>Q?gve$u72PzH*|Cg-X*4m_0I%VOHuwo47ocJ*i5XTz9e9T_1}%UmqLm~+C|9i7p;q5LESi%_iLFdMMd=ntGv3`-jr6c*!BtRLLX<j8xWKqSYDBrVgc^u
pdI~5N<7XE2j#7hGjf#huGRx3y{et#i-i=2bHa2xmBkhL&V^WJ(J8JhwPex@Vf?fFAYOs8<RZ5e#PW^QFv$0Kn9pHlAtoIdjQ<`!40kEo5$3-YJyij@>^Lpm?hxP7<R#*0?W(Z6{Lnu;%x^^z<*g0<og&Ihp4JaXPAfMrY}cN!-4BQLxF+nU
!>9Gn0S@}NFzkmz|D}4}qCJ3m4b+DI#d`G*<KI<8f0ogYcr}$|k&d||H#0BLKBHq^aqLgs5$9`P=7vW7v^jnb7t;@US$dZ5sPlvBYR!l(c7r_axL2Ca*S^4R-W{|54PP|UQN@FaM3mHWJXuKx)fuj=>jLnAnY!c2O%=J@Wgy>U+*|wDFW}<3
=!mm?(J`lEmZxLY6w|x&$G+UG%2V3-6gs9I^ZFsa!>QN>#EzAebKJ|Ii#5?ojPk`6eo|TU5DoQu7Tbt9{10uef1&oNzY~3Xzc$IQPx<ORP%L@00@wR9)@EGY*6OLf;=5c~X<@QxG2f*<<)?u%q$xd-yraBNo8|AuD9AnEiirP|FW*35K3n_3
-;6oXPD!I;BekdYh+l>>-2ULazw_R<Oq%M-S0ozH0REV6_a4w4e%-r8AMK6MgL90ly*yqEF0>t}RClY8FR~3~?N}t#$?BZY<Cmg^T*V3WD;4M@)NFO8LuiTE6LLcuPRc@yMkmh8N!@;zbKJ^mRCdQxVx_5WVnNhYR<=c-y1;varfZhc8l->&
-i2A(95b{M{^x|}7h;WOC+d5-zJXVJ#i)wjfWGh`Pv~-<ExMe#^ddS<tif#cY_5%7c*w6rcYyz02X`aAW@589GFAzEZ)sibd-%K@{v8qj8Kk=dcnIzqy6~#MDEA(?%jkhE@VxLGCQp4$MN?Wjk$~gs?p|QyGc7!OHNrFO46K(zbrvTwa`l8o
TcgL-tzlNL^D@;PzCc1hkuIjBa$mizv((9p=yrp36`Y|5^ShGz=0~vKtWt7=4tG6eE!yXG{Jj?ePbM#KMO(Fz^TYcC1?q<7Hf49Hz0zpNS(^^&meu*qMy{;B%Hr@EZlUb%)}Wu%T%F)$(rx-@US{GpeM^+6Rzj!EQE*7WjnQ15=lR@Qm(pBy
n=`7uPC!axKF%enUgAgI9_>iMT?Vl?-HL**MJ(gsByvgkwse`Y_#^jNj1U8UYDsvX;ly2tpzlw`DAi9C@P;U>v-TkWczEw19^T1}D-CP#-G~$4=g|I5cZ0+l^hG1cM*+@{8tMx-5oMJ}Zp#{K&UotXK=8eZY{hRhO6=$L(N7=|F5_&zRmG6G
@CNtr%jiVen4RT-2Y?lT`+${zd%XViB^KOyphDjO&-UNoYUuxp{<%B_Sj{iTKPxLZ5Ah=47hYLvreCj#oYq7ip4-G)5pCkERwoRr%<*ivwX_ZTDD4)z0(p?G8oHY~sgQXs@LG2nP&9G#c@MAw{MW(%1m5X>2^6crnIx7_#<@8>8vZW<<#yT&
@V^!fe;ar)+&{p-2f|kX#R9@I_}4=C7GN1*HZThRLebm-<A_%Q{`-Ip;9i9Adg?7|4qphI26s1AUMBTX<>l}Q#D5$(4(?mwKL+7_fG@#)g*%%Iff3iBIQ(^>4eaPHWFP*W-0#>jv7#M=3}s2>Fjq1AYW?k0Y6AxG7pI<<X$*9V(Hhg^>dtmE
LYF$XnG>)cZ=f@19O&{i%#%y7jz7c-yAZpISdcy+V>^c)Qx=d%dPE~JHY0$K1MdMo1-ujZ9Pn1)OTe3euLApd-_s6^;0~`7?ZqC{&KpJNgHp8xc18Fq?+3YafmLgpTOn7@G`q={MKH>}o#K#8Yk6P#Z(9%f$DM|>ACh^*ElYdV4Z(BhUG>`d
Y-PEqfm^`4;I8CGXa}&0+f!M)spejytkFE+W+?mRBit%<J8+DfMYqELU6<%;;HL;b6aKRh-U9d?!kfW=8^UV<4+Bd9ZP(*egv%JqSRa6YIp7BO7|Z+ab#9)rUhsKnC1;Mii*Hw!kn&i{3+$+CG#ufR;Xe%F9{_Jg_%!&Zy5LXYj=DAz+HblY
lr<l6JJF8__Z){~@CR^;ysC3H@*CDv|7VA&t-Qx_`x(6vHr-rA@`}0?*4bfT3E)v+ag0SSFdgoE;CPJFP>jRbaDOAOv4J_jv$PBSVe~yXfC$}<alafidInZ`AJC#tfxWQv$qn@$+!yQrYW3Y5PwAyU0*a1sCa^b&6$np#8D>j-O|&O9Neqsb
qND67tLXAVlYqi4&ayRim*{ePy2X5n9itC`z3m8116~1q7uW~*Ht=fTRN%G1DZuN2uLJwp`>f`e$^DW3CAe?4i_tT{I}t7~{D#;ot!DHL-)&p;q;-@pv)j^G_{%HlCxG|a;65ye?}vL7-2VVR0(=noFz{j9=EuOPykdWW7ED%_Q4GYC_m<2L
p#G1j+k`sFy~k&e)8oLqtupiw+V>Cmj{@Fem89nOcUEbtXJ1G`x<U2?t2m9dMg9=?{dNZ8N2wn5wjZ>vQ+FmGQZ?~;jCGiwf_n_yqwV{U>y5VDI~xS|*svbg*&o7nncY(Pm!=wYu|3Y}L$y`7PTi4SEIJ(Ix=wSNZl+UNXQSDhKILGisEgfa
zP(eu9=hBTZmt+jwx85*Qg$G>@*6Z0^YBuqalB3JGOJmlt6iH~#kO)Ut1PwjX6u(YN4PHizzeKtT#MS$68{`$MZAKwDtZp+_t&P++3wZ;*XBXD4CeP?_a(oS^&Ma7>@zE3{=RQ^p-pxdI%pomNQul>sI2ijzoMq@%au`ldzQNWF0TuYo41Rt
Gi{y!MQG=6W!$0$F_+&m2iV)J7W5nswHITKnCORPmS{GwBDtA5#kwB6T`l`I^tzAvH<H=`KeO9WS>PgD?iFe1FW>%zyIU5GbW5S$N8MI_E9+cvAdAq`YtX83^pNZ7<7r;99o>tRAKP1am{p8wdXIbEt#o=CoIwTol9%UW-I?CqUirutPPOYt
)95^}h5b1A%(K19_9~+xxW2DF%oN~UuOpQNu7$h2E}URTax|Zhz^%c(AMV|7TYgD82xPby11rP55?B^8PgVL<*}IXyt(El~od)>Zc^<H@PxL16KK}^60(=neQNZUBJ{I`2Uq?yTn&OJ(K8*0GV^PpB$O{eCdk*<JmE5Z;<bxQcO5iRxBG%1r
3G~x(_i67{>t6J9Tl*<%Fr>Ran4e8(DnDd@f))85cAmxDHqo3`MH8SSOL-7$PI-*%*Jg1?Q=Ac-4V)_UmU#vp#*W{>YQbf+&U69R;dE~32ru}#sne@&iu#u1JBG&#_<Xv~jfZwGQ|UPx$P<+{he_Z{R$=}&bB^*3)1W5Ka<iJ#ie{O$s1|+B
7dy7O1-Z^NXW8;yx}(@3*P15wOQEv$yh(H}cCp3aE#5OOa?`OF$@epI+}Xyp{Eocd2A!W{+(Dn&JIyZ?51c2|(oHoin$2I?CFp*=132ENtw~(qx?J4Ichk^M1#VZfzq?#d#VitcKJrNi#^J9~N6hg)pq0X7*5G9*r>?usFx2VG3BJw^zb|HU
;GYfdOk}ycX{x`%d)k<bUA|4C4UJB20zWn02K~pZe%vk=`BB-oX-YNi4|s(2torJf$Z2v@q_OJ3wb%{nf+LXc+R6L(HA)XBvFd@VdCWK?@q)7_T~j`u;)#Vv4!-l)kFLjR9Z&Zmq@t?NP}J~A@Rj!h)fYbOs<hQIZ5yj*B6{*Z_&<U0`+<+q
6N<9kZxKBK9BPfShgr|q@(Si|%b;;~dFx8FdV)RJdY=#4cOc&L_L+J;@KYPy*S+f2XnLM=K`V#bE91MZCDDgL|3;$a_W;L(PRsY)1c!sZj<vAsVF!6s*}?Kqs>kCH?|#t1F(JOpcc4{Ip#SbiF7q)?ov}aHarZ&)j$1LBuViPRcW^^c(j7`}
YOUmzYM@FRl>F2b-1aZZKd=_sLfPYNp}uCrDm|<31-4eY!)|<$Hwd%(LWF!yXF{r)1D<;-U$1WXoe924ZYayQKijI4B2C@oT!LIQltR=-`3_U(5$9md)C3Q+$ryt6zK<Ti3hjCy?HUZ62<&B-p_eU}Zv$nt`4;;aKd)Ca@_C^BqLQ=;p>mVG
xHS>&yA8R#g5K(9zpFXu2MhfnI0bxK#Y6|==jcw9Rs}vc*q!x$hKn3uwo+&iPoNZc9BS6r2<|3+k$eF3U=ZENkJ)7-llV*ChjDGfciC4^XX`F|i51w!J_x!JoY~(%8TPqW4^nqnIItg@L03^CS(@^!!elI>t2a`?cOnSur!{Y<xuEUaI5jez
tAol`H!ctFNse`^qL$m;jrwbFSFjIQrLn{BvkH>xrnW_)eHfyy{Gpu@DR4eU{GIOYJR8{4oe6qi&`e`8B)qTq33rfQ41Di#zlNUYw@Z}KzE2V9Qd4?X*|CaiIUsErT7-@PGl55dSy~GCH|CN^dlXnkJL-GkUBOf(UHgy>J0y<svZ%D$R^L38
mwujmgsTZ9QSxj&{2ovt-{nqFlw`Tv7=K@M`xwuIzd!0eAKsV#4y$_*-Glw>K9;Y8RRhmAmgE$9BFn35jh<C2*$wZIesvmtAL7^H-%@Tf(AT?M%b0-F_hOtYA!MpLbxrV(d;#deD7%fdo0d6SjVq`GDD1Q9ix{F+$;0mc0p#Z=5t=kCw}qJq
^%l!epLfFh8M$a(0~T8pH(D>+hxtM4HCrr|-=PO`?r<*}u7g4reZeC2o`kW+g-63^$(LF=IKO`Z?mMv7&xm-+uE`PgS}7OnrkLt)i)y$V4bi*F_g=OcCRKHP$Q(M5d8ctF#z*e;7l!&~3iapvL;d1XWkpU?+Ut|Ui^6@N_vNwk9l<_(D|n#W
^_@l`*6c2$GRohIF|47!D<d+G)Tg>D-<lbYbtzoo2=J+9q*LPQq?S<}JO72+)1kg!Y$8>lDBbJdYV_b=>}=~L_d##D#YwRKk>>XDu%CKGRwON2s9)^uk}nfSK1r59sw&hca@@<L9@<<w?s=Srg>cN16)Ec?E7a4)y(l~iJ+VDqN_RNNGbv5C
C>Q=oFOGPHo@gHPl@)MZ_u!YI`<{G3g|O3P>PNi5@@+|dfp=;@?hVfm_MfKTKfS+C=>HdiC#V?q<3OzBXBDq4`(>~{%J(FD!T&>0FL?>{l$FCT+ebn3GwEu(tg@6KT=E1^t4HiZJjqJ(J$6azAJwS7lcG*H#5#Mc5UW$5e=d2NTi)4~M-P@z
FBuEDMmP?yV1-W&@0~YLdhRMD`mkbjH%}#b6*0&*sk=4XHk76^xUIgLucWs`3r(LvA`{!zFIv59c_lX6UIlsMDo9cCYT^}Zh204AVY&S!pGVEDo9&8bio26vhRnFj+0L(9qix%GM7!2*Oy$kK+6{I@&GurDJE~D}T7@;6f_;7m_dxyUp*35%
hPn~$s;|**1ONQ8C41vQtDD@2cf=mg7V~@Rf;}q1rP0ra5Wg5O7p>_96gl#8py(L(pysK(N4`VKagtN^4!PB1)2+^lGR6!g|M~o$CAvl5*U(d)d8E@DBeup)@Or)y@{!!>i-X&I4U$_MD*=A80bOayd&3F#Xrz>{Dqo45=Gw>k8tlufRDbNj
I;n)%E>PYJrbB+t2feBUlrI%F0<JOBs2Okt+-Cy61NH=d4D1J-g7BMwuflzgbFUf9lQX$2`e3iT732+cNPRP~9?$17km#Q`??e2t=1|8VFVv6v>ON60ALYw3Yok%hRF?D$m9=uB-$!}*@n`YgQ}&3OP#v1V*I9S-i|At=G~QFzLxusL0uBd?
HIfm)F|>fY+C!|zDOK4wJrDi!rLuEM>IK{d_8hAjxbL}EQ+oy6&EUVndeoin5%t#R7>OiNEV4}5$5~}zw@8kKlrvrJj2g`XKJM<0uQz^(UI6!};ASpzo6uO`6!!o>fbbsfB{Tq(&Tw7O*k0}o@CugOof@KM5y+80s4rSC;z4G|WWC6{bRGKf
O1F%%(*3>>&;fa0^Cn%5zJH7QaiHJVL;u&2!lWtSF9QE3m30R2JoJRK$9RP<fi%3w2<#?Qa&I$kc1xL+T(NFY$rSC<*IdzbIol~=u1l8F%a|7JbNZttm$~m7cer~n6Q4)Dd$^Bz4I&$oLc!`{@7n7Wa8pz4a6fFt`5C*AMQVQ*b8|Rm;Yiyu
ZUOCF?mK*imH_8-2AvQ8X}&?{f^Mzx6WmHOXoWBKFys6d@JcNM9Q{gXI7VTiALou*8vW!K@)?@PzxZ<A5~X+iJ<e??Pb}heM83cHPhs`N`DZ^u=V<9P(l^~}u~vTcQ{aY_>p!8aR%D0YkQa+C#Yim098y;I%P9I3*e`amOJ{@Q)JZJF$XD8<
@GnF^-2?Y<66+Q6-r&SHQ%Y01vI3JzLHh0L>nIK%RTlhHKnYUej`K(oiyTAg0kO`a>@3JvQWEN`;9_+~-ULa!fixcR`qDE+#LJ?8uN^m&SOU3;CjHHJd`M;KO74l8CAhD=$Hh)G8vEK;ph%Zt#m@!y1;v_-UHJ;`P9p10L>=y>F4P<OPX^WP
DerFOj0<Hy1n%W>tnsaAa|hJ_0NPg(_1z6#uRiK^5LgT8HlsdGQLk)pDCN)}o3Yc>L_aJ+o$4Zd1@bM4{92=JSD+P7qXj)6clSm)GvMDB{W_Po@NvGCUPG^>qb~-KSQ^gd*Wi+~h%1zR0tZy39C|AUyU<3KFF?Mc?(1*B9#NYfLx0>zFM_V;
g9pv$6K_pwA%)yoJs0b^tg_3I0?OT<zEgB8it)Fxp9mjY7ZS33)iXFp$_>wtTA-gq<0JP>=PFA8!FTP`)wjJ3_3p>Q9FTWH8`1u5^fTs!q)0_;>tUyCj9+s>7cW4ng^;BufSPpR{&X&A$KBv5zv5T<TZEs5oJP^DpcFPg$ZbWMz|NEJ2e{6`
?qC|U%4q@)ZIvVZV*~5}TmMf@=NcPT6~yt`y|;9?QlWq-rJ{luqf&we15{ANK+$S=d{AQ~AkkR0MNlM&-~+AV0|HthMg&X{H4&?#q9_kh(D(p@2v!lrQfr~5we7Cmdw0j*oUUIwJ$LVU+?hFZ=bSs|KfyW48UD^#Yo?F$*>{I!*oLjaAQ_iV
^a%CLu1(Q$uG9tR_!E+IgT`2;pVl?hp9g&bx&XQo`VjWz*`QQP>7_cjR*L;NHcP}1xn@B(K<8++_F=7Xr<U>85UEB+;?ReX+;WEu)uPqV72H1``kFSNVTJ^?0{z^f?`tjZ?p^vJlI?PcM5f0Bvl(Xc-FHDd5p@On|Gn(f+x4(qj)w1%Vd#m)
&M$yI4t+q*kY&*M&?lge!?h>j^nFNhIeNVq$*e-Q-H12sx`>var@TVi(EA+jYt?6v)P2m@<!&Arp28{JsFtI&PAhZ`@2_#XPAbrp-N?t#Uq6y^T_z)tWwk7^(^IU*ddgd3G1k|}V7w3eZZ}&_xm@t;w8ZU0Z<PIbHf_2aKV~z1JuPEo616`<
ADeUseePnF-9sLhV!2YkGvp1I&88MzT7(~1$(*R5uRJMn(aN=AIXuc3={JmP6i>4nz1fS`R7LA+8Q)m98k$2JYxN$u-{rE0uXoY>LuHDKiR_M@*+`8!X!~Y3b{K2Zo0)VAb6;5T7`9eld?br4vFFKiev{cei;OWOt~Q76WVwkY8$;cth8T4k
NhDZFrLi<NV~Vh=i<u?$wD+V|xSU1J+}A)`&2CS=6B!N2?#nl_j&9J4xW^D@ikMAxI-0(I(e82eqxYK`Rm`0vJE31=_sW=2C-nn;Pb>$~aN4WYQS?(z3zN~nD)&YD479^eB^O|a+qE7~c#!)JY+s-|+-b>NhYWKz&l_`=Vm-f35yOux$mV6~
DVEd3&WqT|%TL@%v|2U4HI79agEm`K&0y({JGX3wQE7L`3F=TkFXBn+dCnqQ+^1u+`v$g(+sn9*)Al&oPCH*wV+>sHUUMhh36c)|!eux;g8ct+r{~3?LRuF24&>0JLl|EjcD@dt9B|*P&vf}iZNKM1Bv_3#dqh0vf6Rp+%b``!rx<Ca82(U-
x#HuU^^%1=WesCq3YS+p^ru!GWqCmu%?P;pGqjld>v@Jt7;PPN3A{LlzMjYLM|md<L^}_|OUwM)OgjV7j013X5wiLLJu0N#y=dKqdV|!!-x9qJ+M&<tR<&sF0(52{7QWe`D!u1$Njl+Fsnjwv#?sSP<ULhB=AL}n!20AJMl?%a*J)xX!Xjlz
pjIc~!KJzHeKmB#&yiX^JQ**xV;s<KxfpiZjSfRi(XO|(+?|LPnMNO5bOtlmaw_C9(>=L`_OIvq|G2x`)li%+#{wU4D1d3_JB^80CYQL2+xa$=!WY7hvtBQTHfN%8Q1<9bH!EzPE$Yta@2CD1{JuSNmRuJ3SI>3XyCT_Wwoc^Rp@xCG6n}K0
VOlck(UBJPp$+Sm=MZIE;HjODvUku9e6A6ZfO=he(nYznyIIv288<rrqK8Am>2QcPdAu_%?`g)xKiSw%xZSI6+RsHy+bqvR$6{!3JF~ry<U1tQ96XB-Y-}fU9E%VH-lO<_hZtW0{k_YWW>S8O=bMes_gJdXzdO>YyHfSuU6C$*1>f>Ee8VsG
QTkgbUs1j}(o06_ES(8`EE5FtSsO1%N7IXQEO+T0dMmzYjYGZ(_0`PF&=m90P$);kb3>CFD3!dKro)Ygd9Ms`@qQuF{TF|)4V{ijh0{S_-k`4GPB!uXHh6L|v_I{(WUpNkDZpP1byB3S!wR?*jeIeM%Pr|(qI~Yn3t#jC9Ut!V?hU`!U7pC*
hKT7+a>#}j4;B?eIXs_swr4VWQ^a<8PGbY3vNV+o=c>@GE{*uh!V|h0DHsme5-$^&<$g({e$Vh$S&IZMpHzpJ4tl#&Yq|cL;cUF89Dh|fKyLD`O#TtvAD`<L$T<4n%{Z=t?u1To<(jaHRnJx77vAddWcD1;kwl~SGCH@xqEuKb)Zt+af&L1;
Ah2BV5jhX~JG3}Btw;S_DZwAvPx;g2&ss^nVU!Q~fmWt>q!0VOWf0{bS&d#uy`z>VCJ6Kwez)>5cU|>2Kchwu`aPwP>wj_I%=EVOaX(*rQ9eaEk5%n)>e;!_7Rq+L)&JYYcCTX1S`<u-Zi;rYf}RrH91V3|GSJmA)rI{2Tr8tC$!2|!a%pB~
W>|7+WLxyRM3;_?7e!hVr?pSKDSO_sKpGP*S{VN`Q5g57A<;kHkXV+pCw4H^koa3P_MtZ|^pbyi2V<8?N%Dw}kAJ46$;mQ2cW5#yb+Ii$b<W6S|J3yS3zB{1SnQ{;DN!K(;>WcS+CTmul(03Y'''
