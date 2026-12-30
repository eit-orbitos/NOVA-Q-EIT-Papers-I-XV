from sage.all import EllipticCurve,QQ,proof
from sage.version import version
import json,subprocess,sys,hashlib
from pathlib import Path
proof.all(True)
rows=json.loads(Path(sys.argv[1]).read_bytes())
for row,p in zip(rows,[(82,-278),(64,88),(121,197),(168,-226)]): row[3][0]=list(map(str,p))
raw=json.dumps(rows,separators=(',',':')).encode()
print(hashlib.sha256(raw).hexdigest())
print(version,proof.all(),subprocess.check_output(['gp','--version'],stderr=subprocess.STDOUT).decode().split('Version ')[1].split()[0])
for j,(key,N,a,pts) in enumerate(rows):
 E=EllipticCurve(a)
 P=[E(QQ(x),QQ(y)) for x,y in pts]
 r=7+(j==6)
 assert len(P)==r and E.conductor()==N and E.torsion_order()==1
 u=E.rank_bound(algorithm='mwrank')
 s=E.selmer_rank(algorithm='mwrank')
 W,I,_=E.saturation(P,max_prime=-1)
 assert len(W)==s==u==r and I==1
 h=E.regulator_of_points(P,precision=256)
 q=str(pts).replace(chr(39),'')
 code=f'E=ellinit({a});P={q};R=ellrank(E,0,P);T=ellrank(E,0);W=ellsaturation(E,P,252);print([ellglobalred(E)[1],elltors(E)[1],sum(i=1,#P,ellisoncurve(E,P[i])),R[1],R[2],T[1],T[2],#W,round(matdet(ellheightmatrix(E,P))*10^20),round(matdet(ellheightmatrix(E,W))*10^20)]);'
 z=subprocess.run(['gp','-fq','-s','256M'],input='default(realprecision,90);\n'+code+'\n',text=True,capture_output=True,check=True,timeout=300)
 if z.stderr: raise ValueError(z.stderr)
 g=json.loads(z.stdout)
 assert g[:8]==[N,1,r,r,r,r,r,r] and g[8]==g[9]==(h*10**20).round(),(N,g,h)
 print(N,u,s,I,*g[3:7],g[8])
assert len(rows)==7
print('PASS')