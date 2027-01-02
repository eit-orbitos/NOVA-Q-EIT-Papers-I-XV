# Sharp index thresholds for square-order recovery from a BSD quotient

Toni Mladenovski and Mihail Mladenski • NOVA Q / EIT • BSD research • Paper XXXIV • R05  
Independent researchers, Woodland Park, NJ 07424, USA. Correspondence to Toni Mladenovski at info@eitnetworks.org.  
Preprint DOI [10.5281/zenodo.25890997](https://doi.org/10.5281/zenodo.25890997). Both authors report equal contributions.

The extended preprint studies what a centered quotient can determine when its denominator includes an unknown subgroup index. For 46 elliptic curves the numerical calculations and finite index tests are linked to explicit conditional implications. Exact lower-order vanishing, finiteness of the Tate–Shafarevich group and the BSD formula remain distinct assumptions.

## Manuscripts

- [Full preprint](Paper_XXXIV_R05.pdf) • 57 pages and 105 cited entries. The appendices give the curve records, 144 relative products, height bounds, coefficient comparisons and the core Lean proof. [LaTeX source](Paper_XXXIV_R05.tex).
- [Concise manuscript](concise/main.pdf) • 14 pages and 17 cited entries. All eight theorems and the principal experiments are retained. [LaTeX source](concise/main.tex). This is an alternate presentation of the same preprint. No journal publication or acceptance is implied.

The two single-file sources use pdfLaTeX and standard TeX Live packages. Run pdfLaTeX three times on the selected file from its directory. Both sources are self-contained. No external figures are required.

## Online resources

1. [ESM_1.csv](ESM_1.csv) contains the 46 equations, prescribed Taylor orders, numerical enclosures and comparison fields. Read the decimal values as strings.
2. [ESM_2.zip](ESM_2.zip) contains the original analytic drivers, raw records, proof sources and baseline data. The first two files are unchanged from R04 to preserve their hashes.
3. [ESM_3.zip](ESM_3.zip) contains the new reproduction logs, cross-checks and control experiments. See its README before running code.
4. [SHA256SUMS](SHA256SUMS) covers the other files in this directory. Run `sha256sum -c SHA256SUMS` after extraction.

The additional 46 finite Lean checks supplement the original 504 named results. The two analytic routes share local PARI arithmetic. The separate count verifies 73,048 Dirichlet coefficients. This figure includes one unit coefficient per model. The controls leave the full BSD conjecture open.

## Version and rights

This version extends [R04](https://doi.org/10.5281/zenodo.25889663). The authors make the preprint text available under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) and their original software under [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/). Third-party materials retain their original terms.
