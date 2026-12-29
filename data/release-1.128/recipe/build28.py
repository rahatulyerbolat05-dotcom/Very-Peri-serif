import os,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=Path(os.environ.get('VERY_PERI_REPO') or HERE.parents[2]);os.environ['VERY_PERI_REPO']=str(REPO);sys.path[:0]=[str(REPO/'data/release-1.127/recipe'),str(REPO/'tools')]
from build27 import GROUPS,NATIVE,PLACE,classed,groups,marks,matrix,maxCtxFont,ordered,outline,settle,TTFont
import hint27,text_rules
from store27 import pairs,read,rings
MASTERS=REPO/'data/release-1.127/masters';LAST=PLACE['Regular']['last']
def one(f,i):
    keep=text_rules.scripts;text_rules.scripts=lambda _:{'x':[i]}
    try:return text_rules.kerning(f,'x')
    finally:text_rules.scripts=keep
def make(glyphs,spacing,out=None):
    f=TTFont(MASTERS/'Regular.ttf');f.recalcTimestamp=False;f.ensureDecompiled();drawn=[n for n,d in glyphs.items() if 'rings' in d]
    for n,d in glyphs.items():outline(f,n,d['advance'],rings(d['rings']) if 'rings' in d else None,d.get('parts'))
    settle(f,list(glyphs));marks(f,spacing['anchors']);o=f.getGlyphOrder();L=f['GPOS'].table.LookupList.Lookup;A=one(f,LAST)+matrix(pairs(spacing['pairs']),o);L[LAST]=classed(A,o,L[LAST].LookupFlag,groups(A,GROUPS));ordered(f)
    f['OS/2'].recalcAvgCharWidth(f);f['OS/2'].usMaxContext=maxCtxFont(f)
    if out:hint27.hint(f,NATIVE/'InstrumentSerif-Regular.ttf','Regular',drawn);f.save(out)
    return f
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);f=make(read(HERE/'glyphs28.json'),read(HERE/'spacing28.json'),out/'Regular.ttf');shutil.copyfile(MASTERS/'Italic.ttf',out/'Italic.ttf');print('Regular знаков',len(f.getGlyphOrder()),'символов',len(f.getBestCmap()),'курсив прежний')
