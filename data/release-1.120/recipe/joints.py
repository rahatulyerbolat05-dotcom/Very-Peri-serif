import sys,io,math,zipfile
from pathlib import Path
R=str(Path(__file__).resolve().parents[3]);sys.path.insert(0,R+'/tools')
from fontTools.ttLib import TTFont
from polish_audit import contours,segments,tangent_out
def rel(v,k):
    with zipfile.ZipFile(f'{R}/dist/VeryPeriSerif-{v}.zip') as z:return TTFont(io.BytesIO(z.read(f'VeryPeriSerif-{v}/fonts/ttf/VeryPeriSerif-{k}.ttf')))
def joints(f,n,lim):
    r=[]
    for C in contours(f,n):
        S=segments(C)
        for i in range(len(S)):
            a,b=S[i-1],S[i];pa=(a[1],a[2]) if a[0]=='L' else (a[1],a[3]);pb=(b[1],b[2]) if b[0]=='L' else (b[1],b[3])
            la,lb=math.dist(*pa),math.dist(*pb);t,u=tangent_out(a,end=True),tangent_out(b,end=False)
            if not t or not u or min(la,lb)<lim:continue
            g=math.degrees(math.acos(max(-1,min(1,t[0]*u[0]+t[1]*u[1]))))
            if 1.5<g<26 and 'Q' in(a[0],b[0]):r.append((round(g,1),b[1],round(la),round(lb)))
    return r
if __name__=='__main__':
    up='АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';cyr=up+up.lower();lat='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    for k in('Regular','Italic'):
        n,o=rel('1.119',k),rel('1.118',k);c=n.getBestCmap()
        for lim in(5,20):
            print(k,'arms >=',lim,'mean per glyph: latin %.2f, 1.118 %.2f, 1.119 %.2f'%tuple(sum(len(joints(f,c[ord(x)],lim)) for x in s)/len(s) for f,s in((n,lat),(o,cyr),(n,cyr))))
        print('  1.119 cyr >4deg arms>=20',[(x,q) for x in cyr for q in joints(n,c[ord(x)],20) if q[0]>4])
        print('  1.118 cyr >4deg arms>=20',[(x,q) for x in cyr for q in joints(o,c[ord(x)],20) if q[0]>4])
        print('  latin     >4deg arms>=20',[(x,q) for x in lat for q in joints(n,c[ord(x)],20) if q[0]>4])
    n,o=rel('1.119','Italic'),rel('1.118','Italic')
    print('м 1.119',sorted(joints(n,'uni043C',5),reverse=True));print('м 1.118',sorted(joints(o,'uni043C',5),reverse=True))
