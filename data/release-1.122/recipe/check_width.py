import sys
from geo import *
def words(p,n=6000):
    out=[]
    for l in open(p,encoding='utf8'):
        q=l.split()
        if len(q)==2 and q[1].isdigit():out.append((q[0],int(q[1])))
        if len(out)>=n:break
    return out
def adv(w):return lambda t:sum(g[1] for g in w.run(t))
for x in sys.argv[1:]:
    name,p=x.split('=');L=words(p)
    for K in('Regular','Italic'):
        a,b=adv(old(K)),adv(new(K));r=[]
        for f in(lambda w:w,lambda w:w+',',lambda w:w.capitalize(),lambda w:w.capitalize()+',',lambda w:w.upper()):
            u=sum(a(f(w))*c for w,c in L);v=sum(b(f(w))*c for w,c in L);r.append(f'{(v/u-1)*100:+.3f}%')
        print(name,K,len(L),'слово / с запятой / с прописной / с прописной и запятой / прописными',r)
