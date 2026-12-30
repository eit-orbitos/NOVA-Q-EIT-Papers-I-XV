# Mordell–Weil Atlas V0.3.1 — Offline Gram interval viewer for 23,711 selected models

Toni Mladenovski and Mihail Mladenski

[**Download the offline viewer (ZIP)**](https://raw.githubusercontent.com/eit-orbitos/NOVA-Q-EIT-Papers-I-XV/main/viewer_v031/MW_Atlas_V031_Gram_900B.zip) · [Checksums](SHA256SUMS) · [V0.3.1 dataset](https://doi.org/10.5281/zenodo.25765277) · [All versions](https://doi.org/10.5281/zenodo.25701840) · [Tables and replay](../atlas_v031/README.md)

Extract the archive and open `MW_Atlas_V031_Gram_900B.html` in a browser with JavaScript enabled. The viewer works offline. The ZIP also includes instructions, attribution, the third-party license and the checksums of the extracted files.

- Select **Six additions** to see all six seven-point models on one page. Select any Gram matrix cell to inspect its exact bounds.
- Choose **250 billion** to restore the earlier 23,705 models. The default ceiling of **900 billion** includes the six additions. The largest reported conductor in the sample is 898,281,620,938.
- Use **Download JSON** to save one record. The export preserves the exact integer endpoints and shared denominator as strings.

This offline viewer adds six seven-point models to the 23,705 records in the V0.3 explorer. It displays the ordered rational points, Gram intervals and recorded height bounds for all 23,711 selected models. Users can filter by tuple length or reported conductor and export exact interval endpoints as JSON. The dataset is unchanged from DOI 10.5281/zenodo.25765277. The eight-point control remains outside the selection. The six additions support rank at least seven. The viewer makes no claim of exhaustive coverage, exact rank or full generation. AI assisted with coding and testing.

## Verification

Run `sha256sum -c SHA256SUMS` inside the extracted folder to verify the HTML, instructions and license. The standalone HTML has SHA-256 `35d12f592b14250bd316a0dc6d7606a5b8c41cf0163729cdf717331824c5e4c0`.

[Earlier V0.3 archive](../atlas_v03/Atlas_V03_Gram_250B.zip) · [V0.2 calculator](../calculator/README.md)

The historical data include selected and reorganized records derived from John E. Cremona’s ecdata. See https://github.com/JohnCremona/ecdata/tree/6fedd3ab463a70e52061ebc0b04832ad19fd2e01 for the original distribution. Its Artistic License 2.0 is included. See also Michael Rubinstein’s tables at the University of Waterloo, Paper X (10.5281/zenodo.25510928), Paper II (10.5281/zenodo.25699273) and Paper XIX (10.5281/zenodo.25659320).

© 2026 Toni Mladenovski and Mihail Mladenski. Original contributions are offered under CC BY-NC-ND 4.0 (https://creativecommons.org/licenses/by-nc-nd/4.0/). Third-party terms remain unchanged. The authors request no AI training without their written permission. This request adds no conditions to the Creative Commons license.
