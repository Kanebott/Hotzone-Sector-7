import sys,json,os,numpy as np
S=sys.argv[-1];sys.path.insert(0,S)
import paint
D={}
col=np.random.RandomState(3).rand(20,3)*.7+.25
for f in sorted(os.listdir(S+'/geo')):
    if not f.endswith('npz'):continue
    n=f[4:-4];d=np.load(S+'/geo/'+f);m=d['mask'];P=d['P'][m];mat=d['mat'][m];part=d['part'][m];Sn=d['S'][m]
    fr=paint.frame(P.min(0),P.max(0));k=1.6
    W,H=int((fr[1]-fr[0])*k),int((fr[3]-fr[2])*k);im=np.ones((H,W,3),np.float32)*.1
    q=P[:,1]<2;o=np.argsort(-P[q][:,1]);i=((P[q][o][:,0]-fr[0])*k).astype(int);j=((P[q][o][:,2]-fr[2])*k).astype(int)
    im[j,i]=col[mat[q][o]]*(.35+.65*np.abs(Sn[q][o][:,1:2].astype(np.float32)))
    # grid each 50mm
    for gx in range(int(fr[0]//50+1)*50,int(fr[1]),50):im[:,int((gx-fr[0])*k)]=(1,1,1) if gx%100==0 else (.4,.4,.4)
    for gz in range(int(fr[2]//50+1)*50,int(fr[3]),50):im[int((gz-fr[2])*k)]=(1,1,1) if gz%100==0 else (.4,.4,.4)
    paint.save(im,S+'/geo/guide_%s.png'%n);D[n]=fr
    dx=np.linalg.norm(d['P'][:,1:]-d['P'][:,:-1],axis=2)[m[:,1:]&m[:,:-1]];print('@@',n,fr,'mm/texel',np.median(dx),m.mean())
json.dump(D,open(S+'/geo/frames.json','w'))
