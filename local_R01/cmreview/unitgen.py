from cypari import pari as p
import json
p.allocatemem(2**28,2**30)
p("N=13860;D=N^2;F=ellinit([0,D]);f=elldivpol(F,5)")
for d,spec in [(8,'y^2'),(24,'y^2*x^2')]:
 p('g=polresultant(f,x^3+D-'+spec+',x);h=factor(g)[1,1];[P,c]=polredbest(h,1)')
 print(d,p("P"),flush=True)
 p("B=bnfinit(P,1)")
 if d==8:
  assert p('bnfcertify(B)')==1 and p('B.no')==1
 print(p('[B.no,B.reg]'),flush=True)
 p('U=B.fu')
 def vec(expr):return list(map(str,p(f"Vecrev(lift({expr}))")))
 units=[vec(f'U[{i+1}]') for i in range(int(p('#U')))]
 data=dict(h=vec("h"),P=vec("P"),image=vec("c"),units=units)
 print(len(str(data)),flush=True)
 with open('units'+str(d)+'.json','w') as s:json.dump(data,s,indent=2)
