"""Check the public Lean sources, receipts, dependency lists and controls."""
from pathlib import Path
from hashlib import sha256
import sys, json
from datetime import datetime
root = Path(__file__).resolve().parent
def check(condition, detail):
    if not condition:
        raise SystemExit('MISMATCH '+str(detail))
def read(p):
    return (root/p).read_bytes()
def digest(b):
    return sha256(b).hexdigest()
def manifest(p):
    entries = {}
    for line in read(p).decode().splitlines():
        h, f = line.split('  ',1)
        check(len(h)==64 and f not in entries and not Path(f).is_absolute() and '..' not in Path(f).parts,f)
        entries[f] = h
    return entries
def verify_set(base,file):
    m = manifest(Path(base)/file)
    for f,h in m.items():
        check(digest(read(Path(base)/f))==h,(base,f))
    return m
inputs=verify_set('kit','INPUTS.sha256')
for key,h in inputs.items():
    if key.startswith(('code/','extra/')):
        check(digest((root.parent/key).read_bytes())==h,key)
check(read('remote/exit.txt').startswith(b'status=0\n'),'remote exit')
check(read('local/official.exit').strip()==read('remote/official.exit').strip()==b'0','verifier status')
original_log=(root.parent/'results/R05_Lean.log').read_bytes()
check(digest(original_log)=='2671aba0668397b3bfba6c6a36ab66cd4974cf0fe20588989bc0b05620067d95','archive log')
check(original_log==read('local/official.log')==read('remote/official.log'),'original/local/remote log')
check(len(original_log.splitlines())==29 and b'Expected rejection, first floor +1. Exit 1' in original_log,'floor control')
check(b'9999' in original_log and b'[40] [39] => 42/42' in original_log,'rows, lower precisions')
direct=['direct.log']+['direct/'+k for k in ['version.log','Bins.log','Certificate.log','Witness.log','Threshold.log','Checks.log','WrongRow.log','summary.json']]
for f in direct: check(read('local/'+f)==read('remote/'+f),f)
s=json.loads(read('remote/direct/summary.json'))
check(s['status']=='PASS_SCOPED' and s['preexisting_oleans']==0,'clean build')
check([c['exit_code'] for c in s['commands']]==[0,0,0,0,0,0,1],'direct build or control')
check(all(c['exit_code']==c['expected'] for c in s['commands']),'expected exit')
check(s['source_hashes']=={Path(f).name:h for f,h in inputs.items() if f.endswith(('.lean','lean-toolchain'))},'Lean inputs')
check(b'is false' in read('remote/direct/WrongRow.log') and b'11 = 2' in read('remote/direct/WrongRow.log'),'row control')
check(s['decode_runtime']==[4150,6934,6863,7887,46,46,0,0] and str(s['decode_runtime']).encode() in read('remote/direct/Checks.log'),'decode')
deps=dict.fromkeys(['taylorA','taylorB','taylorC','taylorD','cover','exceptions'],[])
deps.update(noDecoder=['propext','Quot.sound'],decode_eq=['propext'],first42=['propext','Quot.sound'])
check(s['dependencies']==deps,'dependencies')
for module,names in [('Witness',list(deps)[:7]),('Threshold',list(deps)[7:])]:
    log=read('remote/direct/'+module+'.log').decode().splitlines()
    expected=["'Nova.R05."+k+"' "+('depends on axioms: ['+', '.join(deps[k])+']' if deps[k] else 'does not depend on any axioms') for k in names]
    check(log==expected and all(x.encode() in original_log.splitlines() for x in expected),module)
print(json.dumps(dict(status='PASS_SCOPED',source_sha256=s['source_hashes'],
 input_pins_verified=len(inputs),official_three_way_sha256=digest(original_log),
 identical_lines=len(original_log.splitlines()),different_lines=0,identical_direct_artifacts=direct,
 dependencies=deps,negative_control_exits_per_host={'WrongFloor':1,'WrongRow':1},decoder=s['decode_runtime'],
 limit='Same Lean build on two hosts. Conditional first42. No new Arb computation.'),indent=2,sort_keys=True))
