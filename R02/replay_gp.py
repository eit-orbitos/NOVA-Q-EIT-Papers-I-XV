"""Use cypari as an embedded GP interpreter, one complete command per line."""
from cypari import pari
from pathlib import Path
pari.allocatemem(2**27,2**30,silent=True)
for line in (Path(__file__).with_name("bounds.gp")).read_text().splitlines():
    if line.strip() and not line.startswith(chr(92)*2):
        pari(line)
