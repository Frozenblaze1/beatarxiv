# Seven marks on 14 rulers

**The verified scope is 342.** The next target is 341. The lower bound is 315.

Start every ruler at zero. Take all positive differences between its
marks. Each of the 294 distances must occur exactly once across the
collection. Minimize the largest mark.

## Check a construction

Write a JSON object with a `rows` array of 14 rows. Each row contains
the six strictly increasing positive marks. Leave out the initial zero.
Optional string fields are `source`, `url` and `notes`. From the repository
root run

```sh
p=papers/difference-triangle-set-n14-k6
python3 -I -O "$p/verify.py" --self-test
python3 -I -O "$p/verify.py" --check-baseline "$p/data/fly_ctrl_n14_k6_s349.json"
python3 scripts/check_witness.py difference-triangle-set-n14-k6 candidate.json
```

## Constructions

The [original construction](data/fly_ctrl_n14_k6_s349.json) has scope 349.
[VerifyHash](https://doi.org/10.5281/zenodo.25498386) reduced the scope to
[348](submissions/verifyhash_348.json) on 21 December 2026. The archive gives 294 distinct distances, total length 4689.
Only the scope determines the score.

Previous improvements reached [345](submissions/queelius_n14_k6.json) (total length 4648) and [343](submissions/queelius_2026_n14_k6_s343.json) (total length 4632), and the [current construction](submissions/queelius_2026_n14_k6_s342.json) reaches 342 with total length 4618.
Its search used the four exterior marks $0,a,d-b,d$ from
[Lian's project, §2](https://aixiv.online/pdf/2612.07819#page=2), shifting the 343-scope exterior frame down by one (outer gaps 1 through 26, 38, 41). The four distances
$d,d-a,d-b,d-a-b$ across all rows cover 287 through 342.
After fixing five rows using low-collision sampling, the search enumerated options for the three
interior marks of each remaining row and ran damped belief-propagation-guided multi-restart exact cover. A second check used sums of
consecutive gaps. These restrictions apply only to the search.

## Lower bound

[Shearer, Table 1](https://doi.org/10.37236/1463), row 6, column 14, gives $m(14,6)\ge 315$.

## Source data

[Ten upper bounds, Table 1 and Appendix B](https://aixiv.online/pdf/2612.07819#page=4)
improved the scope 351 in [Shehadeh, Kingsford and Kschischang, Table I](https://arxiv.org/abs/2502.19517v2).
Pengfei Lian organized the project and GPT-6.3 Astra Persistent developed
its constructions. See the [disclosure](https://github.com/fly-ctrl/difference-triangle-bounds/blob/v1.0.0/DISCLOSURE.md).
The [v1.0.0 data](https://github.com/fly-ctrl/difference-triangle-bounds/blob/v1.0.0/finite/rulers/n14-k6.txt) are CC0. We dropped the row count and
leading zeros. Original file SHA-256
`027ccb8222e1fbb3bfa05fb29f3a2932fbb2689a911f343971fec98eaf8463dd`.

The [VerifyHash release](https://github.com/verifyhash/combinatorial-designs/releases/tag/v1.151.0)
contains `dts/dts_n14_k6_M348.json`. Its SHA-256 is
`83b3309d8d38b48c7330a3eb7a1213fea5da5ce63e00dc3571fb95567d2446f7`. We checked the file against the release manifest,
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
