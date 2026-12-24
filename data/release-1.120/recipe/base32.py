import pickle,sys
from fontTools.ttLib import TTFont
from hookfull import rel
from relax2 import contours,write,noses
def same(a,b):return len(a)==len(b) and all(tuple(p)==tuple(q) for p,q in zip(a,b))
def base(verbose=True):
    r=pickle.load(open('relax2.pkl','rb'));F={};info={}
    for k in r:
        f=TTFont(f'VeryPeriSerifT1130-{k}.ttf');o=rel('1.118',k);O=set(o.getGlyphOrder());ch={}
        for n,v in r[k].items():
            if n in O and o['glyf'][n].compile(o['glyf'])==f['glyf'][n].compile(f['glyf']):continue
            old=contours(f,n);new=[];m=0
            for a,b in zip(old,v):
                if noses(a) and not same(a,b) and (len(noses(b))<=len(noses(a)) if k=='Italic' or n=='uni04BA' else sum(z[2] for z in noses(b))+4<sum(z[2] for z in noses(a))):new.append(b);m+=1
                else:new.append(a)
            if m:write(f,n,new);ch[n]=m
        F[k]=f;info[k]=ch
    return F,info
def stat(f,names,joints,lim,d):return sum(1 for n in names for q in joints(f,n,lim) if q[0]>d)
if __name__=='__main__':
    from joints import joints
    F,I=base();up='АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ';cyr=up+up.lower();lat='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    for k,f in F.items():
        f.save(f'base32-{k}.ttf');b=TTFont(f'VeryPeriSerifT1130-{k}.ttf');cm=f.getBestCmap();rev={}
        for c,g in cm.items():rev.setdefault(g,chr(c))
        ch=[n for n in f.getGlyphOrder() if not f['glyf'][n].isComposite() and f['glyf'][n].numberOfContours>0]
        print(k,'glyphs changed',len(I[k]))
        for lim in(5,20):
            for d in(2.5,4):
                L=[cm[ord(x)] for x in lat];C=[cm[ord(x)] for x in cyr];print('  arms>=%d breaks>%.1f'%(lim,d),'all 1.119',stat(b,ch,joints,lim,d),'all now',stat(f,ch,joints,lim,d),'| per letter: latin %.2f, cyr 1.119 %.2f, cyr now %.2f'%(stat(f,L,joints,lim,d)/len(L),stat(b,C,joints,lim,d)/len(C),stat(f,C,joints,lim,d)/len(C)))
        o=rel('1.118',k);O=set(o.getGlyphOrder());nat=lambda n:n in O and o['glyf'][n].compile(o['glyf'])==f['glyf'][n].compile(f['glyf'])
        L=[(rev.get(n,n),round(q[0]),round(q[1]),round(q[2])) for n in ch if not nat(n) for c in contours(f,n) for q in noses(c)]
        print('  residual noses',len(L),L);print('  long-arm breaks >2.5:',[(rev.get(n,n),q) for n in I[k] for q in joints(f,n,20) if q[0]>2.5])
