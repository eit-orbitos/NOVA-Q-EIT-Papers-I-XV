"""Compare the printed listings with the checked Lean files and recompile the
typeset source blocks. Needs Lean 4.20.0. No modification to the extracted tree."""
from pathlib import Path as P
import hashlib, os, re, shutil, subprocess, tempfile, sys
root = P(__file__).resolve().parents[1]
man = root/'manuscript'
evidence = root/'r05_evidence'
def check(test,why):
    if not test: raise SystemExit('FAIL '+why)
def blocks(f):
    return re.findall(r'\\begin\{verbatim\}\n(.*?)\\end\{verbatim\}',(man/f).read_text(encoding='utf-8'),re.S)
def out(src):
    return subprocess.check_output([sys.executable,'-B',str(src)],cwd=man)
check(out(man/'make_modules.py')==(man/'modules.tex').read_bytes(),'listings generator')
printed=blocks('modules.tex')
check(len(printed)==5,'listing count')
witness='\n'.join(printed[:3])
threshold='\n'.join(printed[3:])
controls=blocks('listing.tex')
check(len(controls)==1 and controls[0] in (evidence/'kit/Checks.lean').read_text(encoding='utf-8'),'three endpoint examples')
print('PASS three printed examples match Checks.lean')
with tempfile.TemporaryDirectory(prefix='nova-xxx-print-') as td:
    tmp=P(td)
    env=dict(os.environ,LEAN_PATH=str(tmp),LC_ALL='C.UTF-8',LEAN_NUM_THREADS='2')
    version=subprocess.check_output(['lean','--version'],env=env,cwd=tmp)
    check(version==(evidence/'remote/direct/version.log').read_bytes(),'Lean version')
    print(version.decode().strip())
    for module in ['Bins','Certificate']:
        shutil.copyfile(root/f'code/run/proofs/{module}.lean',tmp/f'{module}.lean')
    for module,contents in [('Witness',witness),('Threshold',threshold)]:
        source=(root/f'extra/{module}.lean').read_text(encoding='utf-8')
        check(source.split()==contents.split(),module+' token spacing')
        (tmp/f'{module}.lean').write_text(contents,encoding='utf-8')
        print('PASS',module,'matches the archived source after whitespace normalization')
    for module in ['Bins','Certificate','Witness','Threshold']:
        cmd=['lean','-t0','-DwarningAsError=true','-o',module+'.olean',module+'.lean']
        res=subprocess.run(cmd,cwd=tmp,env=env,capture_output=True)
        if res.returncode or res.stderr:
            sys.stderr.buffer.write(res.stdout+res.stderr)
            raise SystemExit('FAIL '+module)
        check(res.stdout==(evidence/f'remote/direct/{module}.log').read_bytes(),module+' diagnostic')
        print('PASS',module,'exit 0, diagnostics match the remote log',hashlib.sha256(res.stdout).hexdigest())
print('PASS_SCOPED both complete typeset source files compile')
