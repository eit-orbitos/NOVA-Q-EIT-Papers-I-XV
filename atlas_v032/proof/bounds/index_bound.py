"""Rigorous all-prime index bound for seven specified marked subgroups, CPython 3.11+.
See PROOF.md. Requires an independently certified saturation at 2,
R1 determinant bounds, and the exact index-3 extension data in ../odd/.
No curve library, floating-point arithmetic or external data service.
"""
from fractions import Fraction as Q
from math import gcd, lcm, isqrt, prod
from pathlib import Path
from hashlib import sha256
import csv, json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

def need(b,why):
    if not b: raise ArithmeticError(why)

def prime(p):
    return p>=2 and not any(p%d==0 for d in range(2,isqrt(p)+1))

def bezout(F,G):
    # A maps pairs of binary cubics multiplying F,G to a binary septic.
    A=[[f[i-j] if 0<=i-j<=4 else 0 for f in (F,G) for j in range(4)] for i in range(8)]
    M=[[Q(t) for t in row+[int(i==0),int(i==7)]] for i,row in enumerate(A)]
    for i in range(8):
        j=next(j for j in range(i,8) if M[j][i])
        M[i],M[j]=M[j],M[i]
        M[i]=[t/M[i][i] for t in M[i]]
        for k in range(8):
            if i!=k:
                M[k]=[a-M[k][i]*b for a,b in zip(M[k],M[i])]
    R=lcm(*(row[j].denominator for row in M for j in (8,9)))
    v=[[int(row[j]*R) for row in M] for j in (8,9)]
    for vec,i in zip(v,(0,7)):
        need([sum(x*y for x,y in zip(r,vec)) for r in A]==[R*int(k==i) for k in range(8)],'Bezout')
    return R,v

def bound_real(F,G,k):
    # If this returns, max(abs(F),abs(G)) >= 2^(-k) on [-1,1].
    # Every interval is [a/b, c/b]. Homogeneous integer Horner bounds.
    def enough(h,a,c,b):
        l=u=h[-1]
        power=1
        for coeff in h[-2::-1]:
            power*=b
            values=[l*a,l*c,u*a,u*c]
            l,u=min(values)+coeff*power,max(values)+coeff*power
        return max(l,-u)*(1<<k)>=power
    cover=[]
    def check(a,c,b):
        if enough(F,a,c,b): cover.append([a,c,b,'F'])
        elif enough(G,a,c,b): cover.append([a,c,b,'G'])
        else:
            need(b<2**40,'subdivision')
            check(2*a,a+c,2*b)
            check(a+c,2*c,2*b)
    check(-1,1,1)
    need(sum(Q(c-a,b) for a,c,b,_ in cover)==2,'cover')
    return cover

