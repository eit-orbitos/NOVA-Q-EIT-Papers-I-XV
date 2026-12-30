"""Recheck the final tuples directly without relying on a previous verdict."""
import hashlib,json
from pathlib import Path
assert hashlib.sha256(Path('source_finite.py').read_bytes()).hexdigest()=='a385d8812d06df7b1f280b6fb926270637e3f687f7b7031b64452e51f72be7ed'
import source_finite as v
cases=json.loads(Path('../cases.json').read_bytes())
new=json.loads(Path('../corrected/gram.json').read_bytes())
out=[]
for (key,N,a,pts),entry in zip(cases,new,strict=True):
    assert entry['id']==key
    P=v.rational_points(a,entry['points'])
    w=v.fresh(v.coeff(a),P)
    assert w['nonzero_inputs']==2**len(pts)-1
    print(key,len(P),w['nonzero_inputs'],w['root_free'],'PASS')
    out.append(dict(id=key,dimension=len(P),witness=w))
Path('final_mod2.json').write_text(json.dumps(out,indent=2)+'\n')
