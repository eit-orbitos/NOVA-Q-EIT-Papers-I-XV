# Elliptic units and finite Selmer bounds in two examples

**Toni Mladenovski and Mihail Mladenski**  
NOVA Q / EIT · Local study R02 · 21 December 2026 · Computational supplement to Paper XVI

## Scope

The English manuscript and its technical notes study two separate arithmetic questions. This supplement records the calculations and the proposed arguments for a finite list of primes. Independent mathematical review remains open. These checks leave the general Birch and Swinnerton-Dyer conjecture, finiteness of the full Tate–Shafarevich groups and exact vanishing of the second derivative for 234446.a1 unresolved.

| Curve | Primes covered here | Method |
|---|---|---|
| The specialization at t = 2, F given by y² = x³ + 13860² | 11, 13, 17, 19 | Strict Selmer comparison and projections of elliptic units |
| 234446.a1, given by y² + xy = x³ − x² − 79x + 289 | 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97 | First-layer modular symbols and Fitting ideals |

The specialization uses the rank-three result from Papers VII and IX. Its degree-three companion has the same primary conclusions at the four indicated primes. For the second curve, the range includes supersingular reduction at 59. Each group-theoretic inference requires the stated hypotheses and theorem dependencies in addition to the finite calculations.

## Reproduction

Extract the entire archive. Keep the reference directory unchanged. From that directory use Python 3.11 or later for the basic checks.

    python3 -I -B replay.py --integrity
    python3 -I -B replay.py

The first command checks every file against SHA256SUMS.txt. Check the detached ZIP digest separately to authenticate the manifest against a trusted copy of the digest. The default run also recomputes the local arithmetic, validates the eight auxiliary field inputs and rebuilds each projection from the stored products. It checks the two independent sets of results at 13 against the primary products and checks the order of the eleven stored residue rows. The default run uses the Python standard library.

For complete reproduction, use Python 3.12 with the versions in requirements.txt, plus GNU g++ with C++17, unsigned 128-bit integers and OpenMP. Install dependencies in a separate environment outside the reference directory. The programs use local data and create the compiled programs only in temporary directories.

    python3 -B replay.py --full

The additional checks may also be requested individually or together.

| Option | Additional work |
|---|---|
| --ray | Recheck the 11-character by two procedures, including all 933,120 ray classes. |
| --products | Recompute all eight C++ field products and run both alternative calculations at 13. |
| --native | Regenerate 15,054,400 Fourier coefficients and recompute the eleven first-layer tests with cypari and python-flint. |

The primary product run uses up to five workers. The native calculation may require several gigabytes of memory. Progress from the numerical programs can appear on standard error. A nonzero exit code means a requested check did not complete successfully. Archived receipts are compared byte for byte after normalizing line endings. The mathematical implications of these receipts require separate review.

## Evidence map

- **eleven_strict** and **strict1719** contain the local matrices and the strict Selmer and class group comparisons. Statements marked open or uncomputed inside the local scripts describe their limited scope. The elliptic-unit computations supply additional evidence in separate stages.
- **eleven_ray** and **eleven_cm** check the ray character at 11. **eleven_theory** explains the unit index argument. **thirteen_cm** gives a split-prime proof and a paired-point calculation. **check13audit** uses a second recurrence for the division polynomial and a traversal of the ray group.
- **units** contains the primary product algorithm and complete label products. The auxiliary model Y² = X³ + 16 is used to evaluate the elliptic units. It is separate from the specialization whose Selmer group is under study.
- **ordinary2** contains the argument, code, residues and grid digests for 234446.a1. The name of the folder is historical. Its eleven tests include 59.

The two witnesses for each prime contribute the following terms to the primary calculation.

| p | Terms per field | Terms in both fields |
|---:|---:|---:|
| 11 | 933,120 | 1,866,240 |
| 13 | 11,197,440 | 22,394,880 |
| 17 | 268,738,560 | 537,477,120 |
| 19 | 16,796,160 | 33,592,320 |
| **Total** | | **595,330,560** |

For each field, the first two power tests return 1 and the third gives a nonidentity element of order p. The third value is the obstruction to divisibility by the cube of p after projection. The first two tests alone cannot establish global divisibility. Neither the number of terms nor the two field witnesses constitute a count of independent curves.
