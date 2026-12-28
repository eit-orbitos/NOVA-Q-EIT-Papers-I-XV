"""Compare Lean output directly to an independent Fraction calculation."""
from fractions import Fraction
import csv, sys, hashlib
from pathlib import Path
p=Path(sys.argv[1])
rows=iter(csv.reader(p.read_text().splitlines()))
for k in range(13,17):
    distinct=set()
    for c in range(19998):
        i=c//2
        actual=tuple(map(int,next(rows)))
        expected=Fraction(c,19997)*(1-Fraction(i,9998)*Fraction(1,20))*(1<<k)
        q=int(expected+Fraction(1,2))
        assert (k,c,q)==actual
        distinct.add(q)
    assert len(distinct)==[7783,15566,19998,19998][k-13]
assert next(rows,None) is None
print("PASS: 79992 / 79992 Lean and Fraction readouts",hashlib.sha256(p.read_bytes()).hexdigest())
