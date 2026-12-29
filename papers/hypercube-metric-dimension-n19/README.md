# Metric dimension of the 19-dimensional hypercube: ten landmarks or eleven?

## Problem

The **hypercube** Q_n has the 2^n strings of n bits as its vertices. The **distance** d(x, y) between two strings is the number of positions in which they differ (the Hamming distance); this is also the length of a shortest path between them in the graph that joins strings differing in one position.

Choose some strings w_1, ..., w_q and call them **landmarks**. Every string x then has a **list of distances** (d(x, w_1), ..., d(x, w_q)). The landmarks **resolve** Q_n when no two different strings have the same list. The **metric dimension** beta(Q_n) is the least number of landmarks that resolve Q_n.

Example with n = 2 and the landmarks 01 and 11:

| string | distance to 01 | distance to 11 |
| --- | ---: | ---: |
| 00 | 1 | 2 |
| 01 | 0 | 1 |
| 10 | 2 | 1 |
| 11 | 1 | 0 |

The four lists are different, so two landmarks resolve Q_2. One landmark cannot, so beta(Q_2) = 2. For n = 4 the landmark 0010 alone does not tell 0111 from 1000: each is at distance 2 from it.

The same number answers a guessing game. Someone hides a string of n bits. You hand in all your guesses at once, and each guess is answered by the number of positions in which it is wrong. The guesses identify the hidden string, whatever it is, exactly when they resolve Q_n.

