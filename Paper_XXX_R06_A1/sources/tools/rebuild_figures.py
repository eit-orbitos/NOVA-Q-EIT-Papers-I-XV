"""Regenerate the six graphics in an isolated folder. Emit a JSON record."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys, json
import fitz, numpy, matplotlib
man=Path(__file__).resolve().parents[1]/'manuscript'
out=dict(numpy=numpy.__version__,matplotlib=matplotlib.__version__,renders={})
with TemporaryDirectory(prefix='nova-r06-fig-') as tmp:
    for script in ['figures','plots','sphere_figure']:
        subprocess.run([sys.executable,'-B',str(man/(script+'.py'))],cwd=tmp,check=True)
    for src in sorted(man.glob('*.pdf')):
        with fitz.open(src) as a, fitz.open(Path(tmp)/src.name) as b:
            out['renders'][src.name]=len(a)==len(b)==1 and a[0].get_pixmap(dpi=144).digest==b[0].get_pixmap(dpi=144).digest
print(json.dumps(out,sort_keys=True,indent=2))
if len(out['renders'])!=6 or not all(out['renders'].values()): raise SystemExit('FAIL figure audit')
