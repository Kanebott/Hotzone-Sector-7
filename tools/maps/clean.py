import ast,re,sys
f=sys.argv[1];s=open(f,encoding='utf8').read()
while True:
    raw=s.encode();L=raw.split(b'\n');off=[0]
    for l in L: off.append(off[-1]+len(l)+1)
    pos=lambda n:(off[n.lineno-1]+n.col_offset,off[n.end_lineno-1]+n.end_col_offset)
    H=[n for n in ast.walk(ast.parse(s)) if isinstance(n,ast.IfExp) and isinstance(n.test,ast.Constant) and not n.test.value]
    if not H: break
    n=H[0];a,b=pos(n);c,d=pos(n.orelse);s=(raw[:a]+raw[c:d]+raw[b:]).decode()
s=re.sub(r'(?m)^\s*(None(, )?)+\n','',s); s=re.sub(r'(?m)^    (h2|k) = None\n','',s); s=s.replace(', None\n','\n').replace(', None, ',', ') if f=='places_med.py' and 0 else s
ast.parse(s);open(f,'w',encoding='utf8',newline='\n').write(s)
