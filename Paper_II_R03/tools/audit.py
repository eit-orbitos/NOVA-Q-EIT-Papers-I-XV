"""Paper II R03. Replay the two-cohort audit with Python 3.11+ and no network.
Run from anywhere with python3 -I -B tools/audit.py. The original source ZIPs
are never changed. --out DIRECTORY writes fresh tables to a new folder.
"""
from pathlib import Path
from decimal import Decimal as D, getcontext
from hashlib import sha256
from math import factorial
from fractions import Fraction as F
from collections import defaultdict,Counter
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import argparse, csv, io, json, stat, subprocess, sys
getcontext().prec=95
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'source'
PINS={
 '02_Paper_II_R02_A2_ND1.zip':'b88d96109033a0e248c2675bf83b6e6c144e695dbf039f5bd8bceb9ea388e24b',
 '02_MW_Atlas_V02_Certificates.zip':'9b3734ac9729a43783fb158ec034fbaaa0521372845dde4515241117eff7068e'}
def must(ok,message):
    if not ok: raise ValueError(message)
def guarded_unpack(zpath,folder):
    must(sha256(zpath.read_bytes()).hexdigest()==PINS[zpath.name],zpath.name)
    with ZipFile(zpath) as z:
        must(len(z.namelist())==len(set(z.namelist())) and z.testzip() is None,'zip integrity')
        for i in z.infolist():
            path=Path(i.filename)
            must(not path.is_absolute() and '..' not in path.parts and not stat.S_ISLNK(i.external_attr>>16),'unsafe member')
        z.extractall(folder)
def check_files(folder):
    listed=set()
    for line in (folder/'SHA256SUMS.txt').read_text().splitlines():
        h,name=line.split('  ',1)
        must(Path(name).name==name and name not in listed and sha256((folder/name).read_bytes()).hexdigest()==h,name)
        listed.add(name)
    must(listed=={p.name for p in folder.iterdir() if p.name!='SHA256SUMS.txt'},'manifest contents')
def table(p,n):
    with p.open(encoding='utf8',newline='') as f: rows=list(csv.DictReader(f))
    by={a['id']:a for a in rows}
    must(len(rows)==len(by)==n,p.name)
    return by
