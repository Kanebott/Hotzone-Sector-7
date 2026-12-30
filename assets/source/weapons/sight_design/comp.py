import json,math,sys
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
from scipy import ndimage as nd
W='/tmp/w/'
tan=lambda f:math.tan(math.radians(f/2))
B={70:Image.open(W+'b_70.png').convert('RGB'),50:Image.open(W+'b_50.png').convert('RGB'),18:Image.open(W+'b_18.png').convert('RGB')}
def world(fov,w,h):
    src=18 if fov<=18 else 50 if fov<=50 else 70
    im=B[src]; k=tan(fov)/tan(src); a,b=im.size
    x,y=a*k/2,b*k/2
    q=0 if src==18 else min(1,(70-fov)/12)*b/2/tan(src)
    ox,oy=min(.0195*q,a/2-x),min(.0241*q,b/2-y)
    return im.resize((w,h),Image.LANCZOS,box=(max(0,a/2-x+ox),max(0,b/2-y+oy),min(a,a/2+x+ox),min(b,b/2+y+oy)))
def vign(w,h,s=.35):
    y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]
    return 1-s*np.clip((x*x*.7+y*y*.7)-.25,0,1)
def over(bg,g):
    a=g[...,3:]; return bg*(1-a)+g[...,:3]*a
def load(p,size=None,blur=0):
    im=Image.open(p).convert('RGBA'); g=np.asarray(im,'f4')/255
    if blur:
        g=g.copy(); g[...,:3]*=g[...,3:]
        g=np.dstack([nd.gaussian_filter(g[...,i],blur) for i in range(4)]); g[...,:3]/=np.maximum(g[...,3:],1e-4)
    return g
