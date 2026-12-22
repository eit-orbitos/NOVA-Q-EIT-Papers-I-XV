# Papers XVI and XVII · R02

Toni Mladenovski ([ORCID 0009-0009-8343-662X](https://orcid.org/0009-0009-8343-662X)) and Mihail Mladenski · 21 December 2026 · CC BY-NC-ND 4.0

| Preprint | English | Македонски |
|---|---|---|
| XVI · Local calculations | [PDF](papers/BSD_XVI_R02_EN.pdf) · [LaTeX](papers/BSD_XVI_R02_EN.tex) · [DOI 10.5281/zenodo.25534598](https://doi.org/10.5281/zenodo.25534598) · [BibTeX](Paper_XVI.bib) | [PDF](papers/BSD_XVI_R02_MK.pdf) · [LaTeX](papers/BSD_XVI_R02_MK.tex) |
| XVII · Isogeny classes and the leading coefficient | [PDF](papers/BSD_XVII_R02_EN.pdf) · [LaTeX](papers/BSD_XVII_R02_EN.tex) · [DOI 10.5281/zenodo.25536015](https://doi.org/10.5281/zenodo.25536015) · [BibTeX](Paper_XVII.bib) | [PDF](papers/BSD_XVII_R02_MK.pdf) · [LaTeX](papers/BSD_XVII_R02_MK.tex) |

These two preprints continue [Papers I–XV, Atlas V0.2 and R01](https://doi.org/10.5281/zenodo.25505520). For the manuscript-only copy, the [original review package](EIT_Papers_XVI_XVII_REVIEW_PACK.zip) contains four PDFs, two English LaTeX sources and the [license](LICENSE.txt). The full repository also provides the Macedonian sources, logs and replay programs.

See the [authors’ permissions notice](../AUTHORS_NOTICE.txt) regarding modifications, commercial use and AI training.

## What was proved or assumed

Paper XVI separates the strict kernel at 11 from the full Selmer group. Under the stated arithmetic comparisons their dimensions are two and three. The rank-four calculation yields an algebraic lower bound of four, an analytic upper bound of four and an interval containing zero for the second derivative. An external rank equality is invoked only for the exact analytic order. The interval alone does not prove exact vanishing.

Paper XVII defines the arithmetic volume on isogeny classes under finiteness. Its finiteness criterion assumes an integral height condition, an independent Selmer comparison and bounds at exceptional primes. Its leading-coefficient criterion needs both analytic and arithmetic calibrations. No proof of universal strong BSD is claimed.

## Резултати и претпоставки

Труд XVI го издвојува строгото јадро кај 11 и ги наведува споредбите од кои зависи заклучокот за примарната компонента. Пресметката со Arb дава строга горна граница за апсолутната вредност на вториот извод. За точниот аналитички ранг се користи надворешна еднаквост на ранговите.

Труд XVII го пренесува аритметичкиот волумен низ изогениската класа. Теоремите за конечноста и за водечкиот коефициент се условни. Потребна е независна проверка на аритметичките претпоставки.

## Reproduction

Run the R02 commands from the folder containing this note in a separate Python 3.12 environment with python-flint 0.9.0, cypari 2.5.7, PARI 2.15.4 and a C++17 compiler for the extended replay. Install dependencies outside the extracted tree. The logs record calculations from this edition. Run each script in a separate process.

    sha256sum -c SHA256SUMS.txt
    python3 -I -B rank4.py
    python3 -B arb2.py
    python3 -B replay_gp.py
    python3 -I -B check11_alt.py
    python3 -B check_gap.py
    python3 -B local/replay.py --full

The full replay recomputes the eight unit projections with 595,330,560 terms and checks the first-layer coefficients for eleven primes. The independent calculation at 11 uses different enumeration and division-polynomial routines. The integer calculation bounds the fourth derivative of the completed function. The separate Arb calculation bounds the ordinary second derivative, with the central error retained. The gap test uses synthetic rational inputs.

The full edition includes the atlas and the first fifteen papers. For the two catalog checks below, place this R02 folder beside the atlas folder of the full edition.

    python3 -I -B check_classes.py
    python3 -I -B ../atlas/verify_index.py

The GitHub repository includes the original tables and their [third-party notices](../atlas/ecdata-LICENSE.txt). To typeset the English manuscripts use pdfLaTeX with mathpazo. Use XeLaTeX with Noto Serif, Noto Sans and DejaVu Sans Mono for Macedonian. Compile twice into an external build directory. The scientific arguments and applications of cited theorems require human review.

The authors used AI assistance for drafting, bilingual translation, computing and checking the manuscripts. The source files, finite checks and external mathematical inputs are documented separately.
