import json,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from thin27 import careful,parts,shape
HAIR=13.
def part(q):
    path,names=q;f=TTFont(path);out={}
    for n in names:P,h=careful(f,n,HAIR);out[n]=[[[int(x),int(y)] for x,y in P],h]
    return out
def joined(path,Z):
    b,f=TTFont(path),TTFont(path);G=f['glyf']
    for n,(P,_) in Z.items():G[n].coordinates=GlyphCoordinates([tuple(p) for p in P]);G[n].recalcBounds(G)
    s0,out=b.getGlyphSet(),{}
    for n in f.getGlyphOrder():
        if not G[n].isComposite():continue
        want=parts(shape(s0,n));c=G[n].components[-1];x,y=c.x,c.y
        if parts(shape(f.getGlyphSet(),n))==want:continue
        whole=shape(s0,n).area;loss=sum(shape(s0,q.glyphName).area for q in G[n].components)-whole
        for r,dx,dy in sorted((dx*dx+dy*dy,dx,dy) for dx in range(-14,15,2) for dy in range(-14,15,2)):
            c.x,c.y=x+dx,y+dy;z=shape(f.getGlyphSet(),n)
            if parts(z)==want and sum(shape(f.getGlyphSet(),q.glyphName).area for q in G[n].components)-z.area>=min(loss*.5,60):out[n]=[dx,dy];break
        else:raise ValueError(n)
        c.x,c.y=x+out[n][0],y+out[n][1]
    return out
if __name__=='__main__':
    masters,out=Path(sys.argv[1]),Path(sys.argv[2]);k=int(sys.argv[3]) if len(sys.argv)>3 else 4;text=[]
    for K in('Regular','Italic'):
        p=masters/f'{K}.ttf';f=TTFont(p);N=[n for n in f.getGlyphOrder() if f['glyf'][n].numberOfContours>0];Z={}
        with ProcessPoolExecutor(k) as ex:
            for r in ex.map(part,[(p,N[i::32]) for i in range(32)]):Z.update(r)
        Z={n:Z[n] for n in N};J=joined(p,Z);print(K,'знаков',len(N),'мягче',{n:h for n,(_,h) in Z.items() if h!=HAIR},'составные подвинуты',J,flush=True);text.append(f'"{K}":{{"moves":{json.dumps(J)},"points":{{\n'+',\n'.join(json.dumps(n)+':"'+' '.join(f'{x},{y}' for x,y in q)+'"' for n,(q,_) in Z.items())+'\n}}')
    out.write_text('{\n'+',\n'.join(text)+'\n}\n')
