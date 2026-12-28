"""Check the complete supplied set of good-prime traces by elementary counts."""
from pathlib import Path
import json, math
import sympy as sp
data=Path(__file__).resolve().parents[1]/'inputs/XXIII'
rows=json.loads((data/'inputs/marks.json').read_text())['models']
traces=json.loads((data/'data/traces.json').read_text())
good=[p for p in sp.primerange(5,1000) if 500938%p]
assert len(good)==164 and len(rows)==2
for row in rows:
    table=traces[row['id']]
    assert sorted(map(int,table))==good
    _,_,_,a,b=row['coefficients']
    for p in good:
        # The quadratic equation in y has discriminant (x+1)^2+4*rhs.
        squares={y*y%p for y in range(p)}
        n=1
        for x in range(p):
            r=((x+1)**2+4*(x**3+x*x+a*x+b))%p
            n+=1 if r==0 else 2*int(r in squares)
        assert p+1-n==table[str(p)]
assert len(traces)==2 and traces[rows[0]['id']]==traces[rows[1]['id']]
print('PASS: 328 point counts, 164 matching trace pairs')
