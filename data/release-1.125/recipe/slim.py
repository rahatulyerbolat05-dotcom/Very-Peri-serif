import json,sys,io
sys.path.insert(0,'.')
from fontTools.ttLib import TTFont
from fit25 import MAIN
from build25 import *
def groups(K):
    f=TTFont(f't25/{K}.ttf');c=f.getBestCmap();main={c[ord(x)] for x in MAIN};marks={n for u,n in c.items() if not chr(u).isalpha()};return main,marks
def plain(n,main,marks):return n in main or n.split('.')[0] in main or n in marks or n.split('.')[0] in marks or '_' in n and all(p in main or len(p)==1 for p in n.split('.')[0].split('_'))
def slim(K,P,cut,qr,qm):
    main,marks=groups(K);out={}
    for (a,b),v in P.items():
        m=plain(a,main,marks) and plain(b,main,marks)
        if not m and abs(v)<cut:continue
        q=qm if m else qr;w=int(round(v/q)*q)
        if w:out[a,b]=w
    return out
