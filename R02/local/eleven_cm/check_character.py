"""Check the explicit CM character via Artin symbols on a generating set."""
from math import gcd,isqrt
from itertools import product

f=3465
def require(b,s="character check"):
    if not b:raise ValueError(s)

def times(x,y,m):
    a,b=x
    c,d=y
    return ((a*c-b*d)%m,(a*d+b*c-b*d)%m)

def power(x,n,m):
    out=(1,0)
    while n:
        if n%2:out=times(out,x,m)
        x=times(x,x,m)
        n//=2
    return out

def norm(x):
    a,b=x
    return a*a-a*b+b*b

def residue(x,p):
    c=power(x,(p*p-1)//3,p)
    return [(1,0),(0,1),(p-1,p-1)].index(c)

def explicit(x):
    a,b=x
    require((a-1)%3==b%3==0 and gcd(norm(x),f)==1)
    t7=sum([1,w,w*w%7].index(pow(a+w*b,2,7)) for w in (2,4))
    t=(b//3-residue(x,5)-t7-residue(x,11))%3
    return times(x,power((0,1),t,11),11)

def frobenius(x):
    a,b=x
    r=norm(x)
    require(r>3 and gcd(r,f)==1 and all(r%p for p in range(2,isqrt(r)+1)))
    w=-a*pow(b,-1,r)%r
    require((w*w+w+1)%r==0 and r%3==1)
    index=[1,w,w*w%r].index(pow(f,(r-1)//3,r))
    return times(x,power((0,1),2*index,11),11),r,w,index

def main():
    subgroup={(1,0)}
    checked=[]
    candidates=sorted((norm((a,b)),a,b) for a in range(-29,32,3) for b in range(-30,31,3)
                        if gcd(norm((a,b)),f)==1 and b)
    for r,a,b in candidates:
        if r<4 or any(r%p==0 for p in range(2,isqrt(r)+1)):continue
        x=(a%f,b%f)
        if x in subgroup:continue
        theta,prime,w,index=frobenius((a,b))
        require(explicit(x)==theta)
        z=x
        k=1
        while z not in subgroup:
            z=times(z,x,f)
            k+=1
        checked.append((a,b,prime,w,index,theta,k))
        print("a,b,r,w,delta_exponent,theta,relative_order",*checked[-1])
        cosets=[]
        z=(1,0)
        for _ in range(k):
            cosets.append(z)
            z=times(z,x,f)
        old=len(subgroup)
        subgroup={times(t,z,f) for z in cosets for t in subgroup}
        require(len(subgroup)==old*k)
        if len(subgroup)==933120:break
    require(len(subgroup)==9*24*36*120)
    require(any(all(power(row[5],120//j,11)!=(1,0) for j in [2,3,5]) for row in checked))
    print("PASS. Ray representatives",len(subgroup),"and image order 120")
if __name__=="__main__":main()
