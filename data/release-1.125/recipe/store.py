import json
from pathlib import Path
def load(path):
    out={}
    for K,q in json.loads(Path(path).read_text()).items():
        P={}
        for a,row in q['kern'].items():
            if isinstance(row,dict):
                for v,right in row.items():
                    for b in right.split(' '):P[a,b]=int(v)
            else:P[tuple(a.split(' '))]=row
        out[K]=(q['shift'],P)
    return out
def save(path,Z):
    out={}
    for K,(shift,P) in Z.items():
        rows={}
        for (a,b),v in sorted(P.items()):rows.setdefault(a,{}).setdefault(v,[]).append(b)
        out[K]={'shift':shift,'kern':{a:{str(v):' '.join(sorted(r)) for v,r in sorted(row.items())} for a,row in sorted(rows.items())}}
    line=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
    Path(path).write_text('{\n'+',\n'.join(f'"{K}":{{"shift":{line(q["shift"])},"kern":{{\n'+',\n'.join(f'"{a}":{line(r)}' for a,r in q['kern'].items())+'\n}}' for K,q in out.items())+'\n}\n')
