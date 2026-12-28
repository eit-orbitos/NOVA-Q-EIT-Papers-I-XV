"""Check two independently captured receipts against the public R04 computational files.
Usage: python3 -B Tools/compare.py
Standard library only. This reads evidence, it does not regenerate any zeros.
"""
from pathlib import Path
from hashlib import sha256
import csv, json, io, sys, difflib

if not __debug__: raise SystemExit('Use ordinary Python with assertions enabled')
root=Path(__file__).resolve().parents[1]
local=root/'Local'
remote=root/'Codespaces'
def h(x): return sha256(x).hexdigest()
def read(p): return p.read_bytes()
def load(p):return json.loads(read(p))
def manifest(text):
    lines=text.strip().splitlines()
    d={s.split('  ',1)[1]:s.split('  ',1)[0] for s in lines}
    assert len(d)==len(lines)
    return d
code=root.parent/'code'
src={p.relative_to(code).as_posix():p.read_bytes() for p in code.rglob('*') if p.is_file()}
outer=manifest(src['SHA256SUMS'].decode())
inner=manifest(src['run/SHA256SUMS'].decode())
assert {k:h(v) for k,v in src.items() if k!='SHA256SUMS'}==outer and len(outer)==62
assert {k[4:]:h(v) for k,v in src.items() if k.startswith('run/') and k!='run/SHA256SUMS'}==inner and len(inner)==59
assert 'status=0' in (remote/'exit.txt').read_text().splitlines()
assert read(local/'full.log')==src['full_replay.log']
stats=load(local/'stats.json')
squeeze=load(local/'squeeze.json')
assert stats['status']==squeeze['status']=='PASS_SCOPED'
assert stats['memory']['first_injective']==15 and stats['memory']['readouts']==79992
assert stats['recorded']['first_disjoint']==stats['refined']['first_disjoint']==squeeze['first_disjoint']==42
assert stats['recorded']['split_rows_42']==170 and stats['refined']['split_rows_42']==0
assert squeeze['matched_lean_literal_rows']==9999
for n in ['squeeze.json','stats.json']:
    assert read(local/n)==read(remote/n)
for where in [local,remote]:
    for n in ['before.txt','after.txt']:
        assert (where/n).read_text().splitlines()==[s+': OK' for s in outer]
    log=read(where/'full.log').decode('utf8')
    lines=log.splitlines()
    assert sum(i.startswith('RUN ') for i in lines)==lines.count('exit 0')==25
    assert sum(i.startswith('RUN lean ') for i in lines)==11
    for text in ['PASS manifest 59','Lean (version 4.20.0, x86_64-unknown-linux-gnu, commit 77cfc4d1a4f6, Release)',
                 'Python 3.12.16 python-flint 0.9.0 FLINT 3.6.0 SymPy 1.14.0',
                 'PASS expected rejection, exit 1:', 'Nova.Bins.certificate42', 'Nova.Temporal.Quantized.exact_threshold',
                 'Nova.Sphere.Feedback.criterion','PASS: 79992 / 79992 Lean and Fraction readouts '+stats['memory']['sha256'],
                 'PASS: 328 point counts, 164 matching trace pairs','"total": 10000, "overlap_and_residual_1024": 46',
                 'Completed fresh 640-bit FLINT zero run.','synthetic controls 42 denied']:
        assert text in log, text
    assert not any(s in log for s in ['sorryAx','nativeDecide','NOT RUN','cached zero mode'])
    assert lines[-1]=='PASS_SCOPED full finite replay all selected reference bytes matched'
a=read(local/'full.log')
b=read(remote/'full.log')
x,y=a.splitlines(keepends=True),b.splitlines(keepends=True)
assert len(x)==len(y)
diff=[n+1 for n,p in enumerate(zip(x,y)) if p[0]!=p[1]]
if a!=b:
    # Only the final parallelism option may differ. No data or other text is removed.
    f=b'RUN python -B spectral.py inputs spectral --workers '
    assert a.count(f+b'4\n')==b.count(f+b'2\n')==1
    assert a==b.replace(f+b'2\n',f+b'4\n')
sens=json.loads(src['run/results/sensitivity.json'])
assert sens['independent_endpoint_floors']==159984
common=json.loads(src['run/inputs/XXX/data/common.json'])
assert common['denied']==142366
out={'status':'PASS_SCOPED','computational_manifest_sha256':h(src['run/SHA256SUMS']),
 'local_log_sha256':h(a),'cloud_log_sha256':h(b),'local_matches_recorded_log':True,
 'raw_logs_equal':a==b,'log_line_count':len(x),'differing_lines':diff,
 'raw_differences':list(difflib.unified_diff(a.decode().splitlines(),b.decode().splitlines(),fromfile='Local',tofile='Codespaces',n=0,lineterm='')),
 'only_allowed_difference':'--workers 4 locally vs --workers 2 remotely in the invocation for 640-bit zeros',
 'data_lines_differing':0,'workers_512':[4,4],'workers_640':[4,2],
 'outer_files':len(outer),'inner_files':len(inner),'successful_commands_per_host':25,'positive_lean_invocations_per_host':11,
 'expected_lean_failures_per_host':1,'readout_digest':stats['memory']['sha256'],
 'matching_independent_checks':{n:h(read(local/n)) for n in ['squeeze.json','stats.json']},
 'sensitivity_first_bits':[[e['grid'],e['t'],e['offset'],e['first']] for e in sens['times']],
 'scope':'The receipts support a separate Codespaces execution with the same pinned FLINT implementation. They are not signed hardware attestations.'}
two=read(local/'two_workers.log')
assert two==b
assert read(local/'two_before.txt')==read(local/'before.txt')==read(local/'two_after.txt')
assert all(x['expected_rejection'] and x['code']==1 for x in load(local/'negative_controls.json'))
assert len(load(local/'negative_controls.json'))==4
zlist=list(csv.DictReader((local/'ordinate_sample.csv').open()))
assert len(zlist)==46
assert {int(r['n']) for r in zlist}==set(range(250,10001,250))|{1,2,3,7,11,100}
for r in zlist:
    assert r['outcome']=='SAMPLE_MATCH' and r['mpmath']=='1.3.0'
    assert (float(r['Z_left_190dps'])<0)!=(float(r['Z_right_190dps'])<0)
    for q in ('left','right'):
        assert r['Z_'+q+'_190dps']==r['Z_'+q+'_225dps']
out.update(local_two_workers_sha256=h(two),two_workers_raw_log_identical=True,
  sample_mpmath_crossing_count=len(zlist),local_extra_expected_rejections=4)
print(json.dumps(out,indent=2))
