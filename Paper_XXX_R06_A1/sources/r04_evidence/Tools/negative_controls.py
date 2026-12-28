"""Local tests of rejection. Original files are only read.
python -B negative_controls.py PATH_TO_RUN
"""
from pathlib import Path
import sys, shutil, tempfile, subprocess, json
if not __debug__: raise SystemExit('Assertions required')
root=Path(sys.argv[1]).resolve()
out=[]
def reject(args,matcher,what):
 p=subprocess.run([sys.executable,*args],capture_output=True,text=True)
 message=p.stderr.strip().splitlines()[-1] if p.stderr else ''
 assert p.returncode==1 and matcher in message, (p.returncode,message)
 out.append({'control':what,'code':p.returncode,'reported':message,'expected_rejection':True})
with tempfile.TemporaryDirectory() as t:
 temp=Path(t)
 copy=temp/'run'
 shutil.copytree(root,copy)
 table=copy/'inputs'/'XXX'/'review'/'result'/'codes.csv'
 s=table.read_bytes()
 pos=s.index(b'\n')+1
 assert s[pos:pos+2]==b'1,'
 table.write_bytes(s[:pos]+b'2'+s[pos+1:])
 reject(['-B',copy/'replay.py'],'Manifest differs','Single byte change in a copy of codes.csv')
 reject(['-B',copy/'proofs'/'generate.py',table],'unexpected codes.csv digest','Direct call to the generator with the changed CSV')
 reject(['-B','-O',root/'replay.py'],'Enable assertions','Run with Python assertions disabled')
 bad=temp/'badreadings.csv'
 bad.write_text('13,0,1\n')
 reject(['-B',root/'experiments'/'readings.py',bad],'AssertionError','Invalid first readout for label zero')
print(json.dumps(out,indent=2))
