"""Seven contributions to ONE finite reconstruction task. Run in XXX with assertions enabled."""
from pathlib import Path
import csv,json,hashlib
from collections import Counter
from flint import ctx,arb,arb_mat
if not __debug__:raise RuntimeError('Assertions required')
ctx.prec=1024
pins={}
def read(p):
    f=Path(p); pins[p]=hashlib.sha256(f.read_bytes()).hexdigest()
    return f.read_text()
def rows(s):return list(csv.DictReader(read(s).splitlines()))
P='../XXIII/data/'
pair=[r for r in rows(P+'cross.csv') if r['N']=='500938']
tr=json.loads(read(P+'traces.json'))
assert len(pair)==2 and tr[pair[0]['id']]==tr[pair[1]['id']]
assert [r['wall'] for r in pair]==['below/below','above/above']
ids=[r['id'] for r in pair]
z={}
for row in read(P+'zeros512.tsv').splitlines():
    i,x=row.split('\t');z[int(i)]=arb(x)
assert set(z)==set(range(1,10001))
grid=rows('../XXIV/outputs/grid.csv')
code={int(r['index']):r for r in rows('review/result/codes.csv')}
assert len(code)==len(grid)==9999
A=2**44;T=2*arb.pi()
R=[[0,10,3,0],[10,0,7,2],[3,7,0,8],[0,2,8,0]]
D=[0,85,135,210]
def determinant(u,x):
    return arb_mat([[(arb(D[j])/100-arb(u)/A) if j==k else x*R[j][k]/10 for k in range(4)] for j in range(4)]).det()
def quant(g):
    e=arb(1)/2+(-2*arb(g)/(2*A)).exp()/4
    return int((e*(1<<42)+arb(1)/2).floor().unique_fmpz())
# Paper XXVII's actual normalized pullback, in (dy dz,dz dx,dx dy) coordinates
lift=json.loads(read('../XXVII/evidence/lifts.json'))['rectangular'][0]
assert (lift['m'],lift['n'])==(1,1)
M=lift['restriction']
assert M==[[0,0,0,-1],[0,0,-1,0],[1,0,0,0]]
def restriction(w):return tuple(sum(a*b for a,b in zip(r,w)) for r in M)
def orbit(c):
    d=32768
    p=(d*d-c*c,2*d*c,0)
    w=d*d+c*c
    def next_state(t):
        x,y,z=t
        return (z,x,y) if min(t)>=0 and 4*sum(t)>=5*w else (y,z,x)
    q=next_state(next_state(next_state(p)))
    assert p==q and sum(v*v for v in q)==w*w
    num=d*q[1];den=w+q[0]
    assert num%den==0
    return num//den
table={}
decode={}
for i,row in enumerate(grid,1):
    assert int(row['n'])==i
    s=(z[i+1]-z[i])*(z[i]/T).log()/T
    assert s>0
    x=arb(3)/50/(1+s**6)
    c,d=[int(row[n]) for n in ('y0_num','y1_num')]
    assert -12*A<100*(c-1)<100*(c+1)<12*A and 73*A<100*(d-1)<100*(d+1)<97*A
    for k,u in enumerate([c,d]):
        assert (-1)**k*determinant(u-1,x)>0 and (-1)**k*determinant(u+1,x)<0
    a,b=5*(d-c-2),5*(d-c+2)
    assert (a,b)==tuple(int(row[v]) for v in ['gap_lower_num','gap_upper_num'])
    l,h=quant(b),quant(a)
    assert (l,h)==(int(code[i]['low_42']),int(code[i]['high_42']))
    for m in range(l,h+1):
        assert m not in decode
        decode[m]=i
    table[i]=(a,b,l,h)
def verify(key,fields):
    i,j=key
    role_id,idx,gap,obs,period,cycle,witness=fields
    a,b,l,h=table[i]
    if role_id!=ids[j] or idx!=(i,i+1) or gap!=(a,b):return False
    m,v=obs
    if v!=2*j-1 or not l<=m<=h or decode.get(m)!=i:return False
    if period!=(0,0,v) or restriction(cycle)!=period or cycle!=(v,0,0,0):return False
    c=2*(decode[m]-1)+(restriction(cycle)[2]+1)//2
    if witness!=c or not 0<=witness<19998:return False
    r=orbit(witness)
    return (r//2+1,r%2)==key
bad=Counter();allcodes=set();count=0
file=Path('data/common.csv')
with file.open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow('bsd_mark rh_left rh_right ym_lo ym_hi ns_bin ns_vertical top_xy divisor_1 witness recovered_index recovered_bit'.split())
    for i,(a,b,l,h) in table.items():
        for m in range(l,h+1):
            for j in (0,1):
                v=2*j-1;c=2*(i-1)+j
                fields=[ids[j],(i,i+1),(a,b),(m,v),(0,0,v),(v,0,0,0),c]
                assert verify((i,j),fields)
                allcodes.add(c);count+=1
                # Modify one field per role without changing the externally fixed request.
                for n,u in enumerate([ids[1-j],(i,i+2),(a-1,b),(h+1,v),(0,0,-v),(-v,0,0,0),c^1]):
                    alt=fields.copy();alt[n]=u
                    assert not verify((i,j),alt)
                    bad[n]+=1
                r=orbit(c)
                w.writerow([ids[j],i,i+1,a,b,m,v,v,v,c,r//2+1,r%2])
assert len(allcodes)==19998 and count==20338 and sum(bad.values())==7*count
out=dict(goal='recover (spacing index, marked curve bit) from each allowed observation after feedback',
    input_hashes=pins,roles=['BSD','RH','YM','NS','Poincare-side topology','Hodge','finite witness'],
    arb=1024,direct_determinants=4*len(table),labels=len(allcodes),observations=count,
    negative_controls_per_role=dict(bad),denied=sum(bad.values()),csv_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
    scope='finite channel. All seven domains contribute typed checks. No proof of equivalence of problem statements.')
Path('data/common.json').write_text(json.dumps(out,indent=2)+'\n')
print(count,len(allcodes),sum(bad.values()))
