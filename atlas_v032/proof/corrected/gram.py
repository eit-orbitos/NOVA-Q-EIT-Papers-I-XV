"""Rational change of marked subgroup. Run python3 -B gram.py in this directory.
Dependency: Python >=3.11 and ../cases.json. No remote services or floating point.
"""
from pathlib import Path
from fractions import Fraction as F
from math import isqrt, prod
import hashlib, csv, json
ROOT = Path(__file__).resolve().parent
def need(b,why):
    if not b: raise ValueError(why)
def load(name,h):
    b=(ROOT/name).read_bytes()
    need(hashlib.sha256(b).hexdigest()==h, 'input digest '+name)
    return json.loads(b)
cases = load('../cases.json','cb8a50e2a02b9d525157e1350206505b2978eac4667a3a1b04aca6449b783fee')
source = load('source_arb_deeper.json','e426d5328e276f5764d3d57de1c68e887270a5054c3b4c80d0b3b1a6a1f1bf15')
# Each step replaces the first current point by Q, with 3Q = sum c_i P_i.
# These five relations are independently checked using the long Weierstrass law.
steps = {
  'R7-382623908456': [([82,-278],[1,-1,1,1,-1,1,0])],
  'R7-536670340706': [([64,88],[1,0,1,1,-1,-1,1])],
  'R7-814434447535': [([121,197],[1,-1,-1,1,-1,-1,1])],
  'R7-858426129202': [([154,-558],[1,-1,1,1,1,-1,1]),([168,-226],[1,1,-1,1,1,0,0])],
}
def linear(a,pts,c):
    a1,a2,a3,a4,a6=a
    def neg(P):
        if P is None:return None
        x,y=P
        return x,-y-a1*x-a3
    def add(P,Q):
        if P is None:return Q
        if Q is None:return P
        if neg(P)==Q:return None
        x,y=P
        u,v=Q
        if P==Q:
            m=(3*x*x+2*a2*x+a4-a1*y)/(2*y+a1*x+a3)
        else:
            m=(v-y)/(u-x)
        w=m*m+a1*m-a2-x-u
        return neg((w,y+m*(w-x)))
    s=None
    for r,k in zip(pts,c,strict=True):
        x,y=map(F,r)
        need(y*y+a1*x*y+a3*y==x**3+a2*x*x+a4*x+a6,'point off curve')
        for _ in range(abs(k)):
            s=add(s,(x,y) if k>=0 else neg((x,y)))
    return s

def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))
def transpose(A): return list(zip(*A,strict=True))
def mul(A,B):return [[dot(u,v) for v in transpose(B)] for u in A]
def congr(A,T):return mul(mul(transpose(T),A),T)
def eye(n,d=1):return [[d*int(i==j) for j in range(n)] for i in range(n)]
def ldl(A):
    n=len(A); D=[]; U=eye(n)
    for i in range(n):
        d=A[i][i]-sum(D[k]*U[k][i]**2 for k in range(i))
        need(d>0,'SPD')
        D.append(d)
        for j in range(i+1,n):
            U[i][j]=F(A[i][j]-sum(D[k]*U[k][i]*U[k][j] for k in range(i)),d)
    need(congr([[d*x for x in row] for row,d in zip(eye(n),D)],U)==A,'LDL identity')
    return D,U

