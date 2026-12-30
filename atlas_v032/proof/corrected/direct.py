"""A direct height run on the final point lists, using R1's pinned Arb code."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json
from gram import ROOT,need,cases
need(hashlib.sha256((ROOT/'source_arb_heights.py').read_bytes()).hexdigest()=='0e57ef1cfd2a494630a247680aace6dfd40f72741a544dfd057ebc315d8cec0f','Arb code pin')
import source_arb_heights as a
a.ctx.prec=4096
a.STEPS=36
a.S=10**30
print('python-flint',a.flint.__version__,'FLINT',a.flint.__FLINT_VERSION__,'bits',a.ctx.prec,'steps',a.STEPS)
records=[]
for row,z in zip(cases,json.loads((ROOT/'gram.json').read_text()),strict=True):
    key,N,model,pts=row
    need(key==z['id'],'entry order')
    cert=dict(id=key,N=N,r=len(pts),scale=z['packed_scale'],entries=z['packed_lower_triangle'])
    tab=dict(id=key,N_reported=N,s=len(pts),D_lo=z['updated']['D'][0],D_hi=z['updated']['D'][1])
    proof=a.audit([key,N,model,z['points']],cert,tab)
    lo,hi=map(F,z['D_intersection'])
    need(lo<F(proof['det'][0],a.S)<=F(proof['det'][1],a.S)<hi,'independent D check')
    records.append(proof)
print('PASS',sum(r['height_evaluations'] for r in records),'evaluations,',sum(len(r['entries']) for r in records),'enclosures,',len(records),'determinants')
(ROOT/'direct.json').write_text(json.dumps(records,indent=2)+'\n')
