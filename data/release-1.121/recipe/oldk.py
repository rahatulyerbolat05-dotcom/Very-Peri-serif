import sys
sys.path.insert(0,'trial-12')
from collide import *
import concurrent.futures as cf
CTX='кнпқ'
def forms(P,a,b):
    out={}
    for c in ('',)+(tuple('аокпнлтиуэьы') if b in CTX else ()):
        r,x=P.lay(a+b+c)
        if len(r)!=2+len(c):continue
        k=(r[0][0],r[1][0])
        if k not in out:out[k]=(r[0][1],r[1][1])
    return out
def need(A,C,R,hi=170):
    if A.distance(C)>=R:return 0
    lo_,h=0,hi
    if A.distance(translate(C,h,0))<R:return None
    for v in range(1,hi+1):
        if A.distance(translate(C,v,0))>=R:return v
GH='ГҒҐЃҤ';FLAT=('uni043F.ss11','uni0442.ss08','uni043B.ss11')
def rules(K):
    if K=='Regular':
        R=[(GH,'оесөаәэзяфлрптєѕҙҫӕљ',30,lambda n:n not in FLAT)]
        R+=[(UP+lo(UP)+NU+lo(NU)+'7','“‘',30,None),('„','АДЛӐӔЉ',20,None)]
        S=[({},None),({'ss01':True},None),({'ss11':True},None),({},'sr')]
    else:
        L=[c for c in lo(UP)+lo(NU) if c not in 'ёйъҡђћһіїўӓӑӗӝӟӣӥӧӯӱӳӵѓќѐ']
        R=[(GH,L,26,None),('Т',[c for c in L if c not in 'у'],28,lambda n:len(n)>1 or n=='T'),(UP+lo(UP)+NU+lo(NU)+'7','“‘',30,lambda n:len(n)>1 or n in('K','T')),('„','ДЛЉ',20,None)]
        S=[({},None),({'ss01':True},None),({},'sr'),({'ss03':True,'ss04':True,'ss05':True,'ss06':True},None),({'ss02':True,'ss10':True},None)]
    return R,S
def job(a):
    path,K,fe,la=a;P=Pairs(path,fe,lang=la);out={};log=[]
    for A,B,R,ok in rules(K)[0]:
        for a in A:
            for b in B:
                for (g,h),(x,y) in forms(P,a,b).items():
                    if ok and not(ok(h) and ok(g)):continue
                    v=need(x,y,R)
                    if v:out[g,h]=max(v,out.get((g,h),0));log.append((a+b,v,h))
                    elif v is None:log.append((a+b,None,h))
    return out,log
def run_old(path,K):
    res={};logs=[]
    with cf.ProcessPoolExecutor(4) as ex:
        for o,l in ex.map(job,[(path,K,fe,la) for fe,la in rules(K)[1]]):
            for k,v in o.items():res[k]=max(v,res.get(k,0))
            logs+=l
    return res,logs
def job2(a):
    path,fe,la=a;P=Pairs(path,fe,lang=la);out={}
    for a in UP+lo(UP)+NU+lo(NU):
        for b in CTX:
            q=P.gap(a+b)
            if not q:continue
            R=min(10,q[2])
            for k,(x,y) in forms(P,a,b).items():
                if x.distance(y)<R-.4:
                    v=need(x,y,R)
                    if v:out[k]=max(v,out.get(k,0))
    return out
def run_ctx(path):
    res={}
    with cf.ProcessPoolExecutor(4) as ex:
        for o in ex.map(job2,[(path,fe,la) for fe,la in(({},None),({'ss01':True},None),({'ss11':True},None),({},'sr'))]):
            for k,v in o.items():res[k]=max(v,res.get(k,0))
    return res
CASER={**{c:80 for c in '«»‹›'},'@':56,'¿':48,'¡':48}
def job3(a):
    path,caps=a;P=Pairs(path,{'case':True});out={}
    for a in caps:
        for m,R in CASER.items():
            for w in(a+m,m+a):
                r,x=P.lay(w)
                if len(r)!=2:continue
                v=need(r[0][1],r[1][1],R)
                if v:out[r[0][0],r[1][0]]=v
    return out
def run_case(path):
    C=UP+NU+'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÄÖÜ';res={}
    with cf.ProcessPoolExecutor(4) as ex:
        for o in ex.map(job3,[(path,C[i::4]) for i in range(4)]):res.update(o)
    return res
if __name__=='__main__':
    for K in sys.argv[1:]:
        r,l=run_old(f'raw-{K}.ttf',K);print(K,len(r),' '.join(f'{w}{v}' for w,v in sorted({(w,v) for w,v,h in l},key=lambda q:(q[1] is None,q[0]))[:400]))
