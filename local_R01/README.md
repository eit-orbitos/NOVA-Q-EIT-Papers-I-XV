# Local calculations toward BSD · R01

Toni Mladenovski and Mihail Mladenski · 21 December 2026

The English report `EIT_BSD_Local_R01_EN.pdf` presents the arguments and references. The Macedonian summary is `EIT_BSD_Local_R01_MK.pdf`. Both include corresponding TeX sources. To typeset the reports, copy the sources to a separate build directory and run pdfLaTeX for English and XeLaTeX with DejaVu fonts for Macedonian. Keep generated build files outside this directory so that the manifest can verify the file list.

## Reproduce the checks

Run these commands from this directory. The recorded environment used Python 3.12 and the packages in `requirements.txt`. The recorded cypari distribution includes PARI 2.15.4. The extended run requires g++ with C++17 support.

    python3 -B replay.py --integrity
    python3 -B replay.py
    python3 -B replay.py --cpp

The first command checks every listed file against `SHA256SUMS.txt` and verifies the file list. The second also runs the finite and analytic checks offline, comparing output with the stored records. The third adds an alternative implementation of the split-prime point counts. Floating-point presentation may vary on other builds. Investigate any difference before changing a reference file.

## Findings and scope

- For the curve pair at t = 2, `local.py` and the two number-field calculations support exclusions at 5 and 7. The proof uses point fields of degrees 24 and 12. See `cmreview/PROOF.md` and pages 2–4 of the English report. The quantities 225 and 1323 are ratios of a class number to a unit index. The arguments determine the required prime valuations and make no claim about the entire class number. At 11, `eleven.py` records an irreducible degree-120 polynomial and local data. R01 leaves the class group upper bound open.
- For 234446.a1, read `rankreview/PROOF.md` together with `kato_audit/proof.md`. The primary-group argument in R01 covers exactly the primes from 5 through 43. It does not compute the order of vanishing of the complex L-function. A preprint by D. Bhattacharjee reports a larger range. Its data and conclusions are not used here.

The arithmetic depends on the named theorems and software. Replaying these scripts and internal cross-checks does not replace an independent proof review. Neither the global finiteness of Sha nor the exact complex leading coefficient for all curves is concluded.

## Terms

The authors offer the original manuscripts, documentation, data and verification software in this edition under CC BY-NC-ND 4.0. Earlier license grants remain in effect. Third-party materials retain their own terms. See [licensing terms](../LICENSE.txt).
