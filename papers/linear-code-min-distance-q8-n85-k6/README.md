# Linear [85, 6] codes over GF(8): minimum distance above 67

## Problem

A linear **[n, k] code over GF(8)** is a k-dimensional subspace of GF(8)^n, given by a generator matrix of k independent rows. Its 8^k codewords are all GF(8)-combinations of the rows, and its **minimum distance** d is the smallest number of nonzero coordinates in a nonzero codeword. This benchmark fixes n = 85 and k = 6 and asks for the largest d.

Small example: the [7, 3] Reed-Solomon code over GF(8) has d = 5.

## Baseline

- **Source:** S. Cochinescu, *New linear codes over GF(7), GF(8) and GF(9) from quasi-cyclic codes and Construction X*, [arXiv:2611.14433](https://arxiv.org/abs/2611.14433) (v2 of 2026-11-13), Theorem 1 and Table 1, row [85, 6, 67] over GF(8); the construction is in Section 3.7.
- **Value:** minimum distance **67**, with 4998 codewords of that weight. The table gives 66 as the previous lower bound and 71 as the upper bound.
- **Tables:** on 2026-12-10 [codetables.de](https://www.codetables.de/) showed lower bound 66 and upper bound 71 for this cell, so the table had not yet taken up the paper's 67.
- **Upper bound, now 70:** the paper's table and codetables.de gave 71. On 20 December 2026 the pseudonymous project VerifyHash released exact certificates for Delsarte's linear programming bound ([release 447](https://github.com/verifyhash/coding-theory-records/tree/1ce5c1d7094906bf5975e358827f3d7e72ae4064/releases/447-codetables-bklc-delsarte-lp-upper-bounds-20261220-r130), MIT). One of them (root 55) shows that a code of length 83 over an alphabet of 8 symbols with minimum distance at least 70 has at most 14981120/533 < 28108 words, fewer than 8^5 = 32768. So no [83, 5, 70] code over GF(8) exists. A [85, 6, 71] code would give one: delete one coordinate (a [84, 6, >= 70] code), then keep the words that are zero in another coordinate and delete it (a code of length 83, dimension at least 5 and distance at least 70). Hence the minimum distance of a [85, 6] code over GF(8) is at most **70**. The release is not peer reviewed. Its certificate was re-checked for this folder on 2026-12-29 with a separately written program in exact fractions; the short check under "Re-checking the upper bound" repeats it.

## Target

Any linear [85, 6] code over GF(8) with minimum distance **68 or more**.

## What is pinned

[`data/cochinescu_2026_q8_n85_k6_d67.json`](data/cochinescu_2026_q8_n85_k6_d67.json) holds the author's generator matrix, converted from `q8-n85-k6-d67/code.txt` in [cochinescu/linear-code-records](https://github.com/cochinescu/linear-code-records) at commit `d93f1d5ad76f` (file SHA-256 `9a3a89f27aa5a9526fb66e9e767675bf5c3914c23e75b87bddfbcec7ab2e372d`). The folder's licence file puts the generator matrices and texts under **CC BY 4.0**, Copyright (c) 2026 Sebastian Cochinescu. The conversion only rewrites each entry `w^i` as an integer, as described below.

As a cross-check, the matrix was also rebuilt from the four generator polynomials printed in Section 3.7 of the paper (rows x^i (g1 | g2 | g3 | g4) for i = 0, ..., 5 with circulants of size 21, each followed by one extra coordinate equal to 1). The rebuild and the author's file agree entry by entry.

## Witness format

```json
{"q": 8, "n": 85, "k": 6, "generator": [[2, 2, 1, 5, 3, 6, ...], ...]}
```

GF(8) is F_2[w] / (w^3 + w + 1). The element b0 + b1 w + b2 w^2 is written as the integer b0 + 2 b1 + 4 b2, so addition is XOR, and the powers w^0, ..., w^6 are 1, 2, 4, 3, 6, 7, 5. A witness has exactly 6 rows of exactly 85 integers in 0..7.

The verifier enumerates all 8^6 - 1 nonzero messages and takes the smallest codeword weight; a message that gives the zero word means the rows are dependent and the witness is rejected. Integers only; well under a second. `metric_value` is that minimum distance. The self-test checks the field arithmetic against its axioms, the [7, 3, 5] Reed-Solomon code, and the count of 4998 minimum-weight words.

The family `linear-code-min-distance` also holds binary codes, whose witnesses give rows as bit strings; see each benchmark's own README.

## Re-checking the upper bound

Delsarte's bound: if f(x) = 1 + b1 K_1(x) + b2 K_2(x) + b3 K_3(x) with b1, b2, b3 >= 0 and f(i) <= 0 for every i from d to n, then a code of length n over q symbols with minimum distance at least d has at most f(0) words. K_j is the Krawtchouk polynomial of length n over q symbols. For n = 83, q = 8, d = 70:

```python
from fractions import Fraction as F
from math import comb
n, q, d = 83, 8, 70
b = {1: F(827, 3731), 2: F(59, 3731), 3: F(3, 3731)}
K = lambda j, x: sum((-1) ** s * (q - 1) ** (j - s) * comb(x, s) * comb(n - x, j - s) for s in range(j + 1))
f = lambda x: 1 + sum(c * K(j, x) for j, c in b.items())
assert all(f(i) <= 0 for i in range(d, n + 1))
assert f(0) == F(14981120, 533) and f(0) < q ** 5
```

## Verification

```bash
python3 -I -O papers/linear-code-min-distance-q8-n85-k6/verify.py --self-test
python3 scripts/check_witness.py linear-code-min-distance-q8-n85-k6 <candidate.json>
```