[OEIS A303735](https://oeis.org/A303735) lists beta(Q_n) for n = 1, ..., 18:

```
1, 2, 3, 4, 4, 5, 6, 6, 7, 7, 8, 8, 8, 9, 9, 10, 10, 10
```

This benchmark fixes **n = 19**, the first value the entry does not give. It is 10 or 11.

## Baseline

- **Source:** Shmulik Cohen, *Entropy Bounds and Exact Values for the Metric Dimension of Hypercubes*, [arXiv:2612.39091](https://arxiv.org/abs/2612.39091) (listed 22 Dec 2026). Section 7, "Conclusions and open problems", says that in dimension 19 the two bounds differ by one, and asks whether ten landmarks can resolve Q_19: column deletion gives beta(Q_19) >= beta(Q_18) = 10, and beta(Q_19) <= 11.
- **Value:** **11** landmarks.
- **Who found 11:** not this paper. It gives the upper bound "as in Hertz" and cites Table 2 of A. Hertz, *An IP-based swapping algorithm for the metric dimension and minimal doubly resolving set problems in hypercubes*, Optimization Letters 14 (2020), 355-367, [doi:10.1007/s11590-017-1184-z](https://doi.org/10.1007/s11590-017-1184-z). In the author's copy of the 2017 preprint, Table 2 ("Upper bounds on beta_n for hypercubes of dimension n = 18, ..., 28") has 11 in the row n = 19 in two columns: one for a greedy algorithm of N. Nikolić, M. Čangalović and I. Grujičić ([doi:10.1007/s11590-014-0790-2](https://doi.org/10.1007/s11590-014-0790-2)), and one for Hertz's own algorithm. So the value goes back at least to Nikolić, Čangalović and Grujičić. Their paper was not opened here.
- **Whose landmarks are pinned:** Cohen's. His repository [shmulc8/crack-the-test](https://github.com/shmulc8/crack-the-test) holds an 11-landmark certificate, `experiments/paired-rows/seeds/beta_Q19_le_11.txt`, under the MIT licence. [`data/baseline.json`](data/baseline.json) is that file with `+` written as 0 and `-` as 1. None of the sources opened here gives the landmarks of Hertz or of Nikolić et al. for n = 19. The file is in the repository only: the archive prepared for arXiv leaves it out, and Section 7 reaches 11 another way (the ten landmarks of Q_18 with one more position, the first landmark listed twice with that position changed).
- **About the source:** the paper is an arXiv preprint, not a peer-reviewed article. It declares the use of AI tools for search programs, computational experiments, checking arguments, derivations, literature searches and revising the text, and its author takes responsibility for the arguments, computations and references.

## Target, and what it would settle

Any list of **10 or fewer** different strings of 19 bits that resolves Q_19.

The gap is one step. A list of 10 landmarks accepted by `verify.py` proves beta(Q_19) <= 10. Together with the lower bound below this would settle **beta(Q_19) = 10**, and there would be nothing left to improve: the benchmark then closes (a maintainer sets its status; the derived next target of 9 would be below the lower bound).

The value may also be 11. In that case no witness for the target exists. A proof of that is a lower-bound proof, which this verifier cannot check.

## Lower bound

beta(Q_19) >= beta(Q_18) = **10**. It rests on two things.

1. **Monotonicity.** If W resolves Q_n, delete the last position from every landmark. Two different strings x, y of n - 1 bits become the different strings x0, y0 of n bits, which some landmark w of W tells apart. The last position adds the same amount (the last bit of w) to d(x0, w) and to d(y0, w), so the shortened landmark tells x from y. Hence beta(Q_(n-1)) <= beta(Q_n).
2. **beta(Q_18) = 10.** This is Theorem 1.1 of arXiv:2612.39091, entered in OEIS A303735 on 22 Dec 2026. Its lower bound is the statement that nine landmarks cannot resolve Q_16. The paper proves it by exhaustive computer searches written in Rust. By its Appendix E, "Scope of verification", Lean checks reductions and explicit witnesses, while the enumeration and the exhaustive searches "remain external to Lean".

The lower bound is **quoted, not replayed here**. It is a computer-assisted result in a preprint.

## Witness format

```json
{
  "n": 19,
  "landmarks": [
    "0000000000000000000",
    "0100001110101110000"
  ]
}
```

(The example shows the shape only: two landmarks do not resolve Q_19.) The verifier accepts a witness exactly when all of the following hold.

1. The file is a regular file of at most 10,000 bytes holding valid UTF-8 JSON. Duplicate keys and the constants `NaN` and `Infinity` are errors.
2. The root is an object with exactly the keys `n` and `landmarks`, and `n` is the integer 19 (not a boolean, a float or a string).
3. `landmarks` is a list of at least 1 and at most 19 entries. Every entry is a string of exactly 19 characters, and every character is the digit `0` or the digit `1`. Numbers, booleans, `null`, lists of bits, the signs `+` and `-`, spaces, underscores and other kinds of digits are rejected. Character c of a landmark is its bit in position c, for every landmark alike.
4. No two entries are equal. A repeated landmark is rejected, not counted once.
5. For each of the 2^19 = 524,288 strings x of 19 bits, form the list of distances from x to the landmarks, in the order given. All 524,288 lists are different.

`metric_value` is the number of landmarks. The order of the landmarks does not matter.

**The cap of 19 landmarks** in rule 3 is a format cap, and it costs nothing: 19 landmarks always suffice. Take the all-zero string and the 18 strings with a single 1 in one of the first 18 positions. The distance from x to the all-zero string is the number k of ones in x. The distance to the string with its 1 in position i is k + 1 - 2 x_i, which gives x_i for the first 18 positions, and k then gives the last bit. A longer list can resolve Q_19 too, but it is never a useful witness, and the verifier rejects it.

## How rule 5 is checked

The check is the definition, organised so that it takes a fraction of a second.

- Write the list of distances of x as one integer P(x) = d(x, w_1) + 32 d(x, w_2) + 32^2 d(x, w_3) + .... Every distance is between 0 and 19, so it is a digit in base 32, and P(x) = P(y) exactly when x and y have the same list.
- Split every string into its first 9 characters and its last 10: x = s t. A distance is counted position by position, so d(x, w) = d(s, first 9 characters of w) + d(t, last 10 characters of w). Therefore P(x) = H(s) + T(t), where H and T are the same sums taken over the two parts.
- The verifier computes H(s) for the 512 strings s and T(t) for the 1,024 strings t with the plain distance function, forms all 512 x 1,024 sums, and accepts only if they are 524,288 different integers.

When a list fails, the error names two strings with the same list of distances.

For people writing a search: the verifier does not use it, but there is a well-known equivalent form. Turn each landmark into a row of signs, +1 for the bit 0 and -1 for the bit 1. For two strings x and y, d(x, w) - d(y, w) is the sum over the positions of sign times (x - y), and every vector with entries -1, 0, 1 is such a difference x - y. So the landmarks resolve Q_19 exactly when the q x 19 sign matrix sends no non-zero vector with entries -1, 0, 1 to zero (Lemma 2.1 of the paper, credited there to Beardon and to Laird et al.). Three operations keep a resolving list resolving: permuting the 19 positions in all landmarks at once, flipping one position in all landmarks at once, and replacing a landmark by its complement.

## What is pinned

- [`data/baseline.json`](data/baseline.json): the 11 landmarks. The self-test turns them back into lines of `+` and `-` and compares the SHA-256 with that of the published file, `eb461e88aa7d6d5aa973b939bce549b27e2d7c3d4278a44a6967acb1af1f8adb`.
- [`data/source.json`](data/source.json): where the certificate, the value 11 and the lower bound come from, and how each source was read.
- [`data/pins.json`](data/pins.json): SHA-256 of both files.

The first landmark of the certificate is the all-zero string. Removing any one of the 11 landmarks leaves a list that does not resolve Q_19, and so does changing any single bit of any landmark (all 209 changes were tried while this folder was made). So the certificate does not contain a 10-landmark witness in any obvious way.

## Verification

```bash
python3 -I -O papers/hypercube-metric-dimension-n19/verify.py --self-test
python3 -I -O papers/hypercube-metric-dimension-n19/verify.py papers/hypercube-metric-dimension-n19/data/baseline.json
python3 scripts/check_witness.py hypercube-metric-dimension-n19 <candidate.json>
```

`--require-improvement` asks for fewer than 11 landmarks. On the machine used to build this folder the baseline replay took about 0.3 seconds and the self-test about 2.5 seconds; a replay needs roughly 60 MB of memory.

The self-test does the following.

1. It checks the distance function on the examples above.
2. For n = 1, ..., 5 it tries every set of landmarks in order of size and finds the least size that resolves Q_n. The results must be 1, 2, 3, 4, 4, the first terms of A303735. For n <= 4 every answer is compared with a second routine that follows the definition with no packing and no splitting.
3. It accepts the pinned baseline (11 landmarks) and checks its hash against the published file.
4. It accepts the 19 trivial landmarks described above.
5. It rejects 17 lists that have the right format but do not resolve Q_19. For each one it holds two strings and checks, with the distance function alone, that every landmark of the list is equally far from both. The lists are: the baseline with each one of its 11 landmarks removed; the baseline with one landmark replaced by the complement of another (a complement gives the distances 19 - d and so adds nothing); the baseline with its last two columns made equal, and made opposite; its first four landmarks (four landmarks give at most 20^4 = 160,000 lists, fewer than 2^19); and the baseline with a single bit changed, in two places.
6. It rejects 42 malformed inputs. Among them: a landmark listed twice in a list that would otherwise pass; 20 landmarks that do resolve Q_19; 11 landmarks of 18 bits that resolve Q_18, with `n` given as 19 and as 18; landmarks of 20 characters; the signs `+` and `-`; a space, a line end, an underscore, a `0b` prefix; full-width and Arabic-Indic digits; integers, booleans, floats, `null`, lists and objects in place of strings; wrong types and values of `n`; missing and extra keys; wrong root types.
7. It checks that the JSON reader refuses duplicate keys, `NaN`, `Infinity`, truncated text and two documents in one file.

While this folder was made, the routine behind rule 5 was also compared, on 3,800 random lists for n <= 16 and 381 lists for n = 19 (random lists, changed copies of the baseline and its images under the three operations above), with two independent programs: a direct enumeration that counts differing bits, and the sign-matrix test described above. All verdicts agreed.

## What this does not claim

- A verified list proves an upper bound on beta(Q_19). It is not a proof that the list is smallest, and it is not peer review.
- The lower bound 10 is quoted from a preprint and rests on a computer search that was not replayed here.
- The value 11 is not new in the cited paper. The credit to Nikolić, Čangalović and Grujičić and to Hertz is as read in Hertz's tables, in the author's copy of the 2017 preprint, through a web-fetch tool. The journal version showed only its abstract, and the paper of Nikolić et al. was not opened.
- Cohen's paper was read as LaTeX source in his repository (commit `b4622a4`, 22 Dec 2026), where it is identical to the source inside the archive prepared for arXiv. The arXiv pages themselves could not be opened on 29 Dec 2026. The identifier is the one OEIS A303735 links, and the listing date is as shown by a third-party index. Nothing from the repository was run.
- On 29 Dec 2026, OEIS A303735 (revision #94) had no term for n = 19 and web searches showed no list of 10 landmarks and no proof that 11 are needed. Look again before calling a result new.

## Upstream certificate licence

`data/baseline.json` is converted from a file of the repository [shmulc8/crack-the-test](https://github.com/shmulc8/crack-the-test) (commit `b4622a4c09ff7ab39f72455aa05e9593c1e240a6`), which carries this notice:

```text
MIT License

Copyright (c) 2026 Shmulik Cohen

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

## Sources

- S. Cohen, *Entropy Bounds and Exact Values for the Metric Dimension of Hypercubes*, [arXiv:2612.39091](https://arxiv.org/abs/2612.39091): Theorem 1.1 (beta(Q_18) = 10), Lemma 2.1 (sign matrices), Section 7 (dimension 19), Appendix E (what Lean covers).
- The repository [shmulc8/crack-the-test](https://github.com/shmulc8/crack-the-test) (MIT): the paper's source and the [11-landmark certificate](https://github.com/shmulc8/crack-the-test/blob/b4622a4c09ff7ab39f72455aa05e9593c1e240a6/experiments/paired-rows/seeds/beta_Q19_le_11.txt).
- [OEIS A303735](https://oeis.org/A303735), read from the OEIS data repository at revision #94 (26 Dec 2026): the values for n <= 18; a(16) to a(18) from Shmulik Cohen, 22 Dec 2026.
- A. Hertz, Optimization Letters 14 (2020), 355-367, [doi:10.1007/s11590-017-1184-z](https://doi.org/10.1007/s11590-017-1184-z); issued in March 2017 as Les Cahiers du GERAD G-2017-17. Tables 1 and 2 were read in the [author's copy](https://www.gerad.ca/~alainh/Hypercubes.pdf), dated 13 March 2017.
- N. Nikolić, M. Čangalović and I. Grujičić, *Symmetry properties of resolving sets and metric bases in hypercubes*, Optimization Letters 11 (2017), 1057-1067, [doi:10.1007/s11590-014-0790-2](https://doi.org/10.1007/s11590-014-0790-2). Cited by Hertz for the greedy values; not opened here.
- J. Cáceres, C. Hernando, M. Mora, I. M. Pelayo, M. L. Puertas, C. Seara and D. R. Wood, *On the metric dimension of Cartesian products of graphs*, SIAM J. Discrete Math. 21 (2007), 423-441, [doi:10.1137/050641867](https://doi.org/10.1137/050641867), read in an author's copy of the arXiv version. It credits resolving sets of graphs to Slater (1975) and to Harary and Melter (1976), and notes that resolving sets of hypercubes were studied earlier as a coin weighing problem, whose answer differs from beta(Q_n) by at most one.
