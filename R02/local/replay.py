#!/usr/bin/env python3
"""Verify the complete edition locally. Python 3.11+."""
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
from collections import Counter
import json
from runpy import run_path
import re
cli = argparse.ArgumentParser(description="Arithmetic supplement R02")
cli.add_argument("--integrity", action="store_true", help="only check the complete manifest")
cli.add_argument("--ray", action="store_true", help="add exhaustive ray checks at 11")
cli.add_argument("--products", action="store_true", help="add the eight product computations and both 13 audits")
cli.add_argument("--native", action="store_true", help="add the first-layer computation for 234446.a1")
cli.add_argument("--full", action="store_true", help="add all of the above computations")
args = cli.parse_args()
if args.integrity:
    require(not (args.products or args.native or args.full or args.ray), "choose integrity only or computation")
    sys.exit(0)


def load(name):
    return json.loads((root/name).read_text(encoding="utf8"))


def run(source, target, native=False):
    s = root/source
    cmd = [sys.executable] + ([] if native else ['-I']) + ['-B',s.name]
    data = subprocess.check_output(cmd,cwd=s.parent).replace(b'\r\n',b'\n')
    require(data == (s.parent/target).read_bytes(), source+' output mismatch')
    print('PASS.',source,flush=True)
    return data


def project():
    program = run_path(str(root/'units/project.py'))
    cases = program['cases']
    records = load('units/products.json')
    require(len(records)==len(cases)==8, 'eight finite field witnesses expected')
    require(Counter(r['p'] for r in records)=={11:2,13:2,17:2,19:2}, 'two witnesses for each prime')
    require(len(set(r['q'] for r in records))==8, 'distinct auxiliary fields')
    first = load('thirteen_cm/check13.json')['cases']
    second = (root/'check13audit/checked13.txt').read_text(encoding="utf8").splitlines()
    require(len(first)==2 and len(second)==26, '13 receipts')
    total = 0
    for i,(case,r) in enumerate(zip(cases,records,strict=True)):
        p,q=case[:2]
        require((p,q)==(r['p'],r['q']) and r['auxiliary']==(17 if p==13 else 13), 'field or polynomial')
        program['check_case'](case)
        rows=r['products']
        require([row[0] for row in rows]==list(range(1,p**2 if p%3==2 else p)),'product labels')
        require(all(c==(7776 if p==11 else 933120) and 0<v<q for t,c,v in rows),'counts or values')
        require(sum(c for t,c,v in rows)==r['rows'],'entry count')
        total+=r['rows']
        value=1
        weights=[]
        for t,c,v in rows:
            w=program['weight'](p,t)
            weights.append(w)
            value=value*pow(v,w,q)%q
        require(sum(weights)%p**3==0,'constant term')
        powers=[pow(value,(q-1)//p**j,q) for j in [1,2,3]]
        require(value==r['projection'] and powers==r['residues'],'projection or power test')
        require(powers[:2]==[1,1] and powers[2]!=1 and pow(powers[2],p,q)==1,'nonidentity third power test')
        if p==13:
            a=next(row for row in first if row['q']==q)
            require(a['product']==value and a['reductions']==powers and a['counts']==[x[1] for x in rows],'paired 13 replay')
            offset=(i-2)*13
            for j,row in enumerate(rows):
                require(list(map(int,re.findall('[0-9]+',second[offset+j])))==row+[weights[j]],'individual 13 products')
            require(list(map(int,re.findall('[0-9]+',second[offset+12])))==[i,q,value]+powers,'summary 13')
        print('PASS. Residue projection',p,q,powers[2],flush=True)
    require(total==595330560,'total field terms')
    print('PASS. Eight projections checked from archived label products covering',total,'terms.',flush=True)


def independent13():
    raw=run('check13audit/ward.py','poly.txt')
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'verify13'
        source=root/'check13audit/verify13.cpp'
        subprocess.run(['g++','-O3','-std=c++17',str(source),'-o',str(exe)],check=True)
        result=subprocess.check_output([str(exe)],input=raw).replace(b'\r\n',b'\n')
        require(result==(source.parent/'checked13.txt').read_bytes(),'13 audit mismatch')
        print('PASS. check13audit/verify13.cpp',flush=True)


run('eleven_strict/check11.py','check11.json')
run('eleven_strict/check13.py','check13.json')
run('strict1719/check1719.py','check1719.json')
project()
data=load('ordinary2/extra.json')['checks']
require([r['prime'] for r in data]==[47,53,59,61,67,71,73,79,83,89,97], 'first layer primes')
require(all(r['residues'][:4]==[0]*4 and 0<r['residues'][4]<r['prime'] for r in data),'first layer residues')
print('PASS. Eleven archived first-layer rows checked for order four.',flush=True)
if args.ray or args.full:
    run('eleven_ray/ray11.py','ray11.json')
    run('eleven_cm/check_character.py','check_character.log')
if args.products or args.full:
    run('units/project.py','products.json')
    run('thirteen_cm/check13.py','check13.json')
    independent13()
if args.native or args.full:
    run('ordinary2/extra.py','extra.json',native=True)
print('PASS. Requested finite checks reproduced. The mathematical deductions require separate review.')
