"""Paper XXXI R01 reproducible finite controls. Inputs read, never changed."""
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
from itertools import product, permutations
import hashlib, json, csv, io, math, sys, os
from functools import reduce
import numpy as np
import sympy as sp
from flint import arb, acb, arb_mat, ctx
import flint
from evidence_gate import test_gate
from hspace_v04 import demo,check_space,example
D=Path(__file__).resolve().parent
ROOT=D.parent
P1=Path(os.environ.get('PAPER_I_SUPPLEMENT','/mnt/data/Paper_I_R05_Supplement.zip'))
P2=Path(os.environ.get('PAPER_II_SUPPLEMENT','/mnt/data/Paper_II_R05_A1_Supplement.zip'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(z,n):return [json.loads(x) for x in z.read(n).decode().splitlines()]
def fbox(s):
    # Exact rational enclosure of the decimal interval as printed.
    s=s.strip().strip('[]')
    if '+/-' not in s:
        a=F(s);return a,a
    a,r=map(lambda x:F(x.strip()),s.split('+/-'));return a-r,a+r
def plus(a,b):return a[0]+b[0],a[1]+b[1]
def times(a,b):
    v=[x*y for x in a for y in b];return min(v),max(v)
def neg(a):return -a[1],-a[0]
def interval_det(entries):
    # Independent exact rational Leibniz interval evaluation.
    a=[[fbox(s) for s in row] for row in entries];n=len(a);out=(F(0),F(0))
    for p in permutations(range(n)):
        term=(F(1),F(1))
        for i,j in enumerate(p):term=times(term,a[i][j])
        if sum(p[i]>p[j] for i in range(n) for j in range(i+1,n))%2:term=neg(term)
        out=plus(out,term)
    return out
def bisect_overlap(a,b):return max(a[0],b[0])<=min(a[1],b[1])
def bsd():
    with ZipFile(P2) as z:
        cert=rows(z,'experiments/records/cert.jsonl')
        table={r['id']:r for r in csv.DictReader(io.StringIO(z.read('experiments/records/consensus.csv').decode()))}
    assert len(cert)==len(table)==46
    result=[]
    for c in cert:
        t=table[c['id']];entries=c['gram']['entries'];r=c['rank'];idx=c['transition_index']
        a1,a2,a3,a4,a6=json.loads(t['coefficients'])
        b2=a1*a1+4*a2;b4=a1*a3+2*a4;b6=a3*a3+4*a6
        c4=b2*b2-24*b4;c6=-b2**3+36*b2*b4-216*b6
        delta=(c4**3-c6**2)//1728
        assert (c4**3-c6**2)%1728==0 and delta!=0
        assert (c4,c6,delta)==(c['c4'],c['c6'],c['Delta'])
        assert F(c4**3,delta)==F(c['j'])
        exact=interval_det(entries)
        assert exact[0]>0 and bisect_overlap(exact,fbox(c['reg_S']))
        per=[]
        for bits in (128,256):
            ctx.prec=bits
            m=arb_mat([[arb(x) for x in row] for row in entries])
            det=m.det()
            assert det>0 and det.overlaps(arb(c['reg_S']))
            assert (det*idx**2).overlaps(arb(c['reg_P']))
            minors=[]
            for k in range(1,r+1):
                d=arb_mat([[arb(entries[i][j]) for j in range(k)] for i in range(k)]).det()
                assert d>0;minors.append(str(d))
            q=arb(t['Arb'])*int(t['t'])**2/(arb(c['period'])*arb(c['reg_S'])*int(t['C']))
            assert q.contains(1) and q.overlaps(arb(t['Q_enlarged']))
            per.append({"bits":bits,"det":str(det),"Q":str(q),"minors":minors})
        result.append({"id":c['id'],"rank":r,"N":c['N'],"index":idx,
                       "det_mid":float(det.mid()),"q_radius":float(q.rad()),
                       "exact_width":float(exact[1]-exact[0]),"runs":per})
    return result
def quantifiers():
    out=[]
    for n in range(1,5):
        allrow=(1<<n)-1; pointwise=uniform=separator=0
        for mask in range(1<<(n*n)):
            row=[(mask>>(i*n))&allrow for i in range(n)]
            p=all(bool(a) for a in row);u=bool(reduce(lambda a,b:a&b,row,allrow))
            assert not u or p
            pointwise+=p;uniform+=u;separator+=p and not u
        expected_p=(2**n-1)**n
        expected_u=sum((-1)**(k+1)*math.comb(n,k)*2**(n*(n-k)) for k in range(1,n+1))
        assert (pointwise,uniform)==(expected_p,expected_u)
        out.append(dict(n=n,total=2**(n*n),pointwise=pointwise,uniform=uniform,separators=separator))
    return out
def paper_i_panels():
    with ZipFile(P1) as z:
        a=json.loads(z.read('experiments/records/panels.json'))
    r=a['rows']; assert len(r)==64
    return {"rows":len(r),"singleton":sum(x['total1'] for x in r),
            "binary":sum(x['total2'] for x in r),
            "inequivalent":sum(x['key']=='D' for x in r),
            "one_element":sum(x['sep1']>0 for x in r),
            "H02_decisions":sum(x['panel']=='H02' and x['cert'] in ('D','E') for x in r)}
def rh():
    out=[]
    for bits in (128,256):
        ctx.prec=bits
        for k in (-3,-2,-1,1,2,3):
            t=2*arb.pi()*k/arb(2).log()
            s=acb(1,t);factor=1-((1-s)*arb(2).log()).exp()
            zz=s.zeta();v=factor*zz
            assert factor.contains(0) and v.contains(0) and not zz.contains(0)
            out.append({"bits":bits,"k":k,"t":str(t),"factor":str(factor),"zeta":str(zz),"eta":str(v)})
        # Separate zeta-at-two identity comparison, not a zero computation.
        a=arb(2).zeta();b=arb.pi()**2/6;assert a.overlaps(b)
    return out
def ym():
    out=[]
    for bits in (128,256):
        ctx.prec=bits
        for n in (2,4,8,16,32):
            vals=[2-2*(arb.pi()*k/(n+1)).cos() for k in range(1,n+1)]
            assert vals[0]>0 and all(vals[k]>vals[k-1] for k in range(1,n))
            # characteristic polynomial recurrence for each enclosed eigenvalue
            for v in vals:
                p,q=arb(1),2-v
                for _ in range(2,n+1):p,q=q,(2-v)*q-p
                assert q.contains(0)
            out.append(dict(bits=bits,n=n,min=str(vals[0]),gap=str(vals[1]-vals[0]),
                            min_mid=float(vals[0].mid()),gap_mid=float((vals[1]-vals[0]).mid())))
    return out
def ns():
    out=[]
    for bits in (128,256):
        ctx.prec=bits
        for k in (1,2,4,8):
            prev=None
            for t in range(5):
                E=(-arb(k*k*t)/4).exp()/4
                assert E>0 and (prev is None or prev>E)
                # independent expression as square of the amplitude
                amp=(-arb(k*k*t)/8).exp();assert E.overlaps(amp**2/4)
                out.append(dict(bits=bits,k=k,t=t,E=str(E),mid=float(E.mid())))
                prev=E
    return out
def topo_hodge():
    # Oriented 3-cycle, optional filled face; exact rational linear algebra.
    B=sp.Matrix([[-1,0,1],[1,-1,0],[0,1,-1]])
    v=sp.Matrix([1,1,1]);cases=[]
    for signs in product((-1,1),repeat=3):
        S=sp.diag(*signs);B1=B*S;cycle=S*v
        for filled in (False,True):
            B2=cycle if filled else sp.zeros(3,0)
            assert B1*B2==sp.zeros(3,B2.cols)
            L1=B1.T*B1+B2*B2.T
            b1=3-B1.rank()-B2.rank()
            null=3-L1.rank()
            assert null==b1==(0 if filled else 1)
            # Orthogonal projection onto harmonic 1-forms, exact.
            H=sp.zeros(3,3) if filled else cycle*cycle.T/3
            assert H*H==H and H.T==H and L1*H==sp.zeros(3,3)
            cases.append(dict(signs=list(signs),filled=filled,b1=b1,harmonic_dim=null))
    return cases
def witness():
    out=[]
    for bits in product((0,1),repeat=3):
        x,y,z=bits;acc=bool((x or y) and ((not y) or z))
        # separate literal-list evaluator
        cnf=((1,2),(-2,3))
        acc2=all(any(bool(bits[abs(l)-1])==(l>0) for l in clause) for clause in cnf)
        assert acc==acc2;out.append(dict(word=list(bits),accepted=acc,weight=sum(bits)))
    collisions=[(a['word'],b['word']) for a in out for b in out
                if a['weight']==b['weight'] and a['accepted']!=b['accepted']]
    assert collisions
    return {"table":out,"accepts":sum(x['accepted'] for x in out),
            "ordered_separating_pairs":len(collisions)}
def all_bytes():
    y=np.arange(256,dtype=np.uint32)[:,None];z=np.arange(256,dtype=np.uint32)[None,:]
    count=0
    for x in range(256):
        a=(x+y*y)&255;b=(y+z*z)&255;c=(z+a*a)&255
        zz=(c-a*a)&255;yy=(b-zz*zz)&255;xx=(a-yy*yy)&255
        assert np.all(xx==x) and np.all(yy==y) and np.all(zz==z)
        # reverse composition with all triples interpreted as encoded triples
        iz=(z-x*x)&255;iy=(y-iz*iz)&255;ix=(x-iy*iy)&255
        aa=(ix+iy*iy)&255;bb=(iy+iz*iz)&255;cc=(iz+aa*aa)&255
        assert np.all(aa==x) and np.all(bb==y) and np.all(cc==z)
        count+=256*256
    return count
def main():
    (ROOT/"logs").mkdir(parents=True,exist_ok=True)
    assert sha(P1)=="4714383238341ed8ec59701965bd4a7a092f93296059e60bb2791fc45021bd95"
    assert sha(P2)=="dbb41ae5ab88d4c3e9a22006f8bb4b387713b905f41ccffe5a7fe77dfcaf609e"
    d=demo();assert check_space(d['space'],d['space_trust'],d['archive_trust'])==example()
    data={"tools":{"python":sys.version.split()[0],"flint":flint.__FLINT_VERSION__,"python_flint":flint.__version__,"numpy":np.__version__,"sympy":sp.__version__},
          "source_sha":{"paper_I_supplement":sha(P1),"paper_II_supplement":sha(P2)},
          "bsd":bsd(),"quantifier":quantifiers(),"paper_I_panels":paper_i_panels(),
          "rh":rh(),"ym":ym(),"ns":ns(),"topo_hodge":topo_hodge(),"witness":witness(),
          "gate":test_gate(),"byte_triples_each_direction":all_bytes(),
          "hspace":{"frames":len(d['space']['frames']),"voxels":sum(len(f['packet']['voxels']) for f in d['space']['frames']),
                    "archive_root":d['archive_trust'],"space_root":d['space_trust']}}
    (ROOT/'logs/results.json').write_text(json.dumps(data,indent=2))
    for k in ("bsd","quantifier","rh","ym","ns","topo_hodge"):
        print(k,len(data[k]),"PASS")
    print("panel recount",data["paper_I_panels"])
    print("witness",data["witness"]["accepts"],"of 8")
    print("gate",data["gate"]["position_mutations"],"+",data["gate"]["structural_mutations"],"rejected")
    print("triples each direction",data["byte_triples_each_direction"])
    print("frames",data["hspace"])
if __name__=='__main__':main()
