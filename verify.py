"""Check the extracted NOVA Q / EIT research series with Python 3.11+."""
from pathlib import Path
import argparse, csv, hashlib, re, subprocess, sys
root=Path(__file__).resolve().parent
def require(ok,why):
    if not ok:
        raise ValueError(why)
def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def integrity():
    manifest = root/'SHA256SUMS.txt'
    listed=set()
    require(manifest.is_file() and not manifest.is_symlink(),'invalid manifest')
    for line in manifest.read_text(encoding='utf-8').splitlines():
        h,rel=line.split('  ',1)
        p=root/rel
        require(p.resolve().is_relative_to(root) and p.is_file() and not p.is_symlink(),rel)
        require(rel==p.relative_to(root).as_posix() and rel not in listed,rel)
        require(re.fullmatch('[0-9a-f]{64}',h) and digest(p)==h,rel)
        listed.add(rel)
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p!=manifest and '__pycache__' not in p.parts}
    require(actual==listed, sorted(actual ^ listed))
    print('PASS. SHA-256 manifest matches',len(listed),'files.',flush=True)
def run():
    require(sys.version_info>=(3,11),'Python 3.11 or later is required')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--integrity',action='store_true')
    options=cli.parse_args()
    integrity()
    if options.integrity:
        return
    with (root/'index.csv').open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    # The separate R02 supplement holds XVI and XVII outside papers/.
    require([r['paper'] for r in rows]=='I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVIII'.split(),'series order')
    require(sum(int(r['pages']) for r in rows[:15])==118,'pages in I–XV')
    require(rows[15]['number']=='18' and rows[15]['pages']=='9' and rows[15]['file']=='papers/18_Paper_XVIII_R03.pdf','Paper XVIII')
    require({r['file'] for r in rows}=={'papers/'+f.name for f in (root/'papers').glob('*.pdf')},'paper list')
    for row in rows:
        require(row['authors']=='Toni Mladenovski and Mihail Mladenski','authors')
        require(digest(root/row['file'])==row['sha256'],'index hash '+row['paper'])
    print(f'PASS. {len(rows)} paper files match the index.',flush=True)
    for script in ('atlas/verify.py','coordinates/generate.py','witnesses/verify.py','local_R01/replay.py'):
        flags=['--integrity'] if script.startswith('local_') else []
        subprocess.run([sys.executable,'-I','-B',str(root/script),*flags],check=True,cwd=root)
    print('PASS. For the R01 arithmetic replay, run python3 -B replay.py with the listed dependencies.')
if __name__=='__main__':
    run()
