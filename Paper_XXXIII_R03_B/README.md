# Witness Recovery from Summaries and Typed Certificate Verification for SAT

**NOVA Q / EIT · Paper XXXIII · R03-B · 30 December 2026**

[Toni Mladenovski](https://orcid.org/0009-0009-8343-662X) and Mihail Mladenski

[Zenodo preprint and supporting files](https://doi.org/10.5281/zenodo.25810057) · DOI `10.5281/zenodo.25810057`

A summary can preserve a SAT decision while losing the information needed to recover a satisfying assignment. We characterize when a single answer works for all records sharing a summary, derive the exact supplementary bit cost for finite inputs and separate decision, witness recovery and record replay with three examples.

## Hologram poster

[Two-QR edition with the PDF, both PNGs and SHA-256 checksums](poster/2QR/) · [DOI 10.5281/zenodo.25821333](https://doi.org/10.5281/zenodo.25821333)

[First edition with the PDF, PNG and SHA-256 checksums](poster/) · [Poster DOI 10.5281/zenodo.25820923](https://doi.org/10.5281/zenodo.25820923)

## Files

- [Preprint and general-CNF supplement](Paper_XXXIII_R03-B_01_Witness_Recovery.zip)
- [JavaScript checks and finite SAT evidence](Paper_XXXIII_R03-B_03_Finite_SAT_Checks.zip)
- [SHA-256 checksums for both ZIP archives](Paper_XXXIII_R03-B_ZIP_SHA256SUMS.txt)

## Reproduce the finite checks

Download all three files into an empty directory. With Node.js, unzip and sha256sum installed, run the following commands there.

```sh
sha256sum -c Paper_XXXIII_R03-B_ZIP_SHA256SUMS.txt
unzip Paper_XXXIII_R03-B_01_Witness_Recovery.zip
unzip Paper_XXXIII_R03-B_03_Finite_SAT_Checks.zip
sha256sum -c Paper_XXXIII_R03-B_01_Witness_Recovery_SHA256SUMS.txt
sha256sum -c Paper_XXXIII_R03-B_03_Finite_SAT_Checks_SHA256SUMS.txt
node Paper_XXXIII_R03-B_03_Finite_SAT_Checks.js
```

The expected bit counts are 0 for a decision, 1 for a witness and 2 for record identity. The script checks 4,096 signings and five unsatisfiable subformulas with 38 truth-table rows and 16 clause deletions.

The checks cover the finite examples printed in the paper and supplement. Verifying their source clause positions would require the original DIMACS inputs. Those inputs, the Lean and Python sources and the underlying archive tables are outside this release. The results establish neither a general efficient SAT algorithm nor a separation of complexity classes.

See [LICENSE.md](LICENSE.md) for the terms that apply to each file.
