"""Verify the local arithmetic supplement R01. Python 3.11+."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
root = Path(__file__).resolve().parent
manifest = root/'SHA256SUMS.txt'
files = {str(p.relative_to(root).as_posix()):p for p in root.rglob('*') if p.is_file() and p!=manifest and '__pycache__' not in p.parts}
def require(cond, message):
    if not cond:
        raise ValueError(message)
require(sys.version_info >= (3,11), 'Please use Python 3.11 or later')
listed = set()
for line in manifest.read_text(encoding='utf8').splitlines():
    digest, name = line.split('  ',1)
    require(name in files and name not in listed, name)
    p=files[name]
    require(not p.is_symlink() and p.resolve().is_relative_to(root),name)
    require(hashlib.sha256(p.read_bytes()).hexdigest()==digest, name)
    listed.add(name)
require(listed==set(files), 'Unexpected extra files')
print(f'PASS. {len(files)} files match SHA256SUMS.txt.')
import argparse
cli=argparse.ArgumentParser()
cli.add_argument('--integrity',action='store_true')
cli.add_argument('--cpp',action='store_true')
args=cli.parse_args()
if args.integrity:sys.exit(0)
def run(source,target,*extra):
    s=root/source
    z=subprocess.check_output([sys.executable,'-B',s.name,*extra],cwd=s.parent)
    require(z.replace(b'\r\n',b'\n')==(s.parent/target).read_bytes(),source+' output mismatch')
    print('PASS.',source,flush=True)
run('local.py','local.txt')
run('eleven.py','eleven.txt')
run('cmreview/verify5.py','verify5.log')
run('p7/verify7.py','seven.txt')
run('rankreview/p5.py','p5.json')
run('kato_audit/ordinary.py','results.json')
if args.cpp:
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'counts'
        subprocess.run(['g++','-O3','-std=c++17',str(root/'review5/traces.cpp'),'-o',str(exe)],check=True)
        txt=Path(tmp)/'traces.txt'
        txt.write_bytes(subprocess.check_output([exe]))
        run('review5/audit5.py','audit5.log',str(root/'cmreview'),str(txt))
print('PASS. Requested finite checks reproduced. Theorems and deductions require separate review.')
