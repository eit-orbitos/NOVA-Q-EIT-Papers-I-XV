from sage.all import EllipticCurve,QQ,proof
import hashlib,json,subprocess
from pathlib import Path
proof.all(True)
raw=Path('cases.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='cb8a50e2a02b9d525157e1350206505b2978eac4667a3a1b04aca6449b783fee'
changes=[[(82,-278,[1,-1,1,1,-1,1,0])],[(64,88,[1,0,1,1,-1,-1,1])],[(121,197,[1,-1,-1,1,-1,-1,1])],[(154,-558,[1,-1,1,1,1,-1,1]),(168,-226,[1,1,-1,1,1,0,0])],[],[],[]]
for (key,N,a,pts),steps in zip(json.loads(raw),changes,strict=True):
 E=EllipticCurve(a)
 P=[E(QQ(x),QQ(y)) for x,y in pts]
 for x,y,c in steps:
  Q=E(x,y)
  assert 3*Q==sum(k*T for k,T in zip(c,P,strict=True))
  assert -3*Q!=sum(k*T for k,T in zip(c,P,strict=True))
  P[0]=Q
 W,I,R=E.saturation(P)
 assert I==1
 L=[3*P[0]]+P[1:]
 J=E.saturation(L,min_prime=3,max_prime=3)[1]
 assert J==3
 gp=f'E=ellinit({a});r=ellrank(E,0);print([r[1],r[2],r[3]]);'
 z=subprocess.run(['gp','-fq','-s','256M'],input=gp+chr(10),text=True,capture_output=True,check=True,timeout=180)
 assert not z.stderr and z.stdout.strip()
 print(N,len(steps),I,J,z.stdout.strip())
