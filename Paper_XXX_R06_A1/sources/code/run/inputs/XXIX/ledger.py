"""Exact reconstruction by counts and by direct enumeration."""
from pathlib import Path
import os,sys,hashlib,itertools,math,json,csv
from fractions import Fraction as Q
from collections import Counter,defaultdict
if not __debug__: raise RuntimeError('Assertions are required')
os.chdir(Path(__file__).resolve().parent)
out=Path(sys.argv[1] if len(sys.argv)==2 else 'rerun')
out.mkdir(parents=True,exist_ok=True)
ledger=Path('inputs/ledger.json')
assert hashlib.sha256(ledger.read_bytes()).hexdigest()=='e22d509ab3d33ab7754523d86110672be807dbb9420d51a467a4690840e87483'
ref=json.loads(ledger.read_text())
accepted='ABZ'; proposals='ABZDOF'
vals=dict(A=(1,2,'PASS'),B=(-1,3,'PASS'),Z=(0,1,'PASS'),D=(1,0,'PASS'),O=(1,4,'OPEN'),F=(8,1,'FAIL'))
def move(s,sym):
    p,q,v=vals[sym]
    if q<=0 or v!='PASS':return s
    x=s+Q(p,q)
    return x/(1+abs(x))
def replay(word):
    s=Q(0)
    for sym in word:s=move(s,sym)
    return s
def pair_step(a,b,sym):
    p,q,v=vals[sym]
    if q<=0 or v!='PASS': return a,b
    num=a*q+p*b
    den=b*q+abs(num)
    g=math.gcd(num,den)
    return num//g,den//g
def grouped(words,alph):
    assert isinstance(words,Counter)
    res=Counter()
    for state,multiplicity in words.items():
        for token in alph:res[pair_step(*state,token)]+=multiplicity
    return res
raw={(0,1):1}
raw=Counter(raw)
acc=Counter(raw)
levels=[acc]
states=set()
observed=[]
for n in range(13):
    if n:
        raw=grouped(raw,proposals)
        acc=grouped(acc,accepted)
        levels.append(acc)
    assert sum(raw.values())==6**n and sum(acc.values())==3**n
    union=Counter()
    from_projection=Counter()
    for k,level in enumerate(levels):
        union.update(level)
        for state,count in level.items():
            from_projection[state]+=math.comb(n,k)*3**(n-k)*count
    assert from_projection==raw
    assert len(acc)==len(union)==len(raw)
    assert max(acc.values())==acc[(0,1)]
    assert all(abs(p)<q and math.gcd(p,q)==1 for p,q in raw)
    observed.append(dict(n=n,raw=6**n,accepted_exact=3**n,logs=sum(union.values()),states=len(raw),
                         exact_zero=acc[(0,1)],exact_max=max(acc.values()),union_zero=union[(0,1)],union_max=max(union.values()),
                         raw_zero=raw[(0,1)],raw_max=max(raw.values()),max_den=max(q for a,q in raw)))
    if n==5:
        dist=Counter()
        kept=set()
        tested=accepted_n=0
        for w in itertools.product(proposals,repeat=5):
            s=Q(0)
            h=''
            for v in w:
                s=move(s,v)
                if v in accepted:
                    accepted_n+=1
                    h+=v
                assert s==replay(h) and -1<s<1
                tested+=1
            dist[s.as_integer_ratio()]+=1
            kept.add(h)
        assert dist==raw
        checked=dict(words=sum(dist.values()),checks=tested,commits=accepted_n,states=len(raw),logs=len(kept))
        assert all(ref[k]==v for k,v in checked.items())
        names=defaultdict(list)
        for w in sorted(kept,key=lambda v:(len(v),v)):
            names[replay(w)].append(w or '-')
        with (out/'fibers.csv').open('w') as stream:
            ww=csv.writer(stream);ww.writerow(['state','history_count','proposal_count','histories'])
            for v in sorted(names):
                ww.writerow([str(v),len(names[v]),raw[v.as_integer_ratio()],' '.join(names[v])])
        assert len(names)==len(raw)
    if n<=9:
        by_word=Counter(replay(w).as_integer_ratio() for w in itertools.product(accepted,repeat=n))
        assert by_word==acc
with (out/'counts.csv').open('w') as stream:
    w=csv.DictWriter(stream,fieldnames=list(observed[0]))
    w.writeheader();w.writerows(observed)
print((out/'counts.csv').read_text())
print('d=5',checked)
print('zero logs',names[0])
# Gated update and continuation diagnostics for recorded prefixes
for u,v in [('AB','ZZ'),('AB','Z'),('Z',''),('AZB','ZAB')]:
    print(u,v,replay(u),replay(v))
for length in range(7):
    for w in itertools.product(accepted,repeat=length):
        assert replay(('A','B')+w)==replay(('Z','Z')+w)
result={'d5':checked,'direct_accepted_levels':10,'direct_accepted_words':sum(3**k for k in range(10)),
        'matching_ordered_suffixes':sum(3**k for k in range(7)), 'max_depth':12,
        'five_step_zero_fiber':names[0],'decision':'PASS_FINITE_LEDGER'}
(out/'counts.json').write_text(json.dumps(result,indent=2)+'\n')
