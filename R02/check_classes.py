"""Check the finite class counts in Paper XVII against the companion atlas."""
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
import csv
p=Path(__file__).resolve().parent.parent/'atlas'/'Atlas_V02_index.csv'
if sha256(p.read_bytes()).hexdigest()!='0adf3f002103d64f90795e174ef1065ef2ca17ba8b156fe0c3469a5a60f005de':
    raise ValueError('atlas index digest')
with p.open(encoding='ascii', newline='') as f:
    rows=list(csv.DictReader(f))
freq=Counter(r['class_key'] for r in rows)
ranks=Counter(r['rank'] for r in rows)
attrs=defaultdict(set)
for r in rows:
    attrs[r['class_key']].add((r['N'],r['rank'],r['p'],r['a_p']))
if len(freq)!=22049 or len(rows)!=23661 or any(len(s)!=1 for s in attrs.values()):
    raise ValueError('class labels')
if Counter(freq.values())!={1:20567,2:1416,3:2,4:64} or ranks!={'3':23640,'4':21}:
    raise ValueError('table mismatch')
print('Class sizes and frequencies',sorted(Counter(freq.values()).items()))
print('Recorded ranks',sorted(ranks.items()))
print('PASS. 23661 rows and 22049 recorded classes.')
