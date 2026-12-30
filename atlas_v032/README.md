# Mordell–Weil Atlas V0.3.2 — Six exact rank-seven bases in 23,711 selected models

**Toni Mladenovski and Mihail Mladenski** · NOVA Q / EIT · 30 December 2026

[Version DOI](https://doi.org/10.5281/zenodo.25778260) · [All versions](https://doi.org/10.5281/zenodo.25701840) · [V0.3.1](https://doi.org/10.5281/zenodo.25765277) · [Six models](tables/six_additions.csv) · [Basis coordinates](tables/six_bases.json)

[**Download both offline viewers, tables and evidence (ZIP)**](https://raw.githubusercontent.com/eit-orbitos/NOVA-Q-EIT-Papers-I-XV/main/atlas_v032/Atlas_V032_Public.zip) · [SHA-256](Atlas_V032_Public.zip.sha256) · [Само македонскиот HTML](https://raw.githubusercontent.com/eit-orbitos/NOVA-Q-EIT-Papers-I-XV/main/atlas_v032/Atlas_V032.html)

The English HTML file and the complete internal checksum manifest are in the ZIP. Run the commands below in the extracted copy. Use the separate files here for browsing.

## Open offline

Extract the ZIP. Open **Atlas_V032.html** for Macedonian or **MW_Atlas_V032_Gram_900B.html** for English in a modern browser with JavaScript enabled. Each file contains its own data. The English viewer shows the Gram matrices and exports individual records to JSON. Search for `536670340706` to examine the one rank-seven case with the threshold between V and H.

**Македонски** · Отпакувај го ZIP-пакетот и отвори ја датотеката **Atlas_V032.html** во прелистувач. Избери ги шесте модели од ранг 7 или пребарај по ознаката на моделот. Податоците се вградени во датотеката и работат без интернет.

## What changed

The 23,705 earlier rows remain byte-identical. The last six records now give full bases of exact algebraic rank seven over the rationals. Four first points changed. The determinant of the original subgroup is divided by the square of its index to obtain the regulator. The last two bases already had index one.

| Reported conductor | Earlier index | Final index | First point in V0.3.2 | Threshold class |
| ---: | ---: | ---: | ---: | --- |
| 382623908456 | 3 | 1 | (82, −278) | below |
| 536670340706 | 3 | 1 | (64, 88) | split |
| 814434447535 | 3 | 1 | (121, 197) | below |
| 858426129202 | 9 | 1 | (168, −226) | below |
| 896913586322 | 1 | 1 | (−154, 480) | below |
| 898281620938 | 1 | 1 | (−37, 1117) | below |

Only selected integral models with reported conductor below 900 billion enter the count. The rank-eight control at 249649566346838 is separate. The six updated ranks concern the algebraic groups of these six curves. Earlier rank bounds retain their scope. Analytic ranks, completeness of the conductor range and the general BSD identity remain open here.

## Verify and reproduce

Run these commands inside the extracted folder. Node.js 18 or newer suffices for the verification script.

```sh
sha256sum -c SHA256SUMS
node verify.mjs
```

The verifier checks the data digests, unchanged prefixes, all 71,290 Atlas points on their curves, the two viewer datasets, five tripling identities, corrected measurements, witness rows and the binding to the archived native results. The 2,650 odd-prime witness rows include the separate control. See `RELEASE_CHECKS.json` for the release checks and `SCHEMA.md` for field definitions.

The archived SageMath 10.10 and PARI/GP 2.17.4 runs give matching rank bounds and index one on the final bases. The release checks reuse those outputs and the Arb intervals. For a fresh calculation follow `native/README.md` and the files under `proof/`. Earlier failures in that directory describe the original subgroups. Work on a copy when rerunning scripts that regenerate logs. For example, run `python3 -IB verify.py` inside `proof/odd/`. To rebuild the Macedonian viewer with Python 3.11 or newer, run `python3 -B build_viewer.py . rebuilt.html` from the extracted folder with a new output filename.

This public edition preserves the source data tables, evidence and scripts. It supplies two public viewers and omits internal working archives and administrative material. The original deposit and this distribution have separate checksums.

© 2026 Toni Mladenovski and Mihail Mladenski. Original contributions follow [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Third-party terms remain in force. See `source_audit/notices/` for provenance and the ecdata license. AI tools assisted with implementation, testing and documentation.
