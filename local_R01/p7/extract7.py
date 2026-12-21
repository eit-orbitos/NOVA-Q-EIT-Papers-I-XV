"""Discover witnesses. No class number or regulator from the large bnf is used."""
from cypari import pari as p
import json
from pathlib import Path
p.allocatemem(2**27,2**30)
def vec(e): return [str(i) for i in p("Vecrev(lift("+e+"))")]
data={}
for r in [2,6]:
 p(f"h=x^{2*r}-1250362575*x^{r}+405327628989793125;B=bnfinit(h,1);U=B.fu")
 print(r,p('B.reg'),p('B.cyc'),p('B.tu[1]'))
 data[str(r)]=[vec(f"U[{j+1}]") for j in range(int(p('#U')))]
print(len(str(data)))
Path('witness7.json').write_text(json.dumps(data,indent=1)+'\n')
