"""Explicit independent Lean build. No dependency on extra/verify.py or its output."""
import os, shutil, hashlib, subprocess, tempfile, json, re, sys
from pathlib import Path as P
if not __debug__: raise SystemExit("Use ordinary Python")
kit=P(__file__).resolve().parent
dest=P(sys.argv[1]).resolve()
dest.mkdir(parents=True,exist_ok=True)
code=kit/'code/run'
files=[code/'proofs/Bins.lean',code/'proofs/Certificate.lean',
       kit/'extra/Witness.lean',kit/'extra/Threshold.lean',
       kit/'Checks.lean',kit/'WrongRow.lean',code/'lean-toolchain']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={p.name:sha(p) for p in files}
assert pins['Witness.lean']=='5f1a9265ffc845ef95d7313928e6c095ffd9514296ec856060a4352b7ae18610'
assert pins['Threshold.lean']=='6f92e52b449e8b928bb292c0daa4fac063c092e5b943d653b9fae7237118f9fb'
assert pins['Bins.lean']=='ae98384db31bcd54ff9abca3c31c18a6438e1103ee0caac4de5f025bba639c67'
assert pins['Certificate.lean']=='d87b7edbb078e8d6ae2d3f8c250639b5e409a7f28bc65acb91f065569840db02'
assert not any(re.search(r'\b(sorry|admit|native_decide|axiom|unsafe)\b',re.sub(r'/-.*?-/|--[^\n]*','',p.read_text(),flags=re.S)) for p in files[:4])
summary={'source_hashes':pins,'commands':[],'preexisting_oleans':0}
with tempfile.TemporaryDirectory() as tmp:
    fresh=P(tmp)
    for p in files: shutil.copyfile(p,fresh/p.name)
    assert not list(fresh.rglob('*.olean'))
    env=dict(os.environ,LEAN_PATH=str(fresh),LEAN_NUM_THREADS='2',LC_ALL='C.UTF-8')
    def go(label,args,expected=0):
        cmd=['lean',*args]
        print('RUN',' '.join(cmd),flush=True)
        z=subprocess.run(cmd,cwd=fresh,env=env,capture_output=True,text=True)
        output=z.stdout+z.stderr
        (dest/(label+'.log')).write_text(output)
        summary['commands'].append(dict(argv=cmd,exit_code=z.returncode,expected=expected,log=label+'.log'))
        print(label,z.returncode,flush=True)
        assert z.returncode==expected,output[:1000]
        if expected==0:
            assert not any(x in output for x in ('sorryAx','nativeDecide','declaration uses','warning:','error:'))
        return output
    ver=go('version',['--version'])
    assert 'version 4.20.0,' in ver and '77cfc4d1a4f6' in ver
    opts=['-t0','-DwarningAsError=true']
    logs={}
    for name in ['Bins','Certificate','Witness','Threshold']:
        logs[name]=go(name,[*opts,'-o',name+'.olean',name+'.lean'])
        assert (fresh/(name+'.olean')).stat().st_size>0
    axioms={
        'taylorA':[], 'taylorB':[], 'taylorC':[], 'taylorD':[], 'cover':[], 'exceptions':[],
        'noDecoder':['propext','Quot.sound'], 'decode_eq':['propext'], 'first42':['propext','Quot.sound']}
    for i,(name,deps) in enumerate(axioms.items()):
        msg="'Nova.R05."+name+"' "+('depends on axioms: ['+', '.join(deps)+']' if deps else 'does not depend on any axioms')
        assert msg in logs['Witness' if i<7 else 'Threshold'].splitlines(),msg
    assert len(logs['Witness'].splitlines())==7 and len(logs['Threshold'].splitlines())==2
    summary['dependencies']=axioms
    control=go('Checks',[*opts,'Checks.lean'])
    indices=[4150,6934,6863,7887,46,46,0,0]
    assert str(indices) in control.splitlines(), control[-300:]
    summary['decode_runtime']=indices
    wrong=go('WrongRow',[*opts,'WrongRow.lean'],1)
    assert 'is false' in wrong and 'decide' in wrong and 'decode' in wrong, wrong
    assert (fresh/'WrongRow.lean').read_text().splitlines()[-1].replace('11 = 2 :=','11 = 1 :=') in (fresh/'Checks.lean').read_text().splitlines()
    assert all(sha(fresh/p.name)==pins[p.name] for p in files)
summary['scope']='Local or Codespaces source recheck, diagnostics and controls. Conditional on the stated relations.'
summary['status']='PASS_SCOPED'
(dest/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print('PASS_SCOPED extra tests')
