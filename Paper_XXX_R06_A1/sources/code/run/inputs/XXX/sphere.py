"""Exact three-phase return for all labels and independent Arb rotation checks."""
import json, csv, hashlib, pathlib, itertools
from fractions import Fraction as F
from flint import arb, ctx
from collections import Counter
p=pathlib.Path("review/result/codes.csv")
rows=list(csv.DictReader(p.open()))
codes=sorted(int(r[n]) for r in rows for n in ['label_minus','label_plus'])
assert codes==list(range(19998))
D=32768
def encode(c):
    return (D*D-c*c,2*D*c,0,D*D+c*c)
def rot(v):
    x,y,z,d=v
    return z,x,y,d
def inv(v):
    x,y,z,d=v
    return y,z,x,d
def orth(x,y,z,d):
    return x*x+y*y+z*z==d*d
def decode(v):
    x,y,z,d=v
    assert z==0 and d>0 and x>0
    c=F(D*y,d+x)
    assert c.denominator==1 and c.numerator in range(19998)
    return c.numerator
points=set()
axis=Counter()
for c in codes:
    v=encode(c)
    assert orth(*v) and decode(v)==c
    for k in range(3):
        assert inv(rot(v))==v and rot(inv(v))==v
        x,y,z,d=v
        points.add((F(x,d),F(y,d),F(z,d)))
        axis[F(x+y+z,d)]+=1
        v=rot(v)
    assert v==encode(c)
assert len(points)==3*len(codes)
# A generic rotation around (1,1,1) using trigonometric balls, no permutation in evaluation.
def rodrigues(v,angle):
    cs=angle.cos()
    sn=angle.sin()/arb(3).sqrt()
    m=(1-cs)*sum(v)/3
    x,y,z=v
    return (x*cs+(z-y)*sn+m,y*cs+(x-z)*sn+m,z*cs+(y-x)*sn+m)
stats={}
for bits in [512,1024]:
    ctx.prec=bits
    theta=2*arb.pi()/3
    n=0
    for c in codes:
        v=encode(c)
        a=tuple(arb(j)/v[3] for j in v[:3])
        for sign,op in [(1,rot),(-1,inv)]:
            b=rodrigues(a,theta*sign)
            w=op(v)
            for t,k in zip(b,w[:3]):
                assert (t*w[3]-k).contains(0)
                assert t.rad()<arb(2)**(-bits+10)
            n+=1
    stats[str(bits)]=n
# An exact lower bound for consecutive chord distances, squared.
minimum=F(4*D*D,(D*D+19996**2)*(D*D+19997**2))
assert minimum>F(1,25000)**2
report={'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'labels':len(codes),
        'staged_points':len(points),'norm_values':1,'axis_values':len(axis),'largest_axis_class':max(axis.values()),
        'bidirectional_pairs':len(points),'arb_signed_rotations':stats,'min_squared_chord':[minimum.numerator,minimum.denominator],
        'D':D,'device_swap':[[a,b,b,a] for a,b in itertools.product(range(2),repeat=2)]}
pathlib.Path('data/sphere.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
# Feedback selected by the octant and the coordinate sum, constant on a permutation orbit.
def feedback(w):
    return rot if min(w[:3])>=0 and sum(w[:3])*4>=5*w[3] else inv
def action(w):
    return feedback(w)(w)
def reverse(w):
    return (inv if feedback(w)==rot else rot)(w)
count=Counter()
for w in points:
    d=1
    for entry in w: d*=entry.denominator
    t=tuple(int(v*d) for v in w)+(d,)
    count[feedback(t).__name__]+=1
    assert action(reverse(t))==t==reverse(action(t))
    assert action(action(action(t)))==t
v0=(1,0,0,1)
h=lambda v:rot(v) if v[0]>0 else inv(v)
assert h(v0)==h(inv(v0)) and v0!=inv(v0)
report['feedback_counts']=dict(sorted(count.items()))
report['feedback_merger']=[v0,inv(v0),h(v0)]
pathlib.Path('data/sphere.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['feedback_counts'])
