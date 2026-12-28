#!/usr/bin/env python3
"""Audit an intact R06-A1 extraction. Write any redirected output outside the tree.

The default mode uses only the Python standard library and checks recorded runs.
--extra recompiles both R05 proof paths locally. --full also repeats the original
R04 finite numerical experiment locally. Neither mode contacts a remote host.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
R04 = ROOT / 'r04_evidence'
R05 = ROOT / 'r05_evidence'
def require(condition, message):
    if not condition:
        raise SystemExit(f'FAIL {message}')


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory(base):
    files = {}
    for p in base.rglob('*'):
        require(not p.is_symlink(), f'symlink {p}')
        if not p.is_dir():
            require(p.is_file(), f'non-file {p}')
            files[p.relative_to(base).as_posix()] = digest(p)
    return files


def manifest(p, pin=None):
    if pin:
        require(digest(p) == pin, f'manifest identity {p}')
    records = {}
    for line in p.read_text(encoding='utf-8').splitlines():
        h, sep, name = line.partition('  ')
        require(sep and re.fullmatch('[0-9a-f]{64}', h) and name and name not in records,
                f'malformed or duplicate entry {line}')
        path = Path(name)
        require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == name,
                f'noncanonical path {name}')
        records[name] = h
    return records


def compare_maps(actual, expected, label):
    for key in sorted(set(actual) | set(expected)):
        require(actual.get(key) == expected.get(key), f'{label} mismatch in {key}')


def verify_files():
    actual = inventory(ROOT)
    actual.pop('SHA256SUMS', None)
    compare_maps(actual, manifest(ROOT / 'SHA256SUMS'), 'R06 manifest')
    for base,name,pin in [(ROOT/'code/run','SHA256SUMS','44deffcad4da6094dee1f46dbc985dfc558a684f8a35f28b2d4350755ef0e7c7'),
                          (R05/'kit','INPUTS.sha256','179c07a271724a3cee1d56c9fb534d233e6991415435f8ab521bb1cc6d226025')]:
        derived=inventory(base)
        derived.pop(name)
        compare_maps(derived,manifest(base/name,pin),str(base.relative_to(ROOT)))
    return actual


def run(folder, *args, python=sys.executable):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
    for key in ('PYTHONPATH', 'PYTHONOPTIMIZE', 'LEAN_PATH'):
        env.pop(key, None)
    p = subprocess.run([python, '-B', *args], cwd=folder, env=env, stdout=subprocess.PIPE)
    if p.returncode:
        sys.stderr.buffer.write(p.stdout[-3000:])
        raise SystemExit(f'FAIL {args[0]} exited {p.returncode}')
    return p.stdout


def match(output, path):
    require(output == path.read_bytes(), f'byte comparison with {path.relative_to(ROOT)}')


def recorded():
    match(run(R04, 'Tools/compare.py'), R04 / 'Comparison/result.json')
    match(run(R04, 'Tools/map_results.py'), R04 / 'Comparison/files.csv')
    match((ROOT / 'results/local_two_workers.log').read_bytes(), R04 / 'Codespaces/full.log')
    print('PASS R04 stored two-host comparisons and two-worker transcript', flush=True)
    match(run(R05, 'compare.py'), R05 / 'comparison.json')
    match((ROOT / 'results/R05_Lean.log').read_bytes(), R05 / 'remote/official.log')
    print('PASS R05 stored three-way 29-line match and nine direct outputs', flush=True)

    for local, archived in [('replay.log','full.log'),('squeeze.json','squeeze.json'),('stats.json','stats.json')]:
        match((ROOT/'results/r06'/local).read_bytes(), R04/'Codespaces'/archived)
    audit = json.loads((ROOT/'results/PDF_audit.json').read_text(encoding='utf-8'))
    require(audit['revision']=='R06-A1' and audit['file']=='Paper_XXX_R06_A1_Final.pdf', 'PDF edition')
    require(audit['sha256']==digest(ROOT/audit['file']), 'PDF identity')
    match(run(ROOT,'manuscript/make_modules.py'),ROOT/'manuscript/modules.tex')
    print('PASS R06-A1 PDF identity, printed listings and stored local numerical replay', flush=True)


def recompile():
    match(run(ROOT, 'extra/verify.py'), R05 / 'remote/official.log')
    with tempfile.TemporaryDirectory(prefix='paper-xxx-') as tmp:
        direct = Path(tmp) / 'direct'
        require(not direct.resolve().is_relative_to(ROOT), 'set TMPDIR outside the extraction')
        match(run(R05 / 'kit', 'crosscheck.py', str(direct)), R05 / 'remote/direct.log')
        compare_maps(inventory(direct), inventory(R05 / 'remote/direct'), 'fresh Lean outputs')
    print('PASS fresh R05 local builds and both expected rejections', flush=True)
    match(run(ROOT,'tools/check_listings.py'),ROOT/'results/r06/print.log')
    print('PASS both typeset source listings compile and match the same diagnostics', flush=True)


def full_replay():
    # replay.py prints the interpreter basename. Use the same interpreter's
    # "python" alias, preserving the complete transcript without substitutions.
    py = Path(sys.executable).with_name('python')
    require(py.exists() and py.samefile(sys.executable), 'use a virtual environment with a python alias')
    folder = ROOT / 'code/run'
    match(run(folder, 'replay.py', '--workers', '2', python=str(py)), R04 / 'Codespaces/full.log')
    for tool, result in [('squeeze.py', 'squeeze.json'), ('audit_tables.py', 'stats.json')]:
        match(run(R04, 'Tools/' + tool, str(folder)), R04 / 'Codespaces' / result)
    print('PASS fresh R04 local numerical replay and both arithmetic audits', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extra', action='store_true', help='also rebuild R05 with Lean 4.20.0')
    parser.add_argument('--full', action='store_true', help='include --extra and replay R04 with Arb')
    args = parser.parse_args()
    require(__debug__, 'run Python without optimization')
    before = verify_files()
    print(f'PASS R06-A1 manifest ({len(before)} files) and inherited source identities', flush=True)
    recorded()
    if args.extra or args.full:
        recompile()
    if args.full:
        full_replay()
    compare_maps(verify_files(), before, 'post-run inventory')
    scope = 'full local replay' if args.full else 'local Lean replay' if args.extra else 'recorded evidence only'
    print(f'PASS_SCOPED {scope}')


if __name__ == '__main__':
    main()
