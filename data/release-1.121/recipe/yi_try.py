from signs import *
from build_r import compo,anchors
from view import page
o='trial-12/'
def yi(f,it,d,dc):
    k=Kit(f);cs=sorted(k.cs('̈'),key=lambda c:c[0][0][0]);bx=lambda c:(min(p[0] for s in c for p in s),max(p[0] for s in c for p in s));a,b=bx(cs[0]),bx(cs[1]);w=(b[0]+b[1]-a[0]-a[1])/2;m=(a[0]+b[1])/2
    for n,dd in(('uni0308.narrow',d),('uni0308.narrowcase',dc)):put(f,n,[sh(cs[0],(w-dd)/2),sh(cs[1],-(w-dd)/2)],0,None)
    g=f['glyf'];cm=f.getBestCmap()
    for u,src,mk in((0x407,cm[0xCF] if it else 'uni0407','uni0308.narrowcase'),(0x457,cm[0xEF] if it else 'uni0457','uni0308.narrow')):
        q=g[src].components;base,ma=q[0],q[1];compo(f,f'uni{u:04X}',[(base.glyphName,base.x,base.y),(mk,ma.x,ma.y)],f['hmtx'][src][0],u)
    return w
if __name__=='__main__':
    rows=[]
    for s in('Regular','Italic'):
        for d,dc,kn in((190,190,0),(150,140,46),(140,130,40),(130,128,33)):
            f=TTFont(o+f'raw-{s}.ttf');it=s=='Italic'
            if d<190:print(s,yi(f,it,d,dc))
            p=o+f'yi-{s[0]}{d}.ttf';f.save(p);K=f'<span style="letter-spacing:{kn/1000}em">ї</span>ї' if not it else 'її'
            rows.append((p,f'{K} Їжак їжа Україна Київ їх їм твої мої Її ЇЇ {K} зїв раїс нічиї ї ё',84,f'{s} {d}/{dc} kern {kn if not it else 0}'))
    page(rows,o+'yi2.png',1700)