def csvdata(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode('utf8')
def inv(ctl):
    a,b,c,d,e=(int(ctl['a'+k]) for k in '12346')
    b2,b4,b6=a*a+4*b,2*d+a*c,c*c+4*e
    return b2*b2-24*b4,-b2**3+36*b2*b4-216*b6
def exact_power(x,k):
    """Is the positive integer x a kth power?"""
    lo,hi=0,x+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if mid**k<=x: lo=mid
        else: hi=mid
    return lo**k==x
def rational_power(q,k):
    return q>0 and exact_power(q.numerator,k) and exact_power(q.denominator,k)
def duplicates(ix):
    from itertools import combinations
    groups=defaultdict(list)
    for label,t in ix.items():groups[F(t['j'])].append(label)
    must(len({(int(t['c4']),int(t['c6'])) for t in ix.values()})==len(ix),'repeat invariant pair')
    logs=[]
    for j,labs in groups.items():
        for a,b in combinations(sorted(labs),2):
            a4,a6=map(int,(ix[a]['c4'],ix[a]['c6']))
            b4,b6=map(int,(ix[b]['c4'],ix[b]['c6']))
            if j==0:
                power,value=6,F(b6,a6)
                must(a4==b4==0,'j=0')
            elif j==1728:
                power,value=4,F(b4,a4)
                must(a6==b6==0,'j=1728')
            else:
                power,value=2,F(b6*a4,a6*b4)
                must(value**2==F(b4,a4) and value**3==F(b6,a6),'invariant ratios')
            same=rational_power(value,power)
            logs.append(dict(id_1=a,id_2=b,j=str(j),required_power=power,ratio=str(value),isomorphic_over_Q=int(same)))
    must(len(logs)==40 and len(groups)==23642 and not any(z['isomorphic_over_Q'] for z in logs),'Q-isomorphism duplicate')
    must(Counter(len(z) for z in groups.values())=={1:23629,2:12,8:1},'j groups')
    must(Counter(z['required_power'] for z in logs)=={2:11,4:1,6:28},'power classes')
    must(all(rational_power(F(5,7)**k,k) and not rational_power(F(5,7),k) and not rational_power(-F(5,7)**k,k) for k in (2,4,6)),'power controls')
    return logs
def audit(atlas):
    ix=table(atlas/'Atlas_V02_index.csv',23661)
    all_=table(atlas/'Atlas_V02_23661.csv',23661)
    old=table(atlas/'Atlas_V01_components.csv',9488)
    new=table(atlas/'Atlas_V02_14173.csv',14173)
    must(ix.keys()==all_.keys()==(old.keys()|new.keys()) and not old.keys()&new.keys(),'partition')
    cls=defaultdict(list)
    rows=[]
    for label,t in ix.items():
        s=all_[label]
        n,r,c4,c6=map(int,(t['N'],t['rank'],t['c4'],t['c6']))
        is_old=label in old
        must(0<n<1000000 and is_old==(n<500000) and is_old==(t['source']=='V01'),label)
        must((n,r)==(int(s['N']),int(s['rank_recorded'])) and r in [3,4],label)
        delta,rem=divmod(c4**3-c6**2,1728)
        must(delta and rem==0 and delta%n==0 and F(t['j'])==F(c4**3,delta),label)
        inside=abs(delta)<=10**13 and c4<=1440000000000
        a,b=D(s['ratio_analyticrank']),D(s['ratio_lfun'])
        if is_old:
            src=old[label]
            coef=[D(src['derivative_'+m])/factorial(r) for m in 'AB']
            d=''
        else:
            src=new[label]
            coef=[D(src['derivative'])/factorial(r),D(src['constant_fixed_order'])]
            d=int(src['d'])
            must(abs(D(src['ratio_before'])*d*d-a)<D('1e-30'),label+' index')
            must((t['source']=='R')==inside,label+' ordinal source')
        cls[t['class_key']].append((n,r,*coef))
        rows.append(dict(id=label,N=n,rank=r,class_key=t['class_key'],source=t['source'],delta=delta,
          within_cuts=int(inside),d=d,abs_A_minus_1=str(abs(a-1)),abs_B_minus_1=str(abs(b-1)),abs_A_minus_B=str(abs(a-b))))
    stats=[]
    for name,low,high in [('baseline',1,500000),('additions',500000,1000000),('combined',1,1000000)]:
        data=[x for x in rows if low<=x['N']<high]
        keep=[x for x in data if x['within_cuts']]
        drop=[x for x in data if not x['within_cuts']]
        ck=lambda S:{x['class_key'] for x in S}
        yes,no=ck(keep),ck(drop)
        must(yes|no==ck(data) and len(yes)+len(no)-len(yes&no)==len(ck(data)),name)
        gaps=[[],[]]
        multi=[cls[c] for c in ck(data) if len(cls[c])>1]
        for group in multi:
            must(len({entry[:2] for entry in group})==1,'within class rank and conductor')
            for j in (0,1):
                values=[row[2+j] for row in group]
                must(min(values)>0,'coefficient sign')
                gaps[j].append((max(values)-min(values))/min(values))
        stats.append(dict(cohort=name,models=len(data),rank3=sum(t['rank']==3 for t in data),rank4=sum(t['rank']==4 for t in data),
         classes=len(ck(data)),conductors=len(set(t['N'] for t in data)),min_N=min(t['N'] for t in data),max_N=max(t['N'] for t in data),
         inside_models=len(keep),outside_models=len(drop),inside_classes=len(yes),outside_classes=len(no),both_classes=len(yes&no),
         inside_only_classes=len(yes-no),outside_only_classes=len(no-yes),multi_model_classes=len(multi),
         max_class_spread_A=str(max(gaps[0])),max_class_spread_B=str(max(gaps[1])),
         **{k:str(max(D(x[k]) for x in data)) for k in ['abs_A_minus_1','abs_B_minus_1','abs_A_minus_B']}))
    must(all(int(x['c4'])<=1440000000000 for x in ix.values()),'c4 cutoff')
    must(all(x['rank']==3 for x in rows if not x['within_cuts']),'outside ranks')
    for item,expect in zip(stats,[(9488,8900,8561,8242,927,803,145),(14173,13149,13545,13058,628,471,380),(23661,22049,22106,21300,1555,1274,525)]):
        must(tuple(item[k] for k in ['models','classes','inside_models','inside_classes','outside_models','outside_classes','both_classes'])==expect,'cut counts')
    controls=[]
    for label,ctrl in table(SOURCE/'controls.csv',2).items():
        src,t=new[label],ix[label]
        must(inv(ctrl)==(int(t['c4']),int(t['c6'])) and t['N']==ctrl['LMFDB_label'].split('.')[0],label)
        must(all(src[k]==ctrl[k] for k in ['rank','torsion','tamagawa_product']),label)
        for live,arc in [('regulator','pari_det'),('real_period','omega_all'),('fourth_taylor_coefficient','leading')]:
            diff=abs(D(ctrl[live])-D(src[arc]))
            must(diff<D('1.30e-28'),label+' decimal comparison')
            controls.append(dict(id=label,label=ctrl['LMFDB_label'],field=live,external=ctrl[live],atlas=src[arc],absolute_gap=str(diff)))
    z=new['EI-501029-01']
    must(int(z['d'])==3 and abs(D(z['ratio_before'])-D(1)/9)<D('1e-28'),'d=3')
    must(int(new['EI-545723-01']['d'])==1,'d=1')
    must(abs(D(z['ratio'])*24-1)>22 and abs(D(z['ratio'])*9-1)>7 and abs(D(z['ratio_before'])-1)>D('.88'),'normalization controls')
    return {'same_j_pairs.csv':csvdata(duplicates(ix)), 'model_audit.csv':csvdata(rows),'coverage.csv':csvdata(stats),'control_checks.csv':csvdata(controls)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,help='write a fresh output set rather than comparing')
    opt=p.parse_args()
    if opt.out: opt.out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        for name,where in zip(PINS,['paper','evidence']):guarded_unpack(SOURCE/name,work/where)
        data=work/'evidence'
        for d in [work/'paper',data/'atlas',data/'witnesses']:check_files(d)
        print('PASS. Source ZIP hashes, members and three internal manifests.')
        tables=audit(data/'atlas')
        for folder,script,log in [('atlas','verify.py','atlas_check.txt'),('witnesses','verify.py','witness_check.txt'),('coordinates','generate.py','coordinate_check.txt')]:
            run=subprocess.run([sys.executable,'-I','-B',script],cwd=data/folder,check=True,capture_output=True)
            tables[log]=run.stdout.replace(b'\r\n',b'\n')
        for fname,blob in tables.items():
            if opt.out: (opt.out/fname).write_bytes(blob)
            else: must((ROOT/'results'/fname).read_bytes().replace(b'\r\n',b'\n')==blob,fname)
            print('PASS',fname)
        print('PASS. 23,661 selected models, 22,049 classes. No completeness claim for N >= 500,000.')
if __name__=='__main__':main()
