# Seven marks on 12 rulers

**The verified scope is 292.** The next target is 291. The lower bound is 270.

Start every ruler at zero. Take all positive differences between its
marks. Each of the 252 distances must occur exactly once across the
collection. Minimize the largest mark.

## Check a construction

Write a JSON object with a `rows` array of 12 rows. Each row contains
the six strictly increasing positive marks. Leave out the initial zero.
Optional string fields are `source`, `url` and `notes`. From the repository
root run

```sh
p=papers/difference-triangle-set-n12-k6
python3 -I -O "$p/verify.py" --self-test
python3 -I -O "$p/verify.py" --check-baseline "$p/data/fly_ctrl_n12_k6_s297.json"
python3 scripts/check_witness.py difference-triangle-set-n12-k6 candidate.json
```

## Constructions

The [original construction](data/fly_ctrl_n12_k6_s297.json) has scope 297.
[VerifyHash](https://doi.org/10.5281/zenodo.25500006) reduced the scope to
[295](submissions/verifyhash_295.json) on 21 December 2026. The archive gives 252 distinct distances, total length 3435.
Only the scope determines the score.

The [previous improvement](submissions/queelius_n12_k6.json) reached 294 with total length 3396, and the [current construction](submissions/queelius_2026_n12_k6_s292.json) reaches 292 with total length 3391.
Its search used the four exterior marks $0,a,d-b,d$ from
[Lian's project, §2](https://aixiv.online/pdf/2612.07819#page=2), allowing flexible outer gaps beyond $2n=24$ (here 1 through 19, 24, 26, 30, 33, 35). The four distances
$d,d-a,d-b,d-a-b$ across all rows cover 245 through 292.
After fixing four rows using low-collision sampling, the search enumerated options for the three
interior marks of each remaining row and ran damped belief-propagation-guided multi-restart exact cover. A second check used sums of
consecutive gaps. These restrictions apply only to the search.

## Lower bound

[Shearer, Table 1](https://doi.org/10.37236/1463), row 6, column 12, gives $m(12,6)\ge 270$.

## Source data

[Ten upper bounds, Table 1 and Appendix B](https://aixiv.online/pdf/2612.07819#page=4)
improved the scope 298 in [Shehadeh, Kingsford and Kschischang, Table I](https://arxiv.org/abs/2502.19517v2).
Pengfei Lian organized the project and GPT-6.3 Astra Persistent developed
its constructions. See the [disclosure](https://github.com/fly-ctrl/difference-triangle-bounds/blob/v1.0.0/DISCLOSURE.md).
The [v1.0.0 data](https://github.com/fly-ctrl/difference-triangle-bounds/blob/v1.0.0/finite/rulers/n12-k6.txt) are CC0. We dropped the row count and
leading zeros. Original file SHA-256
`af48e3c0f69b58212c7bddeb0958cd60feed13359779d9a80336ba62a11afb11`.

The [VerifyHash release](https://github.com/verifyhash/combinatorial-designs/releases/tag/v1.153.0)
contains `dts/dts_n12_k6_M295.json`. Its SHA-256 is
`2592f33b123ee87b4cedc103cf0769e28616f43fb603a78d8ce8eec0a64c5c00`. We checked the file against the release manifest,
removed the initial zeros and verified the positive marks.
The standalone verifier uses the [existing checker](../difference-triangle-set-n10-k5/verify.py)
with different parameters and pins.

### VerifyHash data license

```text
MIT License

Copyright (c) 2026 VerifyHash

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
