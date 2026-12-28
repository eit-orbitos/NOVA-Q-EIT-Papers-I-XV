"""Compute rigorously enclosed indexed ordinates. The trust base includes FLINT."""
from multiprocessing import Pool
from flint import acb,arb,ctx
import flint, json, pathlib
def segment(n):
    ctx.prec=512
    seq=acb.zeta_zeros(n,100)
    assert len(seq)==100 and all(z.real==arb(1)/2 for z in seq)
    return [z.imag.str(158) for z in seq]
if __name__=='__main__':
    ctx.prec=512
    with Pool(4) as pool, open("data/zeros512.tsv","w") as f:
        prev=arb(0)
        for j,chunk in enumerate(pool.imap(segment,range(1,10001,100))):
            for k,s in enumerate(chunk):
                t=arb(s)
                assert t>prev and t.rad()<arb("1e-145")
                prev=t
                print(100*j+k+1,s,sep="\t",file=f)
            f.flush()
    ctx.prec=1024
    idx=sorted(set([1,2,3,7,11,100,1000,10000]+list(range(250,10001,250))))
    ts=[arb(s.split("\t")[1].strip()) for s in pathlib.Path('data/zeros512.tsv').read_text().splitlines()]
    with open('data/zeros1024.tsv','w') as out:
        for i in idx:
            z=acb.zeta_zero(i)
            assert z.imag.overlaps(ts[i-1]) and z.zeta().contains(0)
            print(i,z.imag.str(315),sep='\t',file=out)
    print(json.dumps(dict(flint=flint.__version__,libflint=flint.__FLINT_VERSION__,total=len(ts),overlap_and_residual_1024=len(idx),max_reloaded_radius=str(max(x.rad() for x in ts).str(6)))))
