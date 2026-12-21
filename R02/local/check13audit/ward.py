"""Compute the odd 17th division polynomial via Ward's fixed-step recursion."""
def multiply(*xs):
    p = [1]
    for x in xs:
        t = [0]*(len(p)+len(x)-1)
        for i,a in enumerate(p):
            for j,b in enumerate(x):
                t[i+j] += a*b
        p = t
    return p

def exact(a,b,c):
    v = [0]*max(len(a),len(b))
    for j,x in enumerate(a): v[j]+=x
    for j,x in enumerate(b): v[j]-=x
    out = [0]*(len(v)-len(c)+1)
    for i in reversed(range(len(out))):
        k,r=divmod(v[i+len(c)-1],c[-1])
        if r: raise ArithmeticError("nonintegral coefficient")
        out[i]=k
        for j,y in enumerate(c):v[i+j]-=k*y
    if any(v):raise ArithmeticError("nonzero remainder")
    while out[-1]==0:out.pop()
    return out

d = {1:[1],2:[1],3:[0,192,0,0,3],4:[-4096,0,0,640,0,0,2]}
e = multiply([64,0,0,4],[64,0,0,4])
for n in range(3,16):
    d[n+2] = exact(multiply(d[n+1],d[n-1],e if n%2 else [1]),multiply(d[3],d[n],d[n]),d[n-2])
    if d[n+2][-1] != (n+2)//(1 if n%2 else 2): raise ArithmeticError("degree")
p=d[17]
if len(p)!=145 or any(a for i,a in enumerate(p) if i%3):raise ArithmeticError('support')
for q in (5796998707501,6679634581621):
    print(*(x%q for x in p[::3]))
