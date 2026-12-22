"""Paper XIV table solver and fixed 5077.a1 example, offline, Python 3.11+.

No BSD inference. Each L-value and regulator is an INPUT in the table calculation.
The separate fixed-generator computation checks the printed 5077.a1 regulator.
"""
import argparse
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from math import prod
from pathlib import Path
import json

# label, URL suffix, N, rank_an (displayed), a2, a4, a6, j, a5, Omega, Reg,
# finite Tamagawa numbers, torsion order and L^(r)(1)/r!. All have a1=0,a3=1.
# The decimal strings are LMFDB displays, not certified real numbers.
ROWS = [
    ('57.a1', '57a1/', 57, 1, -1,-2,2, '-1404928/171',-3,
     '5.5555045213725043221174270349','0.037574592736823752824805111217',
     [2,1],1,'0.41749163967630964038932049160'),
    ('571.b1', '571/b/1', 571, 0, -1,-929,-10595,'-88764284403712/571',-2,
     '0.43234125627186097023531760110','1',
     [1],1,'1.7293650250874438809412704044'),
    ('389.a1', '389/a/1', 389, 2, 1,-2,0, '1404928/389',-3,
     '4.9804251217101101506427155839','0.15246017794314375162432475705',
     [1],1,'0.75931650028842677023019260790'),
    ('5077.a1', '5077/a/1', 5077, 3, 0,-7,6, '37933056/5077',-4,
     '4.1516879830869330498841756835','0.41714355875838396981711954462',
     [1],1,'1.7318499001193006897919750851')
]

def check(cond, msg):
    if not cond:
        raise ValueError(msg)

def dec(q):
    return D(q.numerator)/D(q.denominator)

def fmt(d):
    return format(d,'.17E') if d else '0'

def asinh(x):
    return (1 if x>=0 else -1)*(abs(x)+(1+x*x).sqrt()).ln()

def features():
    raw,info,vals=[],[],[]
    for label,url,N,r,a,b,c,j,trace,omega,reg,factors,tors,leading in ROWS:
        b2,b4,b6,b8=4*a,2*b,1+4*c,a*(1+4*c)-b*b
        delta=-b2*b2*b8-8*b4**3-27*b6**2+9*b2*b4*b6
        check(delta%5!=0,'bad prime')
        J=Q((b2*b2-24*b4)**3,delta)
        n=1+sum((y*y+y-x**3-a*x*x-b*x-c)%5==0 for x in range(5) for y in range(5))
        check(J==Q(j) and 6-n==trace,'inconsistent curve input')
        check(all(D(z)>0 for z in [omega,reg,leading,tors,*factors]),'positive data required')
        F=Q(omega)*Q(reg)*prod(factors)/tors**2
        ratio=Q(leading)/F
        H=dec(F).ln()
        L=D(leading).ln()
        diff=dec(ratio).ln()
        check(abs(diff-(L-H))<D('1e-60'),'log ratio mismatch')
        vals.append((diff*diff,H))
        raw.append([asinh(dec(J)),D(r),D(trace),D(N).ln(),D(omega).ln(),H])
        info.append(dict(label=label,url='https://www.lmfdb.org/EllipticCurve/Q/'+url,
            j=str(J),count_F5=n,a5=6-n,rank_an_input=r,real_period_input=omega,
            regulator_input=reg,leading_input=leading,tamagawa_factors=factors,torsion=tors,
            H=fmt(H),log_leading=fmt(L),table_ratio=str(ratio),
            table_ratio_decimal=format(dec(ratio),'.33f'),log_ratio=fmt(diff)))
    cols=list(zip(*raw))
    scaled=[[(x-min(v))/(max(v)-min(v) or D(1)) for x,v in zip(row,cols)] for row in raw]
    rho=[sum((-sum((a-b)**2 for a,b in zip(x,y))/2).exp() for y in scaled) for x in scaled]
    for obj,u,d in zip(info,scaled,rho):
        obj.update(scaled_features=[fmt(v) for v in u],rho=fmt(d))
    return info,vals,rho

def solve(energies,rho,tau):
    check(len(energies)==len(rho)>0,'shape')
    check(all(x.is_finite() for x in [tau,*rho,*energies]),'finite inputs required')
    check(tau>0 and min(rho)>0,'positive tau and density required')
    low=min(energies)
    a=[(-(e-low)/tau).exp()/d for e,d in zip(energies,rho)]
    Z=sum(a)
    w=[v/Z for v in a]
    minimum=low-tau*Z.ln()
    direct=sum(p*(e+tau*(p*d).ln()) for p,e,d in zip(w,energies,rho) if p)
    check(abs(direct-minimum)<D('1e-54')*max(1,abs(minimum),abs(tau)),'cost gap')
    check(abs(sum(w)-1)<D('1e-54'),'normalization')
    return w,minimum

