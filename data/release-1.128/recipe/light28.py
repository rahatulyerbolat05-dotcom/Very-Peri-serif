import json,sys
from build28 import HERE,REPO,Path
from concurrent.futures import ProcessPoolExecutor
from light27 import HAIR,joined,part
if __name__=='__main__':
    path,out,k=Path(sys.argv[1])/'Regular.ttf',Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 4;Z=json.loads((REPO/'data/release-1.127/thin.json').read_text());P=Z['Regular']['points'];N=[n for n,d in json.loads((HERE/'glyphs28.json').read_text()).items() if 'rings' in d];soft={}
    with ProcessPoolExecutor(k) as ex:
        for r in ex.map(part,[(path,N[i::k]) for i in range(k)]):
            for n,(q,h) in r.items():
                P[n]=' '.join(f'{x},{y}' for x,y in q)
                if h!=HAIR:soft[n]=h
    was=Z['Regular']['moves'];J=Z['Regular']['moves']=joined(path,{n:([tuple(map(int,p.split(','))) for p in v.split(' ')],0) for n,v in P.items()});print('пересчитано',len(N),'мягче',soft,'составные подвинуты иначе',{n:J.get(n) for n in {*J,*was} if J.get(n)!=was.get(n)})
    out.write_text('{\n'+',\n'.join(f'"{K}":{{"moves":{json.dumps(z["moves"])},"points":{{\n'+',\n'.join(json.dumps(n)+':"'+v+'"' for n,v in z['points'].items())+'\n}}' for K,z in Z.items())+'\n}\n')
