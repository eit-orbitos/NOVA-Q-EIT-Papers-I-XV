# Mordell–Weil Atlas V0.2 — Offline BSD Calculator for 23,661 Elliptic Curve Models

Toni Mladenovski and Mihail Mladenski · NOVA Q / EIT Research Series

[Download the offline calculator](../downloads/03_BSD_Atlas_Calculator.zip) · [Paper X](https://doi.org/10.5281/zenodo.25510928) · [Atlas tables](../atlas/README.md)

[Software DOI 10.5281/zenodo.25511563](https://doi.org/10.5281/zenodo.25511563)

## Cite the software

Toni Mladenovski and Mihail Mladenski (2026). *Mordell–Weil Atlas V0.2 — Offline BSD Calculator for 23,661 Elliptic Curve Models* (V0.2) [Software]. Zenodo. https://doi.org/10.5281/zenodo.25511563

## Look up a curve

Extract the ZIP and open `calculator/Atlas_Calculator.html` in a modern browser. The data are embedded in the file, so it works offline. No installation is required for the browser calculator.

1. Enter a model label such as `234446.a1`, a conductor such as `234446`, or a recorded class such as `5077a`.
2. Select **Find model** and choose a result if several match.
3. Compare the two stored ratios. Change a numerical input to see its effect on the displayed quotient. **Restore row** restores the five original inputs.

For example, search for `5077.a1`. Doubling the regulator halves the displayed quotient. The archived ratios remain unchanged.

## Coverage

The calculator covers all 23,661 selected models in the V0.2 atlas. They represent 22,049 recorded isogeny classes and 20,568 distinct conductors. The extension above the original cutoff is a partial sample.

| Conductor range | Recorded rank 3 | Recorded rank 4 | Models |
|---|---:|---:|---:|
| N < 500,000 | 9,487 | 1 | 9,488 |
| 500,000 ≤ N < 1,000,000 | 14,153 | 20 | 14,173 |
| Total | 23,640 | 21 | 23,661 |

## Interpreting the numerical result

The calculator uses the recorded rank $r$ and displays

$$Q_r = \frac{L^{(r)}(E,1)\,t^2}{r!\,\Omega\,C\,R}.$$

Here $t$ is the torsion order, $\Omega$ is the real period over all real components, $C$ is the product of Tamagawa numbers and $R$ is the stored regulator input. The archived values already incorporate the recorded index corrections.

The browser uses rounded JavaScript numbers for the editable calculation. The two stored estimates retain their original decimal strings. Changing an input tests sensitivity only. The program does not recompute the rank or the L-function. Agreement near one does not establish the BSD formula or determine the order of the Tate–Shafarevich group.

## Python examples

The separate Python 3.11+ companion uses the standard library. From the extracted folder run

```sh
python3 -I -B calculator/bsd_6d_solver.py
```

Compare the output with [examples.json](examples.json). The script covers four fixed examples from Paper XIV and a numerical regulator check for `5077.a1`. The browser calculator contains the full atlas selection.

## Integrity and sources

SHA-256 of `03_BSD_Atlas_Calculator.zip`

```text
51ae8c0f8006a5be729e45e1e88efe98f95f5f017d9cd78ebb46cd9cac65957e
```

The [atlas documentation](../atlas/README.md#sources-and-preparation) identifies the sources, including John Cremona’s ecdata and Michael Rubinstein’s tables. The authors’ original contributions are distributed under [CC BY-NC-ND 4.0](../LICENSE.txt). Third-party terms, including the [ecdata license](../atlas/ecdata-LICENSE.txt), remain in effect.
