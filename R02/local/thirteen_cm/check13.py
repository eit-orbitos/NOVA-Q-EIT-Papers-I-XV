"""Replay the two 13-character products via paired multiples and pointwise recurrences."""
from pathlib import Path
from subprocess import run,check_output
from math import isqrt
from tempfile import TemporaryDirectory
import json
cases=[
  (5796998707501,3194261967530,1947177504792,2551684620073,3906106452535,3369906907218,-2567564,-2207205,606617991739,2923639631535),
  (6679634581621,4294045506467,714656449993,1889185479662,89933564902,4604216342247,-2972969,-1261260,2161907020758,1090345736075)]
f=3465
def need(b):
    if not b:raise ValueError("integer check failed")
def ctable(l,a,b):
    if (a*a-a*b+b*b)%l==0:return -1
    if l==7:
        return sum(next(e for e in range(3) if pow(z,e,7)==(a+b*z)**2%7) for z in (2,4))%3
    x,y=1,0
    for _ in range((l*l-1)//3):
        x,y=(x*a-y*b)%l,(x*b+y*(a-b))%l
    return [(1,0),(0,1),(l-1,l-1)].index((x,y))
def verify(bin,t):
    q,w,x,y,u,v,a,b,goal,test=t
    need(q==a*a-a*b+b*b and (a-1)%(f*13)==b%(f*13)==0)
    need((a+b*w)%q==(w*w+w+1)%q==0 and (q-1)%2197==0)
    need(all(q%k for k in range(2,isqrt(q)+1)))
    need((y*y-x*x*x-16)%q==(v*v-u*u*u-16)%q==0)
    def seq(X,Y,n):
        A=[None,(X,Y)]
        for i in range(2,n+1):
            L,M=A[-1]
            if L==X and (Y+M)%q==0:
                need(i==n)
                return A
            h=(3*X*X*pow(2*Y,-1,q) if L==X else (M-Y)*pow(L-X,-1,q))%q
            R=(h*h-X-L)%q
            A.append((R,(h*(X-R)-Y)%q))
        raise ValueError("bad order")
    pts=seq(x,y,f)
    for l in (3,5,7,11):
        X,Y=pts[f//l]
        need((w*X%q,Y) not in pts[::f//l])
    need(seq(u,v,13)[3]==(w*u%q,v))
    request=[q,w,x,y,u,v]+[ctable(l,i,j) for l in (5,7,11) for i in range(l) for j in range(l)]
    rows=check_output([bin],input=" ".join(map(str,request)).encode()).splitlines()
    need(len(rows)==12)
    value=1
    for j,r in enumerate(rows,1):
        i,n,z=map(int,r.split())
        need(i==j and n==933120 and 0<z<q)
        roots=[a for a in range(1,2197) if a*j%13==1 and pow(a,12,2197)==1]
        need(len(roots)==1)
        value=value*pow(z,roots[0],q)%q
    powers=[pow(value,(q-1)//(13**j),q) for j in range(1,4)]
    need(value==goal and powers==[1,1,test] and pow(test,13,q)==1 and test!=1)
    return dict(q=q,split_generator=[a,b],product=value,reductions=powers,counts=[933120]*12,exact_order=13)
def main():
    n=1+sum(1 for x in range(13) for y in range(13) if (y*y-x**3-13860**2)%13==0)
    need(n==21)
    with TemporaryDirectory() as d:
        exe=Path(d)/"paired"
        run(["g++","-O3","-std=c++17",Path(__file__).with_name("paired13.cpp"),"-o",exe],check=True)
        print(json.dumps(dict(cardinality_at_13=n,cases=[verify(exe,t) for t in cases]),indent=2))
if __name__=="__main__":main()
