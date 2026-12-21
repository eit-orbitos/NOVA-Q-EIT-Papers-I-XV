"""Run the R01 technical supplement using its pinned Python packages."""
import subprocess,sys
from pathlib import Path
directory=Path(__file__).resolve().parent/'local_R01'
subprocess.run([sys.executable,'-B',str(directory/'replay.py'),*sys.argv[1:]],cwd=directory,check=True)
