"""Paper XXX R04. Rebuild numerical records and proofs in a temporary tree."""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, tempfile
from pathlib import Path
import flint, sympy
if not __debug__ or os.getenv('PYTHONOPTIMIZE'):
    raise SystemExit('Enable assertions for all processes.')
root=Path(__file__).resolve().parent
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--reuse-zeros',action='store_true',help='skip new zero generation only')
cli.add_argument('--workers',type=int,default=4)
args=cli.parse_args()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compare(a,b):
    if digest(a)!=digest(b): raise ValueError('Byte comparison failed for '+str(a.name))
def manifest():
    records={}
    for line in (root/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ',1)
        if n in records or Path(n).is_absolute() or '..' in Path(n).parts:raise ValueError(n)
        records[n]=h
    actual={}
    for p in root.rglob('*'):
        if p.is_symlink():raise ValueError('Symlinks not allowed')
        if p.is_file() and p!=root/'SHA256SUMS' and '__pycache__' not in p.parts:
            actual[p.relative_to(root).as_posix()]=digest(p)
    if records!=actual:raise ValueError('Manifest differs')
    print('PASS manifest',len(actual))
manifest()
print('Python',platform.python_version(),'python-flint',flint.__version__,'FLINT',flint.__FLINT_VERSION__,'SymPy',sympy.__version__)
lean=subprocess.check_output(['lean','--version'],text=True).strip()
print(lean)
if 'version 4.20.0,' not in lean:raise RuntimeError('Require Lean 4.20.0')
def task(cwd,*argv,out=None):
    print('RUN',*[Path(s).name if isinstance(s,Path) else s for s in argv],flush=True)
    env=os.environ.copy()
    env.update(LEAN_PATH=str(cwd),PYTHONDONTWRITEBYTECODE='1')
    p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=subprocess.PIPE)
    if p.returncode:
        print(p.stdout.decode()[-2000:])
        raise RuntimeError('command failed: '+str(p.returncode))
    if out is not None:out.write_bytes(p.stdout)
    else:
        txt=p.stdout.decode().replace(str(cwd),'.')
        if 'sorryAx' in txt or 'declaration uses' in txt or 'nativeDecide' in txt: raise ValueError(txt)
        print(txt,end='')
    print('exit 0')
def py(cwd,*args,out=None):task(cwd,Path(sys.executable),'-B',*args,out=out)
with tempfile.TemporaryDirectory() as temp:
    w=Path(temp)
    src=root/'inputs'
    ins=w/'inputs'
    shutil.copytree(src,ins)
    shutil.copytree(root/'proofs',w/'proofs')
    shutil.copyfile(root/'lean-toolchain',w/'lean-toolchain')
    proofs=w/'proofs'
    exp=root/'experiments'
    s=ins/'XXIII'
    x=ins/'XXX'
    for module in ['Core','Sphere','Nova','Glass','Audit','Temporal','Quantized','Feedback','Bins']:
        task(proofs,'lean','-DwarningAsError=true','-o',module+'.olean',module+'.lean')
    task(proofs,'lean','--run','Evaluation.lean',out=w/'evaluation.csv')
    py(w,exp/'readings.py',w/'evaluation.csv')
    py(w,exp/'traces.py')
    (s/'data/isogeny.json').unlink()
    py(s,'isogeny.py')
    compare(s/'data/isogeny.json',src/'XXIII/data/isogeny.json')
    if not args.reuse_zeros:
        for n in ['zeros512.tsv','zeros1024.tsv']:(s/'data'/n).unlink()
        py(s,'zeros.py')
        for n in ['zeros512.tsv','zeros1024.tsv']:compare(s/'data'/n,src/'XXIII/data'/n)
    else:print('NOT RUN fresh 512, 640 and 1024-bit zeros')
    archive=ins/'XXIX'
    py(archive,'ledger.py',w/'ledger')
    for name in ['counts.csv','counts.json','fibers.csv']:compare(w/'ledger'/name,archive/'outputs'/name)
    for name in ['energy.csv','resolution.json','phase.json','audit.json','subset_inputs.json','common.json','common.csv','sphere.json']:
        (x/'data'/name).unlink()
    py(x,'integrate.py')
    rev=x/'review'
    py(rev,'check_endpoints.py','fresh')
    py(rev,'check_fields.py',out=rev/'fresh/fields.json')
    compare(rev/'fields.json',rev/'fresh/fields.json')
    for n in ['codes.csv','independent.json']:
        compare(rev/'result'/n,rev/'fresh'/n)
        shutil.copyfile(rev/'fresh'/n,rev/'result'/n)
    py(proofs,'generate.py',rev/'fresh/codes.csv',out=proofs/'New.lean')
    compare(proofs/'New.lean',proofs/'Certificate.lean')
    task(proofs,'lean','-DwarningAsError=true','Certificate.lean')
    shutil.copyfile(proofs/'control_negative.lean.txt',proofs/'control.lean')
    neg=subprocess.run(['lean','control.lean'],cwd=proofs,env=dict(os.environ,LEAN_PATH=str(proofs)),
                       capture_output=True,text=True)
    if neg.returncode!=1 or 'is false' not in neg.stdout or 'scan 0' not in neg.stdout:
        raise RuntimeError('Expected the overlapping-interval control to fail')
    print('PASS expected rejection, exit 1:',neg.stdout)
    py(x,'sphere.py')
    py(x,'common.py')
    for p in (x/'data').iterdir():compare(p,src/'XXX/data'/p.name)
    # Use the newly generated common table, not its stored copy.
    shutil.copytree(exp,w/'experiments')
    py(w,w/'experiments/temporal.py',out=w/'temporal.json')
    compare(w/'temporal.json',root/'results/temporal.json')
    py(w,w/'experiments/sensitivity.py',w/'sensitivity.json')
    compare(w/'sensitivity.json',root/'results/sensitivity.json')
    extra=['--reuse-zeros',root/'results/spectral/fresh.tsv'] if args.reuse_zeros else []
    py(w,w/'experiments/spectral.py',ins,w/'spectral','--workers',str(args.workers),*extra)
    for n in ['fresh.tsv','refined.csv','summary.json']:
        compare(w/'spectral'/n,root/'results/spectral'/n)
    print('PASS_SCOPED','cached zero mode' if args.reuse_zeros else 'full finite replay','all selected reference bytes matched')
