import sys
from space26 import *
from store import load,save
out,*parts=sys.argv[1:];Z={}
for p in parts:Z.update(load(p))
save(out,{K:Z[K] for K in('Regular','Italic')})
