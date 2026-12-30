import hashlib,json,subprocess,sys
from pathlib import Path
raw=Path('cases.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='cb8a50e2a02b9d525157e1350206505b2978eac4667a3a1b04aca6449b783fee'
mode=sys.argv[1]
if mode!='gp':
 from sage.all import EllipticCurve,QQ,proof
 from sage.version import version
 proof.all(True)
 print('sage',version,mode,proof.all())
else:
 print(subprocess.check_output(['gp','--version'],stderr=subprocess.STDOUT).decode().splitlines()[0].strip())
for j,(key,N,a,pts) in enumerate(json.loads(raw)):
 if mode=='gp':
  p=str(pts).replace(chr(39),'')
  code=f'E=ellinit({a});P={p};r=ellrank(E,0,P);print([{N},ellglobalred(E)[1],elltors(E)[1],sum(i=1,#P,ellisoncurve(E,P[i])),r[1],r[2],r[3],#r[4]]);'
  code+='W=ellsaturation(E,P,252);print([#W,round(sqrt(matdet(ellheightmatrix(E,P))/matdet(ellheightmatrix(E,W)))),round(matdet(ellheightmatrix(E,W))*10^8)]);'
  out=subprocess.run(['gp','-fq','-s','256M'],input=code+chr(10),text=True,capture_output=True,check=True,timeout=240)
  if out.stderr: print(out.stderr,file=sys.stderr)
  print(out.stdout.strip())
  assert len(out.stdout.strip().splitlines())==2
  continue
 E=EllipticCurve(a)
 P=[E(QQ(x),QQ(y)) for x,y in pts]
 assert E.conductor()==N
 if mode=='descent':
  print(N,len(P),E.torsion_order(),E.rank_bound(algorithm='mwrank'),E.selmer_rank(algorithm='mwrank'),E.rank_bound(algorithm='pari'),E.selmer_rank(algorithm='pari'))
 else:
  bound=int(mode)
  W,I,R=E.saturation(P,max_prime=bound)
  print(N,len(W),I,round(float(R)*10**8))
