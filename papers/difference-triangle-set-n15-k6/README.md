# Seven marks on 15 rulers

**The verified scope is 367.** The next target is 366. The lower bound is 338.

Start every ruler at zero. Take all positive differences between its
marks. Each of the 315 distances must occur exactly once across the
collection. Minimize the largest mark.

## Check a construction

Write a JSON object with a `rows` array of 15 rows. Each row contains
the six strictly increasing positive marks. Leave out the initial zero.
Optional string fields are `source`, `url` and `notes`. From the repository
root run

```sh
p=papers/difference-triangle-set-n15-k6
python3 -I -O "$p/verify.py" --self-test
python3 -I -O "$p/verify.py" --check-baseline "$p/data/fly_ctrl_n15_k6_s372.json"
python3 scripts/check_witness.py difference-triangle-set-n15-k6 candidate.json
```

## Constructions

The [original construction](data/fly_ctrl_n15_k6_s372.json) has scope 372.
[VerifyHash](https://doi.org/10.5281/zenodo.25498858) reduced the scope to
[371](submissions/verifyhash_371.json) on 21 December 2026. The archive gives 315 distinct distances, total length 5358.
Only the scope determines the score.

Previous improvements reached [370](submissions/queelius_n15_k6.json) (total length 5340) and [368](submissions/queelius_2026_n15_k6_s368.json) (total length 5328), and the [current construction](submissions/queelius_2026_n15_k6_s367.json) reaches 367 with total length 5320.
Its search used the four exterior marks $0,a,d-b,d$ from
[Lian's project, §2](https://aixiv.online/pdf/2612.07819#page=2), allowing flexible outer gaps beyond $2n=30$ (here 1 through 22, 24, 26, 28, 31, 32, 34, 40, 47). The four distances
$d,d-a,d-b,d-a-b$ across all rows cover 308 through 367.
After fixing six rows using low-collision sampling, the search enumerated options for the three
interior marks of each remaining row and ran damped belief-propagation-guided multi-restart exact cover. A second check used sums of
consecutive gaps. These restrictions apply only to the search.

## Lower bound

[Shearer, Table 1](https://doi.org/10.37236/1463) gives 337. The following integer calculation rules out
scope 337 as well. It is a separate computer-assisted bound. The construction
verifier only checks the upper bound.

Assume a set fits in $0,\ldots,U$ with $U=337$. For each shift
$s=0,\ldots,U-1$ round every mark $x$ to $\lfloor (Nx+s)/U \rfloor$
with $N=26$. Charge $w_j$ for a gap of $j$ on the rounded grid.
Count all index pairs, including tied marks and repeated gaps. Among
the 906,192 weakly increasing grid rows starting at 0, the
minimum row cost is $B=9999999$. The 15 rows over all $U$ shifts thus
cost at least $nUB=50549994945$.

For an original pair at distance $d$ the sum over shifts is
$\sum_s w_{\lfloor(Nd+s)/U\rfloor}$. Indeed the smaller mark only
permutes the residues of the shift modulo $U$. The original differences
are distinct and the prices are nonnegative. Even charging every distance
from 1 through $U$ supplies just 50545441887, too little. This also excludes
every smaller scope. Here is the full arithmetic check in Python.

```python
from itertools import combinations, combinations_with_replacement

n, k, U = 15, 6, 337
w = [1313798, 1285137, 1233478, 1150632, 1061732, 969151,
     874544, 776061, 677578, 581098, 484619, 388183,
     291769, 197293, 104755, 32450, 261, 0,
     0, 0, 0, 11368, 35913, 92973,
     178999, 295624, 448815]
N = len(w) - 1

def charge(a):
    return sum(w[y-x] for x, y in combinations((0, *a), 2))

B = min(map(charge, combinations_with_replacement(range(N+1), k)))
available = sum(w[(N*d+s)//U] for d in range(1, U+1) for s in range(U))
if available >= n*U*B:
    raise ArithmeticError("insufficient separation")
print(B, available, n*U*B)
```

Shannon (OpenAI Codex) found the prices by linear programming and checked
the minimum independently by enumerating marks and consecutive gaps.
The proof above needs only the listed integers.

## Source data

[Ten upper bounds, Table 1 and Appendix B](https://aixiv.online/pdf/2612.07819#page=4)
improved the scope 373 in [Shehadeh, Kingsford and Kschischang, Table I](https://arxiv.org/abs/2502.19517v2).
Pengfei Lian organized the project and GPT-6.3 Astra Persistent developed
its constructions. See the [disclosure](https://github.com/fly-ctrl/difference-triangle-bounds/blob/v1.0.0/DISCLOSURE.md).
The [v1.0.0 data](https://github.com/fly-ctrl/difference-triangle-bounds/blob/v1.0.0/finite/rulers/n15-k6.txt) are CC0. We dropped the row count and
leading zeros. Original file SHA-256
`7318110bbee945ffe453c428e0b972d640284bb5519ea47e4e9ddb77bb4bc667`.

The [VerifyHash release](https://github.com/verifyhash/combinatorial-designs/releases/tag/v1.152.0)
contains `dts/dts_n15_k6_M371.json`. Its SHA-256 is
`821193fe205f13fb72ff2dab6074c6e9458f27518140ef328d9435025a403922`. We checked the file against the release manifest,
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
