"""drops 'x if 0 else y' leftovers"""
import ast,sys
f=sys.argv[1];s=open(f,encoding='utf8').read()
while True:
    L=s.split('\n');B=[l.encode() for l in L];off=[0]
    for b in B: off.append(off[-1]+len(b)+1)
    raw=s.encode();T=ast.parse(s);pos=lambda n:(off[n.lineno-1]+n.col_offset,off[n.end_lineno-1]+n.end_col_offset)
    H=[n for n in ast.walk(T) if isinstance(n,ast.IfExp) and isinstance(n.test,ast.Constant) and n.test.value==0]
    if not H: break
    n=H[0];a,b=pos(n);c,d=pos(n.orelse);raw=raw[:a]+raw[c:d]+raw[b:];s=raw.decode()
import re
s=re.sub(r', None(?=(, |\n|$|\s+#))','',s);s=re.sub(r'(?m)^(\s*)None, ',r'\1',s);s=re.sub(r'(?m)^\s*(None|b\.p\.wall|b\.p\.cl = None|b\.letters = None)\n','',s);s=s.replace('deck(12, ramp1), b.flight\n','deck(12, ramp1)\n')
ast.parse(s);open(f,'w',encoding='utf8',newline='\n').write(s)
