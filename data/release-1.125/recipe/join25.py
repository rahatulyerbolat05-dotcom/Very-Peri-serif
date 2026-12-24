import json,sys
from pathlib import Path
from store import load,save
out={}
for p in sys.argv[2:]:
    q=json.loads(Path(p).read_text());K=Path(p).stem.split('-')[1]
    out[K]=(q['shift'],{tuple(k.split(' ')):v for k,v in q['kern'].items()}) if 'kern' in q else load(p)[K]
save(sys.argv[1],out)
