import sys,json,subprocess,os
sys.path.insert(0,'/tmp/w')
from comp import *
from concurrent.futures import ProcessPoolExecutor
J=json.load(open(W+'frames.json')); Z=1.5
F=ImageFont.truetype(next(p for p in __import__('glob').glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True) if 'DejaVuSans' in p or 'Liberation' in p),17)
def one(a):
    k,i=a
    if k=='r':
        f=J['Revolver'][i]; im=pil(red(W+'fr/%02d.png'%i,f['u'],f['fov'],960,540))
    elif i<20:
        f=J['AssaultRifle'][i]; im=pil(scoped(W+'fs/%02d.png'%i,f['u'],f['fov'],960,540))
    else:
        t=(i-19)/6; e=1-(1-t)**2
        im=pil(cup(1.0+(Z-1.0)*e,34-16*e,e,960,540,(.22*(1-e),-.18*(1-e))))
    im.save(W+'an/%s%02d.png'%(k,i)); return 1
def cap(im,t):
    im=im.copy(); d=ImageDraw.Draw(im,'RGBA'); w=d.textlength(t,font=F); d.rectangle((20,20,20+w+24,52),fill=(14,16,13,215),outline=(120,128,90,255)); d.text((32,26),t,font=F,fill=(232,230,214)); return im
if __name__=='__main__':
    os.makedirs(W+'an',exist_ok=True)
    jobs=[('r',i) for i in range(20)]+[('s',i) for i in range(26)]
    with ProcessPoolExecutor(4) as p: list(p.map(one,jobs))
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','30','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    def seq(k,n,name):
        L=[Image.open(W+'an/%s%02d.png'%(k,i)).convert('RGB') for i in range(n)]
        o=[]
        sec='%.2f s'%(n/60)
        real=list(range(0,n,2)); real[-1]=n-1
        o+=[(0,f'{name}  ·  real speed, {sec}')]*18+[(i,f'{name}  ·  real speed, {sec}') for i in real]+[(n-1,f'{name}  ·  real speed, {sec}')]*30+[(i,f'{name}  ·  real speed, {sec}') for i in real[::-1]]
        s=f'{name}  ·  slowed down'
        o+=[(0,s)]*14+[(i,s) for i in range(n) for _ in range(3)]+[(n-1,s)]*40
        for i,t in o: P.stdin.write(cap(L[i],t).tobytes())
    seq('r',20,'RED DOT'); seq('s',26,'SCOPE 4x')
    P.stdin.close(); P.wait()
