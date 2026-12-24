import math,sys
from fontTools.ttLib import TTFont
from scan import segs
from fix import emit,near
def unit(v):
    d=math.hypot(*v);return(v[0]/d,v[1]/d)
def seam(p,q,d1,d2,h):
    return[(p,(p[0]+d1[0]*h,p[1]+d1[1]*h),(q[0]-d2[0]*h,q[1]-d2[1]*h),q)]
def native(f,name,a,b,dx):
    c=segs(f,name)[0];i=next(i for i,s in enumerate(c) if near(s[0],a));c=c[i:]+c[:i];j=next(j for j,s in enumerate(c) if near(s[-1],b))
    return[tuple((x+dx,y) for x,y in s) for s in c[:j+1]]
P0=dict(foot=-16,lean=.045,mid=197.25,w1=64,dxu=33,top1=160,top2=440,tipl=440,tipr=440,tipm=60,bot=172,r250=312,round=False,wt=(26,28,30,31,30))
def build(f,**kw):
    p=dict(P0);p.update(kw);F=p['foot'];L=p['lean'];U=p['dxu']
    sr=lambda y:p['mid']+L*(y-250)
    sl=lambda y:sr(y)-p['w1']
    s2=lambda y:296+U+.2342*(y-96)
    o=native(f,'uni043B',(44,-9),(44,-9),F)
    foot_l=[s for s in o if s[0][0]<60+F+0 and s[0][1]<60 and s[-1][1]<=70][:0]
    c=segs(f,'uni043B')[0];i=next(i for i,s in enumerate(c) if near(s[0],(44,-9)));c=c[i:]+c[:i]
    fl=[];k=0
    while c[k][-1][1]<=68:fl.append(tuple((x+F,y) for x,y in c[k]));k+=1
    fr=[];k=len(c)-1
    while c[k][0][1]<=121:fr.insert(0,tuple((x+F,y) for x,y in c[k]));k-=1
    A=fl[-1][-1];B=fr[0][0]
    up=(L/math.hypot(L,1),1/math.hypot(L,1));dn=(-up[0],-up[1])
    a1=p.get('a1',(72,350));sa=p.get('sa',.318);t1=(p['top1'],516)
    out=list(fl)
    out.append((A,(A[0],A[1]+p.get('ha',58)),(a1[0]-sa*105,a1[1]-105),a1))
    out.append((a1,(a1[0]+sa*p.get('hb',95),a1[1]+p.get('hb',95)),(t1[0]-p.get('hc',38),516),t1))
    r=(sr(440),440);out.append((t1,(t1[0]+p.get('hd',26),516),(r[0]+L*p.get('he',38),r[1]+p.get('he',38)),r))
    n1=(sr(p['tipm']+6),p['tipm']+6);out.append((r,n1))
    q=p.get('q',(201,p['tipm']+4));sq=p.get('sq',.40);d2=unit((sq,1))
    out+=seam(n1,q,dn,d2,p.get('hn',9))
    b1=p.get('b1',(325.5,350));sb=p.get('sb',.445);h=(b1[1]-q[1])/3
    out.append((q,(q[0]+sq*h,q[1]+h),(b1[0]-sb*h,b1[1]-h),b1))
    t2=(p['top2'],510);hf=p.get('hf',92)
    out.append((b1,(b1[0]+sb*hf,b1[1]+hf),(t2[0]-p.get('hg',42),510),t2))
    u=native(f,'u',(453,497),(296,96),U)
    if p['round']:
        e=(453+U-.2338*30,467);out.append((t2,(t2[0]+p.get('hr',24),510),(e[0]+.2338*30,e[1]+30),e));u[0]=(e,u[0][-1])
    else:
        z=(442+U,510);out.append((t2,z));out.append((z,(456+U,510),u[0][0]))
    out+=u
    w=(s2(p['tipr']),p['tipr']);out.append((u[-1][-1],w))
    sg=p.get('sg',.47);g=p.get('g',(398,p['tipr']));up2=unit((.2342,1));dg=unit((-sg,-1))
    out+=seam(w,g,up2,dg,p.get('ht',9))
    v=p.get('v',(250,110));sv=p.get('sv',.44);h=(g[1]-v[1])/3
    out.append((g,(g[0]-sg*h,g[1]-h),(v[0]+sv*h,v[1]+h),v))
    bt=(p['bot'],-9);hv=p.get('hv',80)
    out.append((v,(v[0]-sv*hv,v[1]-hv),(bt[0]+p.get('hw',34),-9),bt))
    m=(sl(66),66);out.append((bt,(bt[0]-p.get('hx',24),-9),(m[0]-L*p.get('hy',38),m[1]-p.get('hy',38)),m))
    n=(sl(p['tipl']),p['tipl']);out.append((m,n))
    si=p.get('si',.325);e=p.get('e',(131,p['tipl']));out+=seam(n,e,up,unit((-si,-1)),p.get('ht',9))
    out.append((e,(e[0]-si*p.get('hi',110),e[1]-p.get('hi',110)),(B[0],B[1]+p.get('hj',60)),B))
    out+=fr
    return out
def shift(c,d):return[tuple((x+d,y) for x,y in s) for s in c]
def put(f,adv=541,dx=0,**kw):emit(f,'uni043C',[shift(build(f,**kw),dx)],adv+dx)
if __name__=='__main__':
    f=TTFont('VeryPeriSerifT1130-Italic.ttf');put(f);f.save('em-a.ttf')
    f=TTFont('VeryPeriSerifT1130-Italic.ttf');put(f,round=True);f.save('em-b.ttf')
