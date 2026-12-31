import sys,ast
f=sys.argv[1];s=open(f,encoding='utf8').read()
for l in sys.stdin.read().split('\n@@\n'):
    if not l.strip(): continue
    a,b=l.split('\n=>\n');a=a.strip('\n');b=b.strip('\n')
    if s.count(a)!=1: print('NOT ONCE',s.count(a),a[:120]);continue
    s=s.replace(a,b)
ast.parse(s);open(f,'w',encoding='utf8',newline='\n').write(s)