def sweep(A,sc):
    n=len(A); D,U=ldl(A)
    budget=max(A[i][i] for i in range(n))
    z=[0]*n; candidates=[]
    def visit(i,spent):
        if i<0:
            if next((x for x in z if x),0)>0:
                score=dot(z,[dot(z,u) for u in A])
                need(spent==score and 0<score<=budget,'cost')
                candidates.append((score,tuple(z)))
            return
        shift=F(dot(U[i][i+1:],z[i+1:]))
        a,b=shift.as_integer_ratio()
        m=isqrt(((budget-spent)*b*b)//D[i])
        for k in range(-((m+a)//b),(m-a)//b+1):
            z[i]=k
            visit(i-1,spent+D[i]*(shift+k)**2)
    visit(n-1,F(0))
    need(len(set(candidates))==len(candidates),'enumeration duplicates')
    for j,v in enumerate(eye(n)):need((A[j][j],tuple(v)) in candidates,'missing coordinate')
    piv={}; costs=[]; witness=[]
    for cost,v in sorted(candidates):
        row=list(v)
        for j in range(n):
            if row[j]:
                if j not in piv:
                    piv[j]=row; costs.append(cost); witness.append(v); break
                w=piv[j]
                row=[a*w[j]-b*row[j] for a,b in zip(row,w)]
        if len(piv)==n: break
    need(len(costs)==n,'incomplete span')
    return F(prod(D),sc**n),dict(matrix=A,scale=sc,LDL_scaled_pivots=list(map(str,D)),budget=budget,
        antipodal_pairs=len(candidates),successive_numerators=costs,independent_vectors=witness)

def extract(z):
    n=z['rank_lower_bound']; sc=z['scale']; A=eye(n,0); W=eye(n,0)
    seen=set(); intervals=[]
    for e in z['entries']:
        i,j=e['i']-1,e['j']-1
        need(0<=j<=i<n and (i,j) not in seen,'indices')
        seen.add((i,j)); h=e['independent_enclosures']
        l=max(t[0] for t in h); u=min(t[1] for t in h)
        need(l<=u,'polarization overlap')
        A[i][j]=A[j][i]=l+u; W[i][j]=W[j][i]=u-l
        intervals.append((i,j,l,u))
    need(len(seen)==n*(n+1)//2,'coverage')
    rho=max(map(sum,W))
    ends=[[[v+sign*rho*(i==j) for j,v in enumerate(row)] for i,row in enumerate(A)] for sign in (-1,1)]
    return intervals,sc,rho,ends

def transform(box,T):
    result=[]
    for i in range(len(T)):
        for j in range(i+1):
            L=H=0
            for u,v,a,b in box:
                w=T[u][i]*T[v][j]+(u!=v)*T[v][i]*T[u][j]
                L+=min(a*w,b*w); H+=max(a*w,b*w)
            result.append([L,H])
    return result

def display(x,n=1,up=False):
    unit=10**14
    A=x.numerator*unit**n; B=x.denominator
    lo,hi=0,1
    while B*hi**n<=A:hi*=2
    while hi-lo>1:
        m=(lo+hi)//2
        if B*m**n>A:hi=m
        else:lo=m
    v=lo+int(up and B*lo**n!=A)
    return f'{v//unit}.{v%unit:014}'
def printed(bounds,k=1):return [display(v,k,i==1) for i,v in enumerate(bounds)]
def classify(n,N,ds,hs):
    need(0<ds[0]<=ds[1]<hs[0]**n<=hs[1]**n,'V < H')
    def side(pair,t):
        if pair[1]**20<t:return 'below'
        if pair[0]**20>t:return 'above'
        raise ValueError('cap overlap')
    s,t=side(ds,N**n),side(hs,N)
    return dict(D=printed(ds),V=printed(ds,n),H=printed(hs),cap=printed([F(N)]*2,20),
        V_vs_cap=s,H_vs_cap=t,classification=s if s==t else 'split',V_lt_H=True)

def check(row,z):
    key,N,a,raw=row; n=len(raw)
    need(key==z['id'] and n==z['rank_lower_bound'] and z['status']=='PASS','matching')
    points=list(raw); T=eye(n); d=1
    for Q,c in steps.get(key,[]):
        need(c[0]==1 and linear(a,points,c)==linear(a,[Q],[3]),'division')
        B=eye(n,3)
        for i,x in enumerate(c):B[i][0]=x
        T=mul(T,B); d*=3
        points[0]=list(map(str,Q))
    need(T[0][0]==1 and linear(a,raw,[u[0] for u in T])==linear(a,points,[d]+[0]*(n-1)),'composed division')
    inv=eye(n)
    for i in range(n):inv[i][0]=d if i==0 else -T[i][0]
    need(mul(T,inv)==mul(inv,T)==eye(n,d),'integral inverse')
    box,sc,rho,ends=extract(z)
    packed=transform(box,T)
    oldD=[]; newD=[]; oldH=[]; newH=[]; data={}
    for side,A in zip(['lower','upper'],ends):
        D0,E0=sweep(A,2*sc)
        G=congr(A,T)
        need(congr(G,inv)==[[v*d*d for v in row] for row in A],'reverse congruence')
        D1,E1=sweep(G,2*sc*d*d)
        need(D0==D1*d*d,'determinant rescaling')
        oldD.append(D0); newD.append(D1)
        oldH.append(F(E0['successive_numerators'][-1],E0['scale']))
        newH.append(F(E1['successive_numerators'][-1],E1['scale']))
        data[side]=E1
    need(all(l<=u for l,u in zip(data['lower']['successive_numerators'],data['upper']['successive_numerators'])),'threshold order')
    det0=[F(x,sc) for x in z['det']]
    det1=[x/(d*d) for x in det0]
    need(max(det1[0],newD[0])<=min(det1[1],newD[1]),'determinant enclosure overlap')
    # Retain the intersection of two rigorously enclosing determinant estimates.
    exact=[max(det1[0],newD[0]),min(det1[1],newD[1])]
    old=classify(n,N,oldD,oldH); new=classify(n,N,exact,newH)
    print(key,'index',d,'D',*new['D'],'V',*new['V'],'H',*new['H'],old['classification'],'->',new['classification'])
    return dict(id=key,N_reported=N,dimension=n,points=points,relations=steps.get(key,[]),
        enlargement_index=d,T_numerator=T,T_denominator=d,T_inverse=inv,
        packed_lower_triangle=packed,packed_scale=sc*d*d,original_rho=rho,
        original=old,updated=new,D_original_form_bounds=list(map(str,oldD)),
        D_updated_form_bounds=list(map(str,newD)),D_arb_original_divided_by_index_squared=list(map(str,det1)),
        D_intersection=list(map(str,exact)),**data)

if __name__=='__main__':
    result=[check(r,z) for r,z in zip(cases,source,strict=True)]
    (ROOT/'gram.json').write_text(json.dumps(result,indent=2)+'\n')
    with (ROOT/'thresholds.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        labels=['D','V','H','cap']
        writer.writerow(['id','scope','enlargement_index','original_class','updated_class']+[tag+'_'+e for tag in labels for e in ['lo','hi']])
        for r in result:
            writer.writerow([r['id'],'control' if r['dimension']==8 else 'addition',r['enlargement_index'],r['original']['classification'],r['updated']['classification']]+[e for k in labels for e in r['updated'][k]])
