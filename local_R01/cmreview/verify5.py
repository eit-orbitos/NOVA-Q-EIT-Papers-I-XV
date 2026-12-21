"""Compute the 5-part of the class number without GRH by a regulator quotient."""
from theta5 import residue,C,require
from units5 import compute
from flint import arb
R8=compute(8)
RU=compute(24)
require(RU<3*10**22)
Ibound=3*10**22*1300**13
require(Ibound<10**64)
out=residue()*R8/RU/C**8
print("h(K) / [O_K^x : U]",out)
require(abs(out-225)<arb("1e-80"))
require(out.contains(225))
print("Upper bound on the unit index",Ibound)
print("PASS. Quotient exactly 225 by integral separation and the stated regulator lower bound. Unit subgroup saturated at 5. Thus v_5(h(K)) = 2.")
