"""Tabulate the precise paths checked by run/replay.py. Uses the included reference outputs.
Run after Tools/compare.py. The transcript is evidence of the native comparisons.
The hashes in this table are the pinned reference hashes, not separate captures of transient files.
"""
import csv,hashlib,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
names=[
('Curve','inputs/XXIII/data','isogeny.json'),
('Arb','inputs/XXIII/data','zeros512.tsv zeros1024.tsv'),
('Histories','inputs/XXIX/outputs','counts.csv counts.json fibers.csv'),
('Symbolic','inputs/XXX/review','fields.json'),
('Rational','inputs/XXX/review/result','codes.csv independent.json'),
('Lean source','proofs','Certificate.lean'),
('Integrated model','inputs/XXX/data','energy.csv resolution.json phase.json audit.json subset_inputs.json common.json common.csv sphere.json'),
('Preserved hashes','inputs/XXX/data','bindings.json'),
('Temporal and rounding','results','temporal.json sensitivity.json'),
('Arb refinement','results/spectral','fresh.tsv refined.csv summary.json')]
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['group','relative_path','kind','bytes','pinned_sha256','verification_path'])
for topic,folder,files in names:
    for name in files.split():
        path=f'run/{folder}/{name}'
        b=(root.parent/'code'/path).read_bytes()
        kind='retained input' if name=='bindings.json' else 'regenerated'
        w.writerow([topic,path,kind,len(b),hashlib.sha256(b).hexdigest(),'run/replay.py compare()'])
