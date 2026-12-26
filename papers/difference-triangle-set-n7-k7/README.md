# Eight marks on 7 rulers

**The verified scope is 242.** The next target is 241. The lower bound is 217.

Start every ruler at zero. Take all positive differences between its
marks. Each of the 196 distances must occur exactly once across the
collection. Minimize the largest mark.

## Check a construction

Write a JSON object with a `rows` array of 7 rows. Each row contains
the seven strictly increasing positive marks. Leave out the initial zero.
Optional string fields are `source`, `url` and `notes`. From the repository
root run

```sh
p=papers/difference-triangle-set-n7-k7
python3 -I -O "$p/verify.py" --self-test
python3 -I -O "$p/verify.py" --check-baseline "$p/data/ssk_n7_k7_s249.json"
python3 scripts/check_witness.py difference-triangle-set-n7-k7 candidate.json
```

## Constructions

The [original construction](data/ssk_n7_k7_s249.json) has scope 249.
[VerifyHash](https://doi.org/10.5281/zenodo.25501865) reduced the scope to
[244](submissions/verifyhash_244.json) on 21 December 2026. The archive gives 196 distinct distances, total length 1654.
Only the scope determines the score.

The [new construction](submissions/queelius_n7_k7.json) reaches 242 with total length 1652.
Its search used the four exterior marks $0,a,d-b,d$ from
[Lian's project, §2](https://aixiv.online/pdf/2612.07819#page=2).
The outer gaps cover 1 through 14. The four distances
$d,d-a,d-b,d-a-b$ across all rows cover 215 through 242.
After fixing some rows, the search enumerated options for the four
interior marks of each remaining row. It tried the row with the fewest
options and removed conflicting choices. A second check used sums of
consecutive gaps. These restrictions apply only to the search.

## Lower bound

[Shearer, Table 1](https://doi.org/10.37236/1463), row 7, column 7, gives $m(7,7)\ge 217$.

## Source data

[Shehadeh, Kingsford and Kschischang](https://arxiv.org/pdf/2502.19517v2)
give the first construction in Table I and Appendix A. We transcribed
the seven rows ending in 249, 248, 243, 241, 240, 237 and 224.

The [VerifyHash release](https://github.com/verifyhash/combinatorial-designs/releases/tag/v1.158.0)
contains `dts/dts_n7_k7_M244.json`. Its SHA-256 is
`4ddf51633c9be039b042d83d841aba3c23ca7a29e9f3f5d02fc38cac57d53ffb`. We checked the file against the release manifest,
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
