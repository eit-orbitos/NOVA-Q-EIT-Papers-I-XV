"""Independent R02 arithmetic and finite-model stress audit.
Inputs are archived enclosures, NOT independently rederived heights or L-values.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import permutations
from zipfile import ZipFile
import json, csv, io, math
from flint import arb, acb, arb_mat, ctx
from experiments import P2, P1, sha, fbox, interval_det, bisect_overlap, rows
ROOT=Path(__file__).resolve().parents[1]
def mul(x,y):
    v=[a*b for a in x for b in y];return min(v),max(v)
def sub(x,y):return x[0]-y[1],x[1]-y[0]
def div(x,y):
    if y[0]<=0<=y[1]:raise ValueError("singular pivot")
    return mul(x,(1/y[1],1/y[0]))
def elim(entries):
    """Gaussian elimination over outward exact rational intervals."""
    m=[[fbox(x) for x in row] for row in entries]
    d=(F(1),F(1))
    for k in range(len(m)):
        p=m[k][k]
        if p[0]<=0:raise ValueError("nonpositive or uncertain pivot")
        d=mul(d,p)
        for i in range(k+1,len(m)):
            u=div(m[i][k],p)
            for j in range(k+1,len(m)):
                m[i][j]=sub(m[i][j],mul(u,m[k][j]))
    return d
def structure(c,t):
    e=c["gram"]["entries"];r=c["rank"];i=c["transition_index"]
    if c["id"]!=t["id"] or (r,c["N"],i)!=(int(t["rank"]),int(t["N"]),int(t["index"])):
        raise ValueError("row identity")
    if len(e)!=r or any(len(row)!=r for row in e):raise ValueError("shape")
    if any(fbox(e[a][b])!=fbox(e[b][a]) for a in range(r) for b in range(r)):
        raise ValueError("asymmetry")
    if any(fbox(x)[0]>fbox(x)[1] for row in e for x in row):raise ValueError("reversed interval")
    a1,a2,a3,a4,a6=json.loads(t["coefficients"])
    b2=a1*a1+4*a2;b4=a1*a3+2*a4;b6=a3*a3+4*a6
    b8=a1*a1*a6+4*a2*a6-a1*a3*a4+a2*a3*a3-a4*a4
    delta=-b2*b2*b8-8*b4**3-27*b6*b6+9*b2*b4*b6
    c4=b2*b2-24*b4;c6=-b2**3+36*b2*b4-216*b6
    if (c4,c6,delta)!=(c["c4"],c["c6"],c["Delta"]) or delta==0 or c4**3-c6**2!=1728*delta or F(c4**3,delta)!=F(c["j"]):
        raise ValueError("invariant")
    if (c4,c6,delta,F(c["j"]))!=(int(t["c4"]),int(t["c6"]),int(t["Delta"]),F(t["j"])):
        raise ValueError("consensus invariant")
    minors=[]
    for k in range(1,r+1):
        a=[row[:k] for row in e[:k]]
        l=interval_det(a);g=elim(a)
        if min(l[0],g[0])<=0 or not bisect_overlap(l,g):
            raise ValueError("minor")
        minors.append({"order":k,"leibniz":[str(v) for v in l],"elimination":[str(v) for v in g]})
    for x in (c["period"],c["reg_S"],c["reg_P"]):
        if fbox(x)[0]<=0:raise ValueError("denominator")
    if not bisect_overlap(interval_det(e),fbox(c["reg_S"])):
        raise ValueError("determinant")
    return minors
def main():
    assert sha(P1)=="4714383238341ed8ec59701965bd4a7a092f93296059e60bb2791fc45021bd95"
    assert sha(P2)=="dbb41ae5ab88d4c3e9a22006f8bb4b387713b905f41ccffe5a7fe77dfcaf609e"
    with ZipFile(P2) as z:
        cs=rows(z,"experiments/records/cert.jsonl")
        ts={t["id"]:t for t in csv.DictReader(io.StringIO(z.read("experiments/records/consensus.csv").decode()))}
    assert len(cs)==len(ts)==46 and len({c["id"] for c in cs})==46
    out=[];minor_count=0
    for c in cs:
        t=ts[c["id"]];e=c["gram"]["entries"];r=c["rank"];idx=c["transition_index"]
        mins=structure(c,t);minor_count+=len(mins)
        # Exact rational quotient enclosure using denominator intervals as supplied.
        qrat=div(mul(fbox(t["Arb"]),(F(int(t["t"])**2),)*2),
                 mul(mul(fbox(c["period"]),fbox(c["reg_S"])),(F(int(t["C"])),)*2))
        assert qrat[0]<=1<=qrat[1] and bisect_overlap(qrat,fbox(t["Q_enlarged"]))
        ps=[]
        for bits in (512,1024):
            ctx.prec=bits
            minors=[arb_mat([[arb(e[i][j]) for j in range(k)] for i in range(k)]).det() for k in range(1,r+1)]
            assert all(d>0 for d in minors)
            d=minors[-1];assert d.overlaps(arb(c["reg_S"])) and (d*idx**2).overlaps(arb(c["reg_P"]))
            q=arb(t["Arb"])*int(t["t"])**2/(arb(c["period"])*arb(c["reg_S"])*int(t["C"]))
            assert q.contains(1) and q.overlaps(arb(t["Q_enlarged"]))
            ps.append({"bits":bits,"minors":[str(d) for d in minors],"q":str(q)})
        out.append({"id":c["id"],"rank":r,"exact_minors":mins,"q_exact":[str(v) for v in qrat],"runs":ps})
    # Deliberate input corruption independent of transport hash.
    import copy
    attacks=[]
    for name,mutate in [
        ("changed_discriminant",lambda c:c.update(Delta=c["Delta"]+1)),
        ("asymmetric_gram",lambda c:c["gram"]["entries"][0].__setitem__(1,"0")),
        ("negative_diagonal",lambda c:c["gram"]["entries"][0].__setitem__(0,"-1")),
        ("zero_period",lambda c:c.update(period="0")),
        ("wrong_index",lambda c:c.update(transition_index=c["transition_index"]+1))]:
        c=copy.deepcopy(cs[0]);mutate(c)
        try:structure(c,ts[c["id"]])
        except ValueError:attacks.append(name)
        else:raise AssertionError(name)
    ctx.prec=512
    rh=[]
    for k in [*range(-6,0),*range(1,7)]:
        t=2*arb.pi()*k/arb(2).log();s=acb(1,t)
        f=1-((1-s)*arb(2).log()).exp();zz=s.zeta()
        assert f.contains(0) and (f*zz).contains(0) and not zz.contains(0)
        rh.append({"k":k,"factor":str(f),"zeta":str(zz)})
    ym=[]
    for n in (64,128):
        vals=[2-2*(arb.pi()*k/(n+1)).cos() for k in range(1,n+1)]
        assert vals[0]>0 and all(vals[i]>vals[i-1] for i in range(1,n))
        for v in vals:
            a,b=arb(1),2-v
            for i in range(2,n+1):a,b=b,(2-v)*b-a
            assert b.contains(0)
        ym.append({"n":n,"min":str(vals[0]),"gap":str(vals[1]-vals[0]),"eigenvalues":n})
    ns=[]
    for k in (1,3,9,16):
        prev=None
        for t in (0,1,2,4,8):
            E=(-arb(k*k*t)/4).exp()/4
            assert E>0 and (prev is None or prev>E) and E.overlaps((-arb(k*k*t)/8).exp()**2/4)
            ns.append({"k":k,"t":t,"energy":str(E)});prev=E
    result={"bsd":out,"minor_count":minor_count,"corruptions_rejected":attacks,
            "rh":rh,"ym":ym,"ns":ns}
    (ROOT/"logs").mkdir(exist_ok=True)
    (ROOT/"logs/numeric_r02.json").write_text(json.dumps(result,indent=2))
    print("BSD:",len(out),"rows, exact rational minors",minor_count,"each by two algorithms; 92 extra Arb precision-row runs")
    print("Exact quotient enclosures:",len(out),"; corrupted certificate inputs rejected:",len(attacks))
    print("RH:",len(rh),"; YM:",sum(x["eigenvalues"] for x in ym),"finite eigenvalue inclusions; NS:",len(ns))
if __name__=="__main__":main()
