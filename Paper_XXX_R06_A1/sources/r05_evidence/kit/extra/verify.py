"""Independent R05 witness import, exact arithmetic checks and kernel build.
Usage: python3 -B extra/verify.py. Requires CPython 3.12 and Lean 4.20.0.
"""
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
import subprocess,sys,tempfile,os,shutil,re,json,csv
if not __debug__:raise SystemExit('Use a Python interpreter with assertions enabled')
here=Path(__file__).resolve().parent
root=here.parent/'code'/'run'
def h(p):return sha256(p.read_bytes()).hexdigest()
def file(name,expected):
    p=root/name
    assert h(p)==expected, name
    return p
ref=file('results/spectral/refined.csv','22816cdbafdf9220c95d47238317746bf36cd52ae8b5084c338df905fd49cf71')
old=file('inputs/XXX/review/result/codes.csv','6678ab6593e38538cf2938a3e71ef29d521b903af7c008d9cab9cc013bf57d52')
proof=file('proofs/Certificate.lean','d87b7edbb078e8d6ae2d3f8c250639b5e409a7f28bc65acb91f065569840db02')
bins=file('proofs/Bins.lean','ae98384db31bcd54ff9abca3c31c18a6438e1103ee0caac4de5f025bba639c67')
def table(p):
    with p.open(encoding='ascii',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==9999 and sorted(int(r['index']) for r in rows)==list(range(1,10000))
    return {int(r['index']):r for r in rows}
src=table(ref)
original=table(old)
def read(n,q):
    # Single division by the cell width after adding half a cell.
    return (n+2**(56-q))//2**(57-q)
all_rows=[]
for i,r in src.items():
    n=int(r['low_floor57'])
    assert n==int(r['high_floor57'])
    z=read(n,42)
    assert z==int(r['bin42'])
    l,u=int(original[i]['low_42']),int(original[i]['high_42'])
    assert l<=z<=u
    all_rows.append((i,l,u))
all_rows.sort(key=lambda v:(v[1],v[2],v[0]))
literals=[tuple(map(int,t)) for t in re.findall(r'⟨(\d+), (\d+), (\d+)⟩',proof.read_text())]
assert all_rows==literals
assert all(a[2]<b[1] for a,b in zip(all_rows,all_rows[1:]))
print('R05 original triples and refined containment at q=42:',len(all_rows))
w=(here/'Witness.lean').read_text()
s=re.findall(r'def ([abcd]) : Sample := ⟨(\d+), (\d+), (\d+), (\d+)⟩',w)
assert [x[0] for x in s]==list('abcd')
def taylor(x,k):
    # Horner evaluation, independent of the positive/negative parts in Lean.
    a=Fraction(1)
    for j in range(k,0,-1): a=1-x*a/j
    return a
base=2**160
labels={}
for letter,idx,u,v,n in s:
    i,u,v,n=map(int,[idx,u,v,n])
    r=src[i]
    assert [-u,v,n]==[int(r[k]) for k in ['lambda1_num','lambda2_num','low_floor57']]
    delta=u+v
    assert delta>2
    low=Fraction(5*(delta-2),base)
    high=Fraction(5*(delta+2),base)
    assert 0<low<high<5
    l=(2+taylor(high,79))*2**55
    hbound=(2+taylor(low,80))*2**55
    assert n<l<hbound<n+1
    labels[i]=n
    print('R05 verified',letter,i,n,read(n,41),read(n,42))
assert list(labels)==[4150,6934,6863,7887]
def missing(i,j):return [q for q in range(42) if read(labels[i],q)!=read(labels[j],q)]
p1=missing(4150,6934)
p2=missing(6863,7887)
assert p1==[40] and p2==[39] and not set(p1).intersection(p2)
print('R05 exceptions for the two pairs:',p1,p2,'=> 42/42 lower precisions obstructed')
assert len({read(x,42) for x in labels.values()})==4
with tempfile.TemporaryDirectory() as fresh:
    tmp=Path(fresh)
    for f in [bins,proof,here/'Witness.lean',here/'Threshold.lean',root/'lean-toolchain']:
        shutil.copyfile(f,tmp/f.name)
    env=dict(os.environ,LEAN_PATH=str(tmp))
    def use(*args):
        return subprocess.run(['lean',*args],cwd=tmp,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    ver=use('--version').stdout.strip()
    print(ver,flush=True)
    assert 'version 4.20.0,' in ver and '77cfc4d1a4f6' in ver
    allout=''
    for name in ['Bins','Certificate','Witness','Threshold']:
        result=use('-DwarningAsError=true','-o',name+'.olean',name+'.lean')
        print(name+'.lean',result.returncode,flush=True)
        print(result.stdout,end='',flush=True)
        assert result.returncode==0 and not any(x in result.stdout for x in ('sorryAx','nativeDecide','declaration uses'))
        allout+=result.stdout
    assert "'Nova.R05.first42' depends on axioms: [propext, Quot.sound]" in allout
    # Changing the first certified floor by one must invalidate the lower bound.
    wrong=str(labels[4150]+1)
    assert w.count(str(labels[4150]))==1
    bad=w.split('theorem taylorB')[0].replace(str(labels[4150]),wrong)+'end Nova.R05\n'
    (tmp/'WrongFloor.lean').write_text(bad)
    negative=use('WrongFloor.lean')
    assert negative.returncode==1 and 'error:' in negative.stdout and 'decide' in negative.stdout,negative.stdout[:900]
    print('Expected rejection, first floor +1. Exit',negative.returncode)
    print(negative.stdout.splitlines()[0][:180])
print('PASS_SCOPED R05 integer comparisons, threshold implications and negative control')
