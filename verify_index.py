"""Run the finite identification audit alone."""
import subprocess,sys
from pathlib import Path
subprocess.run([sys.executable,'-I','-B',str(Path(__file__).resolve().parent/'atlas'/'verify_index.py')],check=True)
