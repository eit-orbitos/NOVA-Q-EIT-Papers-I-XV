"""Mordell–Weil Atlas V0.3.1, 900B supplement. CPython 3.11+.
Run python3 atlas_v031.py Atlas_V03_Gram_250B.zip NEW_DIRECTORY
Source: M. Rubinstein, Waterloo, smallest-conductor tables (2026-12-29)
https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/records/rank_7.html
https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/records/rank_8.html
Rows 1–6 and 1 respectively. N and exact ranks are source-reported.
"""
import csv,hashlib,io,json,sys,types,zipfile
from pathlib import Path
from fractions import Fraction as Q
from math import isqrt
from collections import Counter

PIN='e44ecb1ced75674a4e5c49e6061921c871d43d19c2673f59e59976aba79368ad'
LIMIT=900_000_000_000
CASES=[["R7-382623908456",382623908456,[0,0,0,-10012,346900],[["-114","82"],["-111","301"],["-106","466"],["-102","554"],["-98","622"],["-62","854"],["-28","778"]]],
["R7-536670340706",536670340706,[1,0,1,-14733,694232],[["-137","450"],["-121","902"],["-109","1058"],["-77","1210"],["-65","1206"],["115","666"],["735","19306"]]],
["R7-814434447535",814434447535,[0,0,1,-36673,2704878],[["-219","482"],["-214","867"],["-204","1302"],["-44","2057"],["11","1517"],["171","1197"],["246","2927"]]],
["R7-858426129202",858426129202,[1,-1,0,-92656,10865908],[["-351","404"],["-349","951"],["-344","1566"],["-329","2543"],["-296","3654"],["-147","4688"],["-28424/81","329122/729"]]],
["R7-896913586322",896913586322,[1,-1,0,-18664,958204],[["-154","480"],["28","662"],["54","298"],["67","38"],["106","350"],["132","818"],["158","1312"]]],
["R7-898281620938",898281620938,[1,-1,0,-14569,719329],[["-37","1117"],["-24","1039"],["67","168"],["80","207"],["106","545"],["119","753"],["288","4367"]]],
["R8-249649566346838",249649566346838,[1,-1,0,-106384,13075804],[["-270","4832"],["-18","3880"],["45","2872"],["122","1318"],["143","807"],["158","360"],["217","308"],["220","422"]]]]

def require(ok,why):
    if not ok: raise ValueError(why)

def cert(a,points,delta):
    # Local square-class maps at a rational root of the reduced cubic.
    # X=4x, Y=8y+4a1*x+4a3, Y^2=X^3+b2 X^2+8 b4 X+16 b6.
    a1,a2,a3,a4,a6=a
    b=a1*a1+4*a2
    c=8*(2*a4+a1*a3)
    d=16*(a3*a3+4*a6)
    basis={}; witnesses=[]; odd=None
    for p in range(5,398,2):
        if delta%p==0 or any(p%i==0 for i in range(2,isqrt(p)+1)): continue
        roots=[t for t in range(p) if ((t+b)*t*t+c*t+d)%p==0]
        if not roots: odd=odd or p
        for t in roots:
            mask=0
            for i,(x,y) in enumerate(points):
                x=4*Q(x)
                if x.denominator%p==0: continue
                arg=(x.numerator*pow(x.denominator,-1,p)-t)%p
                if not arg: arg=(3*t*t+2*b*t+c)%p
                require(arg,'singular root')
                mask|=int(pow(arg,(p-1)//2,p)==p-1)<<i
            z=mask
            while z:
                j=z.bit_length()-1
                if j not in basis:
                    basis[j]=z
                    witnesses.append([p,t,mask])
                    break
                z^=basis[j]
        if odd and len(basis)==len(points): break
    require(odd and len(basis)==len(points),'no full mod-2 certificate')
    return dict(odd_order_prime=odd,characters=witnesses,mod2_rank=len(basis))

def compute(v,record):
    key,n,a,p=record
    s=len(p)
    delta=v.invariants(a)[0]
    require(n>0 and delta%n==0,'reported N fails necessary check')
    g=v.precise(record)
    g.update(cert(a,p,delta))
    t=v.solve(g['entries'],s,g['scale'])
    g.update(successive_lower=t['lo'],successive_upper=t['hi'],successive_scale=t['sc'])
    D=t['det']
    H=[Q(t[z][-1],t['sc']) for z in ('lo','hi')]
    def bounds(pair,k=1):
        return [v.bound(pair[0],k),v.bound(pair[1],k,True)]
    Vside,Hside=v.side(D,n**s),v.side(H,n)
    require('contact' not in (Vside,Hside) and D[1]<H[0]**s,'separation')
    row=[key,n,s,*bounds(D),*bounds(D,s),*bounds(H),*bounds([Q(n),Q(n)],20),
         Vside,Hside,'strict',Vside if Vside==Hside else 'split']
    return row,g

def main(base,dest):
    require(hashlib.sha256(base.read_bytes()).hexdigest()==PIN,'wrong base')
    with zipfile.ZipFile(base) as z:
        for line in z.read('SHA256SUMS').decode().splitlines():
            digest,name=line.split(None,1)
            require(hashlib.sha256(z.read(name)).hexdigest()==digest,name)
        v=types.ModuleType('atlas03')
        exec(compile(z.read('verify.py'),'verify.py','exec'),v.__dict__)
        old=z.read('points.jsonl')
        gram=z.read('Gram_23705_R01.csv')
    original=list(map(json.loads,old.splitlines()))
    table=list(csv.reader(io.StringIO(gram.decode())))
    require(len(original)==len(table)-1==23705,'base size')
    for (key,n,a,p),r in zip(original,table[1:],strict=True):
        require([key,str(n),str(len(p))]==r[:3] and 0<n<LIMIT,'base join')
    combined=original+CASES[:6]
    for j in (0,2):
        require(len({str(r[j]) for r in combined})==23711,'duplicate')
    require(all(0<r[1]<LIMIT and len(r[3])==7 for r in CASES[:6]),'scope')
    require(CASES[6][1]>=LIMIT and len(CASES[6][3])==8,'control')
    rows=[]; proofs=[]
    for rec in CASES:
        row,g=compute(v,rec)
        rows.append(row);proofs.append(g)
        print(row[0],g['mod2_rank'],*row[3:5],row[-1])
        try: cert(rec[2],rec[3][:-1]+rec[3][:1],v.invariants(rec[2])[0])
        except ValueError: pass
        else: raise ValueError('duplicate accepted')
    dest.mkdir()
    def line(r): return (json.dumps(r,separators=(',',':'))+'\n').encode()
    def sheet(name,records,initial=b''):
        buf=io.StringIO()
        csv.writer(buf,lineterminator='\n').writerows(records)
        (dest/name).write_bytes(initial+buf.getvalue().encode())
    require(old.endswith(b'\n') and gram.endswith(b'\n'),'line endings')
    (dest/'points_23711.jsonl').write_bytes(old+b''.join(map(line,CASES[:6])))
    sheet('Gram_23711.csv',rows[:6],gram)
    sheet('six_additions.csv',[table[0]]+rows[:6])
    sheet('outside_rank8.csv',[table[0],rows[6]])
    (dest/'six_certificates.jsonl').write_bytes(b''.join(map(line,proofs[:6])))
    (dest/'outside_rank8.json').write_bytes(line(dict(input=CASES[6],certificate=proofs[6])))
    print('Atlas',len(combined),dict(Counter(len(r[3]) for r in combined)),'duplicate controls rejected',len(rows))

if __name__=='__main__': main(Path(sys.argv[1]),Path(sys.argv[2]))
