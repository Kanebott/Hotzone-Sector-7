import sys
from PIL import Image,ImageDraw
out,w,cols,*fs=sys.argv[1:];w,cols=int(w),int(cols)
I=[Image.open(f).convert('RGB') for f in fs];h=w*2//3
R=Image.new('RGB',(w*cols,h*((len(I)+cols-1)//cols)))
for i,m in enumerate(I):
    R.paste(m.resize((w,h)),(i%cols*w,i//cols*h));ImageDraw.Draw(R).text((i%cols*w+8,i//cols*h+6),fs[i].replace('\\','/').split('/')[-1][:-4],fill='white')
R.save(out,quality=88)
