from d import *
def raw(F_,g):
    gl=F_.f['glyf'];G=gl[g];c,e,fl=G.getCoordinates(gl);o=[];s=0
    for k in e:o.append([(int(x),int(y),int(q)&1) for (x,y),q in zip(c[s:k+1],fl[s:k+1])]);s=k+1
    return o
def show(F_,g,f=lambda x,y:True):
    G=F_.f['glyf'][g]
    if G.isComposite():print(g,'составной',[(c.glyphName,c.x,c.y) for c in G.components]);return
    for i,r in enumerate(raw(F_,g)):
        print(g,'контур',i,'точек',len(r),' '.join(f'{j}:{x},{y}{"" if o else "·"}' for j,(x,y,o) in enumerate(r) if f(x,y)))