def red(p,u,fov,w,h):
    f=h/900
    bg=np.asarray(world(fov,w,h),'f4')/255
    soft=load(p,blur=2.6*f*u) if u>.3 else load(p)
    sharp=load(p)
    # hole of the tube = lens
    lab,n=nd.label(sharp[...,3]<.5); c=lab[h//2,w//2]
    out=bg
    if u>.55 and c and not (lab[0,0]==c or lab[0,-1]==c or lab[2,w//2]==c):
        m=nd.gaussian_filter((lab==c).astype('f4'),1.2*f)[...,None]
        k=min(1,(u-.55)/.3)
        yy,xx=np.mgrid[0:h,0:w]; ys,xs=np.nonzero(lab==c); cy,cx,r=ys.mean(),xs.mean(),(ys.max()-ys.min())/2
        d=np.hypot(yy-cy,xx-cx)/max(r,1)
        tint=np.array([.93,.985,.97]); rim=np.clip((d-.72)/.28,0,1)[...,None]
        glass=bg*tint*(1-.45*rim**2)+np.array([.10,.03,.05])*rim**2*.5
        # a faint reflection high on the glass
        gl=np.exp(-(((yy-cy)/r+.72)**2/.012+((xx-cx)/r+.25)**2/.12))[...,None]*.10
        out=out*(1-m*k)+(glass+gl)*m*k
        e=np.hypot(yy-h/2,xx-w/2)
        dot=np.clip(4.2*f-e+.5,0,1)[...,None]; halo=np.exp(-(e/(9*f))**2)[...,None]*.55
        red_=np.array([1,.13,.08])
        out=out*(1-dot*m*k)+(red_*dot+np.array([1,.45,.35])*np.clip(1.8*f-e+.5,0,1)[...,None]*.6)*m*k+red_*halo*m*k
    out=over(out,soft)
    return np.clip(out*vign(w,h,.35+.25*u)[...,None],0,1)
CUP=None
def cup(z,fov,open_,w,h,sway=(0,0)):
    """z: size of the eyepiece on screen, 1 = final. open_: 0 black .. 1 clear"""
    global CUP
    if CUP is None: CUP=Image.open(W+'fs/cup.png').convert('RGBA')
    f=h/900
    g=np.asarray(CUP.resize((w,h),Image.LANCZOS,box=(800-800/z,450-450/z,800+800/z,450+450/z)) if z>=1 else Image.new('RGBA',(w,h)),'f4')/255
    if z<1:
        t=Image.new('RGBA',(w,h)); q=CUP.resize((int(w*z),int(h*z)),Image.LANCZOS); t.paste(q,((w-q.width)//2,(h-q.height)//2)); g=np.asarray(t,'f4')/255
    bg=np.asarray(world(fov,w,h),'f4')/255
    yy,xx=np.mgrid[0:h,0:w].astype('f4')
    lab,n=nd.label(g[...,3]<.5); ys,xs=np.nonzero(lab==lab[h//2,w//2]); r=(ys.max()-ys.min())/2
    x,y=(xx-w/2)/r,(yy-h/2)/r; d=np.hypot(x,y)
    # outside: the street out of focus and dark, the other eye is shut
    far=np.asarray(world(fov*1.0,w,h).filter(ImageFilter.GaussianBlur(22*f)),'f4')/255
    out=far*.16
    # picture: slight barrel, edge darkening, eye relief shadow that swims with the hand
    img=bg*1.06
    s=np.hypot(x-sway[0],y-sway[1])
    shade=1-np.clip((s-(.40+.42*open_))/.20,0,1)
    shade=shade**1.5*min(1,open_*1.6)
    img=img*shade[...,None]
    edge=np.clip((d-.9)/.1,0,1)[...,None]; img=img+np.array([.03,.05,.11])*edge*shade[...,None]
    # reticle: posts, hair, mil dots, lit centre
    ink=np.zeros((h,w),'f4')
    def ln(c): nonlocal_ink(np.clip(c+.5,0,1))
    def nonlocal_ink(v): np.maximum(ink,v,out=ink)
    X,Y=xx-w/2+.5,yy-h/2+.5
    ax,ay=abs(X),abs(Y)
    gap=9*f
    ln(np.minimum(.75*f-ay,np.minimum(ax-gap,r*.62-ax))); ln(np.minimum(.75*f-ax,np.minimum(ay-gap,r*.62-ay)))
    ln(np.minimum(3.6*f-ay,ax-r*.60)); ln(np.minimum(3.6*f-ax,np.where((Y>0),ay-r*.60,-9)))
    for i in range(1,6):
        q=i*r*.1
        for px,py in ((q,0),(-q,0),(0,q)): ln(2.7*f-np.hypot(X-px,Y-py))
    for i,l in ((1,.055),(2,.045),(3,.035),(4,.028)):
        ln(np.minimum(.8*f-abs(Y-i*r*.1-r*.05),l*r-ax))
    img=img*(1-ink[...,None]*.94)
    e=np.hypot(X,Y); img=img*(1-np.clip(2.4*f-e+.5,0,1)[...,None])+np.array([1,.16,.09])*(np.clip(2.4*f-e+.5,0,1)[...,None]+np.exp(-(e/(6*f))**2)[...,None]*.4)*open_
    m=np.clip(r-np.hypot(X,Y)+1.5,0,1)[...,None]
    out=out*(1-m)+img*m
    g=g.copy(); g[...,:3]*=.55
    b=np.dstack([nd.gaussian_filter(g[...,i]*(g[...,3] if i<3 else 1),1.8*f) for i in range(4)]); a=b[...,3:]
    ring=np.clip((np.hypot(X,Y)-r*1.0)/2,0,1)[...,None]
    out=out*(1-a*ring)+b[...,:3]*ring
    return np.clip(out,0,1)
def scoped(p,u,fov,w,h):
    bg=np.asarray(world(fov,w,h),'f4')/255
    g=load(p,blur=1.6*h/900*u if u>.3 else 0)
    return np.clip(over(bg,g)*vign(w,h,.35+.25*u)[...,None],0,1)
pil=lambda a:Image.fromarray((a*255+.5).astype('u1'))
if __name__=='__main__':
    pil(red(W+'fr/aim.png',1,50,1600,900)).save(W+'red.png')
    pil(cup(1.5,18,1,1600,900,(.03,-.02))).save(W+'scope.png')
