from relax2 import contours,write
FIX={'Regular':{
 'uni0446.ss11':[('*147,67 .147,53 .154,35 *166,30','*147,67 .147,58 .154,30 *167,30')],
 'uni0448.ss11':[('*147,67 .147,53 .154,35 *166,30','*147,67 .147,58 .154,30 *167,30'),('*355,67 .355,53 .362,35 *374,30','*355,67 .355,58 .362,30 *375,30')],
 'uni0422_uni0423':[('*669,720 .660,720 .655,713 *654,710 .657,699 *668,697','*669,720 .655,720 .656,699 *668,697')],
 'uni0422_uni04B0':[('.427,693 *408,695','.427,695 *408,695')],
 'uni0422_uni04AE':[('*408,695 .427,693','*408,695 .427,695')]},
 'Italic':{
 'T_uni0418':[('*817,526 .824,536 .830,540 *831,540 .832,539 *832,539 .833,536 .831,526 *828,513','*817,526 .824,536 .832,541 .833,536 .831,526 *828,513')],
 'A_uni041B':[('*774,688 .775,690 .773,692 *771,694','*774,688 .775,690 *775,692 .774,694 *771,694')],
 'T_uni04AE':[('*509,695 .527,693','*509,695 .527,695')],
 'T_uni04B0':[('.526,693 *510,693 *398,693 .379,693','.527,695 *509,695 *398,695 .379,695')]}}
def seq(t):return[(int(a),int(b),k=='*') for k,(a,b) in((w[0],w[1:].split(',')) for w in t.split())]
def swap(c,a,b):
    n=len(c);hits=[i for i in range(n) if all(tuple(c[(i+j)%n])==a[j] for j in range(len(a)))]
    if not hits:return None
    assert len(hits)==1;i=hits[0];c=c[i:]+c[:i];return b+c[len(a):]
def tidy(c):
    k=0;i=0
    while i<len(c):
        p,q=c[i-1],c[i]
        if len(c)>4 and p[:2]==q[:2] and (p[2] or q[2]):
            c.pop(i if not q[2] or p[2] else (i-1)%len(c));k+=1;i=max(0,i-1);continue
        i+=1
    return k
def polish(f,K,native):
    log=[]
    for n,L in FIX[K].items():
        CC=contours(f,n)
        for a,b in L:
            hit=0
            for i,c in enumerate(CC):
                r=swap(c,seq(a),seq(b))
                if r:CC[i]=r;hit+=1
            assert hit==1,(n,a,hit)
        write(f,n,CC);log.append(n)
    dup=0
    for n in f.getGlyphOrder():
        if n in native or f['glyf'][n].numberOfContours<1:continue
        CC=contours(f,n);k=sum(tidy(c) for c in CC)
        if k:write(f,n,CC);dup+=k;log.append(n)
    return sorted(set(log)),dup
