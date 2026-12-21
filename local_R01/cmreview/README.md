# Class number check for the specialization at t = 2

Read PROOF.md for the argument and the role of each script. Run **python3 -B verify5.py** from this folder with Python 3.12, cypari 2.5.7 (PARI 2.15.4) and python-flint 0.9.0. The verification reads units8.json and units24.json. It checks field and unit witnesses, performs exact finite-prime calculations and encloses a class number quotient by Arb arithmetic. Compare its output with verify5.log. The exact numerical enclosures may differ marginally with software version.

The optional unitgen.py discovered the unit witnesses. Run it only in a separate scratch directory, as it writes new JSON files. Changing the order or basis of the units can change the files while leaving their mathematical role unchanged. The proof verifier uses a fully certified class group on the smaller degree-eight field and accepts no candidate class group for the degree-24 field. It instead checks the witnesses and obtains the exact 5-adic valuation via the residue computation.

An exploratory degree-24 bnfinit calculation predicted class group invariants 15, 15. A direct attempt at bnfcertify with flag 1 was stopped at its time limit, with a Zimmert bound exceeding 6 × 10²⁵. Neither result is a premise of this proof.
