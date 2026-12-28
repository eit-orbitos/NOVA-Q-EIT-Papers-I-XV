"""Sample-only cross-check with mpmath. Uses ordinary high precision, not interval bounds.
python3 -B ordinate_sample.py PATH_TO_RUN > ordinate_sample.csv
No Lean, Arb, FLINT or R04 source imports. The 46 IDs are fixed by the R04 sample.
"""
from pathlib import Path
import sys,csv,mpmath as mp
if not __debug__: raise SystemExit('Assertions required')
data=Path(sys.argv[1])/'inputs'/'XXIII'/'data'
def read(index):
 d={}
 for line in (data/f'zeros{index}.tsv').read_text().splitlines():
    key,s=line.split('\t')
    assert s.startswith('[') and s.endswith(']') and int(key) not in d
    d[int(key)]=s[1:-1].split(' +/- ')
 return d
small=read(512)
sample=read(1024)
assert len(small)==10000 and len(sample)==46
assert set(sample)==set(range(250,10001,250))|{1,2,3,7,11,100}
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['n','mpmath','Z_left_190dps','Z_right_190dps','Z_left_225dps','Z_right_225dps','outcome'])
for i in sorted(sample):
 v=[]
 for digits in [190,225]:
    with mp.workdps(digits):
        midpoint,r=map(mp.mpf,small[i])
        assert r>0
        f=mp.siegelz(midpoint-r)
        g=mp.siegelz(midpoint+r)
        assert f*g<0
        v+=[mp.nstr(t,14) for t in (f,g)]
 assert v[:2]==v[2:]
 w.writerow([i,mp.__version__,*v,'SAMPLE_MATCH'])
 sys.stdout.flush()
