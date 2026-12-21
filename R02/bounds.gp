\\ Finite computations in PARI/GP. Use a fresh GP session.
\\ Reconstruct the R01 fields at p=11 and check the two R02 residue tests.
F=ellinit([0,13860^2]);
q11=elldivpol(F,11);
g11=polresultant(q11,x^3+13860^2-y^2*x^2,x);
g11=g11/content(g11);
if(poldegree(q11)!=60 || !polisirreducible(q11),error("bad x-field input"));
if(poldegree(g11)!=120 || !polisirreducible(g11),error("bad point-field input"));
print("R01 irreducibility verified in degrees 60 and 120");
w=[[24216746401,11468235609,12705700927],[28971211501,24846373319,4248643083]];
for(i=1,2,Q=w[i][1]; if(!isprime(Q)||(Q-1)%1331,error("bad witness prime")); W=Mod(w[i][2],Q); V=vector(3,j,lift(W^((Q-1)/11^j))); if(V!=[1,1,w[i][3]]||V[3]==1,error("bad residue")); print(Q," ",V));
\\ No bnfinit or bnf certification is implied. The relevant component in R02
\\ is in the full CM torsion field, not the degree-60 field.