def height5077(x0,steps):
    # Only for fixed integral x coordinates on y²+y=x³−7x+6. See GEMINI_REVIEW.md.
    X,Z=D(x0),D(1)
    s=D(0)
    for k in range(steps+1):
        m=max(abs(X),abs(Z))
        s+=m.ln()/4**k
        X,Z=X/m,Z/m
        X,Z=X**4+14*X*X*Z*Z-50*X*Z**3+49*Z**4,4*X**3*Z-28*X*Z**3+25*Z**4
    return s

def schur(a,b,c,x,y,h):
    # Leading block [[a,b],[b,c]], joining column [x,y], final diagonal h.
    det=a*c-b*b
    check(a>0 and det>0 and h>0,'positive leading block and height required')
    proj=(c*x*x-2*b*x*y+a*y*y)/det
    s=h-proj
    check(s>=0,'inconsistent Gram matrix')
    return det,proj,s,s/h,det*s

def gram5077():
    points=[(1,0),(2,0),(0,2)]
    check(all(y*y+y==x**3-7*x+6 for x,y in points),'generator transcription')
    xs=[p[0] for p in points]
    for (x,y),(u,v) in [(points[0],points[1]),(points[0],points[2]),(points[1],points[2])]:
        xs.append(int(Q(v-y,u-x)**2-u-x))
    check(xs==[1,2,0,-3,3,-1],'sum coordinates')
    def calc(n):
        a,c,h,d,e,f=[height5077(t,n) for t in xs]
        b,x,y=(d-a-c)/2,(e-a-h)/2,(f-c-h)/2
        return [a,b,c,x,y,h],schur(a,b,c,x,y,h)
    u,v=calc(60)
    M,R=calc(80)
    check(max(abs(q-r) for q,r in zip(u+list(v),M+list(R)))<D('1e-33'),'height convergence')
    ref=[D(t) for t in ('0.66820516565192793503314205089','0.76704335533154620579545064655',
                        '0.99090633315308797388259855289')]
    a,b,c,x,y,h=M
    check(max(abs(q-r) for q,r in zip((a,c,h),ref))<D('1e-26'),'reference heights')
    check(abs(R[-1]-D(ROWS[-1][10]))<D('1e-26'),'regulator check')
    check(abs(R[-1]-(a*c*h+2*b*x*y-a*y*y-c*x*x-h*b*b))<D('1e-60'),'determinant')
    draft=schur(*map(Q,('0.7798','-0.3541','0.8824','-0.1912','0.2405','1.0215')))
    check(draft[-1]==Q('0.530010420779'),'draft audit')
    return dict(generators=points,gram=[[fmt(v) for v in row] for row in [[a,b,x],[b,c,y],[x,y,h]]],
                leading_det=fmt(R[0]),projection_height=fmt(R[1]),schur=fmt(R[2]),
                sin_squared=fmt(R[3]),det=fmt(R[4]),draft_exact_det=str(draft[-1]),
                precision='60 and 80 doublings agree to absolute 1e-33. No interval certification.')

def run(mu,temps):
    with localcontext() as ctx:
        ctx.prec=75
        info,vals,rho=features()
        check(mu.is_finite() and mu>=0,'mu must be finite and nonnegative')
        energies=[cost+mu*h for cost,h in vals]
        rows=[]
        for tau in temps:
            w,f=solve(energies,rho,tau)
            rows.append(dict(tau=str(tau),mu=str(mu),minimum=fmt(f),
                weights={item['label']:fmt(p) for item,p in zip(info,w)}))
        # Fixed regression checks independent of display labels.
        for bad in [D(-1),D(0),D('Infinity')]:
            try: solve(energies,rho,bad)
            except ValueError: pass
            else: raise AssertionError('invalid tau accepted')
        for shift in [D(10000),D(-10000)]:
            v,f=solve([shift,shift],[D(1),D(2)],D('.01'))
            check(abs(v[0]-D(2)/3)<D('1e-60'),'shifted costs')
        return dict(status='PASS_TABLE_AND_NUMERICAL_CHECKS',rows=info,solutions=rows,gram5077=gram5077(),
                    note='Analytic table ratios are computed before and independently of the weights. No Sha proof.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tau',type=D,nargs='+',default=[D('1'),D('0.1'),D('0.01')])
    p.add_argument('--mu',type=D,default=D('0'))
    args=p.parse_args()
    print(json.dumps(run(args.mu,args.tau),sort_keys=True,indent=2,allow_nan=False))
