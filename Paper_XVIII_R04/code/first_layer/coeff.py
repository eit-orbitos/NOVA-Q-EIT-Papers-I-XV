import sys,json,math,time,os
from pathlib import Path
from cypari import pari
from array import array
import fcntl,time
from contextlib import ExitStack
locks=[open(str(Path(sys.argv[3]).resolve())+str(j)+".lock","a") for j in range(2)]
while True:
 for lock in locks:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
  except BlockingIOError:pass
 else:time.sleep(2);continue
 break
i=int(sys.argv[1]);row=json.load(open('data/models.json'))[i]
N=row['N'];M=math.ceil(3.82*math.sqrt(N));limit=int(sys.argv[2]);L=M*limit**2
pari.allocatemem(max(2**26,46*L),max(2**28,65*L),silent=True)
e=pari.ellinit(row['ainvs'])
assert [int(e[k]) for k in (9,10)]==[row['c4'],row['c6']]
assert int(pari.ellglobalred(e)[0])==N and int(pari.ellrootno(e))==(-1)**row['rank']
print(i,N,L,flush=True);t=time.time()
pari('E=ellinit('+str(row['ainvs'])+')');pari("v=ellan(E,%d)"%L)
print('ellan',i,time.time()-t,flush=True)
p=Path(sys.argv[3]);p.mkdir(exist_ok=True)
with (p/f'{i}.part').open('wb') as f:
 array('i',[0]).tofile(f)
 for k in range(1,L+1,20000):array('i',map(int,pari('v[%d..%d]'%(k,min(L,k+19999))))).tofile(f)
os.replace(p/f'{i}.part',p/f'{i}.bin')
print('done',i,time.time()-t,flush=True)