def curve(inp,claim,odd,k,exceptional):
    key,N,(a1,a2,a3,a4,a6),pts=inp
    r=len(pts)
    need(key==claim['model']==odd['id'] and r==int(claim['rank_at_least'])==odd['dimension'],'binding')
    need(claim['two_saturation_free_quotient']=='PASS' and claim['independence']=='PASS','R1 prerequisite')
    B,C,D=a1*a1+4*a2,a1*a3+2*a4,a3*a3+4*a6
    E=(B*D-C*C)//4
    need(4*E==B*D-C*C,'b8')
    delta=-B*B*E-8*C**3-27*D**2+9*B*C*D
    need(delta and 16*delta==4*B*B*C*C-128*C**3-4*B**3*D-432*D**2+144*B*C*D,'disc')
    F=[-E,-2*D,-C,0,1]
    G=[D,2*C,B,4,0]
    R,vec=bezout(F,G)
    # exceptional lists precisely the odd prime factors removed from R.
    for p in exceptional:
        need(p%2 and prime(p) and delta%p==0 and delta%(p*p)!=0,'simple prime')
    need(len(set(exceptional))==len(exceptional) and R%prod(exceptional)==0,'cancellation')
    gmax=R//prod(exceptional)
    covers=[bound_real(F,G,k),bound_real(F[::-1],G[::-1],k)]
    K=gmax*(1<<k)
    # Desired universal lower bound is log(T), strictly larger than m.
    T,m=(6,Q(7,4)) if r==7 else (16,Q(11,4))
    log2_lower=Q(2,3)+Q(2,81)
    log3_lower=1+Q(1,12)
    need((log2_lower+log3_lower if T==6 else 4*log2_lower)>m,'log bound')
    H=0
    while (H+1)**3<=T**3*K:H+=1
    small=[]
    pairs=0
    for z in range(1,H+1):
        for x in range(-H,H+1):
            if gcd(x,z)!=1: continue
            pairs+=1
            test=(((4*x+B*z)*x+2*C*z*z)*x+D*z**3)*z
            if test<0 or isqrt(test)**2!=test: continue
            X,Z=x,z
            for step in range(1,8):
                U=X**4-C*X*X*Z*Z-2*D*X*Z**3-E*Z**4
                V=(((4*X+B*Z)*X+2*C*Z*Z)*X+D*Z**3)*Z
                g=gcd(U,V)
                need(g>0 and gmax%g==0 and V!=0,'cancellation or torsion')
                X,Z=U//g,V//g
                M=max(abs(X),abs(Z))
                if M**3>K*T**(3*4**step):
                    small.append([x,z,step,M])
                    break
            else: raise ArithmeticError(f'height unresolved for {key} {x}/{z}')
    # H* is the subgroup after exactly the recorded 3-enlargements.
    extension=odd['exact_three_primary_index_in_saturation']
    need(extension in (1,3,9),'extension')
    det=Q(claim['D_upper_outward'])/extension**2
    volume=Q(16*3**3,105) if r==7 else Q(3**4,24)
    square=4**r*det/(volume**2*m**r)
    limit=isqrt(square.numerator//square.denominator)
    need(square<(limit+1)**2,'index arithmetic')
    required=[p for p in range(3,limit+1,2) if prime(p)]
    tested=dict(odd['enlarged_dimensions'] if extension>1 else odd['original_dimensions'])
    need(all(tested.get(p)==r for p in required),'odd finite certificate gaps')
    print(key,'height > log',T,'cutoff',H,'affine x',len(small),'max step',max(z[2] for z in small),
          'enlargement',extension,'remaining index <=',limit,'odd primes needed',len(required),'covered')
    return dict(id=key,discriminant=delta,F=F,G=G,R=R,bezout_Z7_X7=vec,
                omitted_simple_odd_primes=exceptional,gcd_divisor=gmax,real_k=k,
                real_chart_cover_sizes=[len(c) for c in covers],K=K,
                target_inside_log=T,height_lower=str(m),naive_cutoff=H,primitive_pairs_tested=pairs,
                small_x_step_height=small,extension=extension,determinant_upper=str(det),
                unit_ball_volume_lower=str(volume),remaining_index_squared_upper=str(square),
                remaining_index_at_most=limit,required_odd_primes=required,
                remaining_index_in_primitive_closure=1,
                original_index_in_primitive_closure=extension,
                dependence='Uses the R1 height determinants and 2-saturation plus separately verified odd-prime witnesses and enlargement relations.'),covers

def main():
    inputs=(ROOT/'cases.json').read_bytes()
    csvdata=(ROOT/'r1_summary.csv').read_bytes()
    need(sha256(inputs).hexdigest()=='cb8a50e2a02b9d525157e1350206505b2978eac4667a3a1b04aca6449b783fee','input hash')
    need(sha256(csvdata).hexdigest()=='8460469bc4a0ca65e467c7ce359f544a63ffc623c03ed3afe84269e6074e54c8','R1 determinant hash')
    data=json.loads(inputs)
    r1=list(csv.DictReader(csvdata.decode().splitlines()))
    odd=json.loads((ROOT/'odd/results.json').read_bytes())
    ex=[[47827988557],[93463,2871031],[162886889507],[607,9959233],[34496676397],[3271,10562303],[17832111881917]]
    res=[];cover={}
    for a,b,c,k,h in zip(data,r1,odd,[1,9,13,6,2,7,2],ex,strict=True):
        u,v=curve(a,b,c,k,h)
        res.append(u)
        cover[a[0]]=v
    (HERE/'bound_results.json').write_text(json.dumps(res,indent=2)+'\n')
    (HERE/'real_covers.json').write_text(json.dumps(cover,separators=(',',':'))+'\n')
    print('PASS all seven index bounds in primitive closures. Identification with the full free group requires matching rank upper bounds.')
if __name__=='__main__':main()
