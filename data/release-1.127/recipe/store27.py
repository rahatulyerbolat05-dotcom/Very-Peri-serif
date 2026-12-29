import json
from pathlib import Path
def dots(R):return [' '.join(f'{x},{y}'+('' if o else '~') for x,y,o in r) for r in R]
def rings(L):return [[(*map(int,p.rstrip('~').split(',')),int(p[-1]!='~')) for p in r.split(' ')] for r in L]
def table(P):
    rows={}
    for (a,b),v in P.items():rows.setdefault(a,{}).setdefault(int(v),[]).append(b)
    same={}
    for a in sorted(rows):same.setdefault(json.dumps({str(v):' '.join(sorted(r)) for v,r in sorted(rows[a].items())},ensure_ascii=False,separators=(',',':')),[]).append(a)
    return {' '.join(g):json.loads(k) for k,g in same.items()}
def pairs(T):return {(a,b):int(v) for left,row in T.items() for a in left.split(' ') for v,right in row.items() for b in right.split(' ')}
def write(path,Z,deep=3):
    line=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
    def put(x,k):return '{\n'+',\n'.join(line(a)+':'+put(b,k-1) for a,b in x.items())+'\n}' if isinstance(x,dict) and x and k else line(x)
    Path(path).write_text(put(Z,deep)+'\n')
def read(path):return json.loads(Path(path).read_text())
