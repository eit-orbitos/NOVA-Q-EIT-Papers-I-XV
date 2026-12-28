"""Rebuild R06-A1 outside the package and compare text, links, bookmarks and page images.
Requires Tectonic 0.17.0, DejaVu fonts and PyMuPDF 1.26.6. No downloads or
TeX inputs from a URL are specified by the manuscript. Tectonic needs its bundle.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil, subprocess, sys, fitz, re, json
root=Path(__file__).resolve().parents[1]
def verify(ok,msg):
    if not ok:raise SystemExit('FAIL '+msg)
def normalized_links(p): return [{k:v for k,v in q.items() if k not in ['xref','id']} for q in p.get_links()]
def output(*args):return subprocess.check_output(args)
version=output('tectonic','--version').decode().strip()
verify(output(sys.executable,'-B',str(root/'manuscript/make_modules.py'))==(root/'manuscript/modules.tex').read_bytes(),'source generator')
with TemporaryDirectory(prefix='nova-r06-pdf-') as tmp:
    dst=Path(tmp)/'build'
    shutil.copytree(root/'manuscript',dst)
    proc=subprocess.run(['tectonic','-X','compile','main.tex','--keep-logs'],cwd=dst,
              stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if proc.returncode:
        sys.stderr.buffer.write(proc.stdout[-3000:])
        raise SystemExit('FAIL TeX')
    warn=re.findall(r'(?i)overfull|warning:|missing character|undefined references',(dst/'main.log').read_text())
    verify(not warn,repr(warn))
    a=fitz.open(root/'Paper_XXX_R06_A1_Final.pdf')
    b=fitz.open(dst/'main.pdf')
    verify(len(a)==len(b)==62,'pages')
    verify(a.get_toc()==b.get_toc(),'outline')
    for p,q in zip(a,b):
        verify(p.get_text()==q.get_text(),'text '+str(p.number+1))
        verify(normalized_links(p)==normalized_links(q),'links '+str(p.number+1))
        verify(p.get_pixmap(dpi=96).digest==q.get_pixmap(dpi=96).digest,'page image '+str(p.number+1))
    print(json.dumps(dict(compiler=version,renderer=fitz.VersionBind,matched_pages=len(a),
         fields=['page text','link targets and rectangles','outline','page renders at 96 dpi'],
         compiler_warnings=warn),indent=2))
