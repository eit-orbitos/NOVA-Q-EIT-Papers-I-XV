"""Changing the observation time, offset, gap locations and memory gain.
All input rows are used. No random samples. Run via replay.py from package root.
"""
from fractions import Fraction as Q
import csv, json, sys
from pathlib import Path
from itertools import pairwise
from collections import Counter
from flint import arb, ctx
if not __debug__:
    raise RuntimeError("Assertions required")
ctx.prec=240
root=Path(__file__).resolve().parents[1]
D=1<<45
P=64
F=10**60
B=1<<(P+2)
with (root/'inputs/XXIV/outputs/grid.csv').open() as f:
    old=sorted((int(r['gap_lower_num']),int(r['gap_upper_num'])) for r in csv.DictReader(f))
assert len(old)==9999 and all(y-x==20 for x,y in old)
steps=len(old)-1
span=old[-1][0]-old[0][0]
uniform=[(old[0][0]*steps+i*span,old[0][1]*steps+i*span) for i in range(steps+1)]
assert uniform[0][0]==old[0][0]*steps and uniform[-1][1]==old[-1][1]*steps

def floor_energy(a,d,t):
    # e^(-2tg) = (e^(-tg/16))^32. Alternating rational sums bound the base.
    x=a*t.numerator
    y=d*t.denominator*16
    assert 0<x<y
    num=den=power=1
    for k in range(1,49):
        power*=-x
        num=num*y*k+power
        den*=y*k
    up=(num*F+den-1)//den
    low=(num*y*49-power*x)*F//(den*y*49)
    assert 0<low<=up<F
    # Endpoints are nonnegative. Prove both floors without a float cast.
    scale=4*F**32
    u=(low**32*B)//scale
    v=(up**32*B)//scale
    assert u==v
    e=arb(1)/2+(-2*arb(x)*16/y).exp()/4
    q=(e*B).floor().unique_fmpz()
    assert q is not None and int(q)==B//2+u
    return int(q)

def measure(intervals,q,phase):
    shift=P+2-q
    bias=phase<<(shift-2)
    # Right endpoints are sorted. Keep all closed intervals covering this left end.
    right=[]
    start=split=adj=depth=0
    for lo,hi in intervals:
        left=(lo+bias)>>shift
        last=(hi+bias)>>shift
        assert left<=last
        split+=left<last
        if right:
            adj+=right[-1]>=left
            assert last>=right[-1]
        right.append(last)
        while right[start]<left:
            start+=1
        depth=max(depth,len(right)-start)
    return [adj,split,depth]

def experiment(name,t,grid,d,phases,out):
    rows=[(floor_energy(b,d,t),floor_energy(a,d,t)) for a,b in reversed(grid)]
    assert all(l<=u for l,u in rows) and all(x[1]<y[0] for x,y in pairwise(rows))
    for phase in phases:
        vals=[measure(rows,q,phase) for q in range(P+1)]
        first=next(q for q,v in enumerate(vals) if not v[0])
        safe=1+max(q for q,v in enumerate(vals) if v[0])
        out.append(dict(grid=name,t=str(t),offset=str(Q(phase,4)),first=first,
                        persistent_through_64=safe,at_first=vals[first],at_42=vals[42],scan=vals))
        if t==1 and phase==2 and name=='registered':
            prior=json.loads((root/'inputs/XXX/data/resolution.json').read_text())
            for q,r in enumerate(prior):
                assert vals[q][:2]==[r['ambiguous_neighbors'],r['split_intervals']]
            assert vals[41][2]==2 and vals[42][2]==1
        print(name,str(t),str(Q(phase,4)),first,safe,vals[first],vals[42],flush=True)
def gains():
    out=[]
    for beta in (Q(0),Q(1,20),Q(1,8),Q(1,6),Q(1,5),Q(1,4),Q(1,3),Q(1,2)):
        A,B=beta.numerator,beta.denominator
        den=B*9998*19997
        nums=[c*(B*9998-A*(c//2)) for c in range(19998)]
        gs=[b-a for a,b in pairwise(nums)]
        counts=[]
        for k in range(13,20):
            counts.append(len({((y<<(k+1))+den)//(2*den) for y in nums}))
        out.append(dict(beta=str(beta),min_step=str(Q(min(gs),den)),negative_steps=sum(g<0 for g in gs),
                        exact_count=len(set(nums)),counts_13_to_19=counts))
        if beta==Q(1,20):
            assert counts[:4]==[7783,15566,19998,19998]
    return out
if __name__=='__main__':
    runs=[]
    for t in [Q(1,16),Q(1,8),Q(1,4),Q(1,2),Q(1),Q(2),Q(4)]:
        experiment('registered',t,old,D,range(4) if t==1 else [2],runs)
    experiment('uniform',Q(1),uniform,D*steps,[2],runs)
    result=dict(times=runs,columns=['adjacent_overlaps','split_intervals','maximum_depth'],
                independent_endpoint_floors=8*2*len(old),arb_precision=ctx.prec,
                floor_bits=66,memory=gains(),q_range=[0,P])
    Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n')
