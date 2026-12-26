# Sidon–Ramsey upper bound for 15 colours

**224 ≤ SR(15) ≤ 276**, using published counts of short Golomb rulers.
At length 276 the largest classes can coexist. The
[interval certificate](submissions/queelius_intervals.json) shows that
too few classes of the next size fit in the remaining points.

SR(k) is the first length N for which the consecutive integers from
1 to N cannot be partitioned into at most k Sidon sets. Within a Sidon
set all unordered pair sums, including doubles, must be distinct.
Equivalently, all positive differences are distinct. In increasing
order these points form a Golomb ruler. A smaller N is a better score.

[Table 1 of Roldán-Pensado, Raggi and Garibay](https://arxiv.org/pdf/2611.41715v2#page=3)
gave 224 through 301. [Jonathan Agustin, Proposition 4](https://doi.org/10.5281/zenodo.25168537)
improved the upper bound to 297.

## A first exclusion at 277

This is the method of [§4.2 of Roldán-Pensado, Raggi and Garibay](https://arxiv.org/html/2611.41715v2#S4.SS2)
for 11 and 12 colours, applied here to 15 colours. The [packing certificate](submissions/queelius_packing.json) uses the following
external computational facts.

* The [shortest lengths](https://oeis.org/A003022) of rulers with
  19 and 20 marks are 246 and 283. No class in an interval
  of length 277 can therefore have more than 19 points.
* [Michael Feiri's table](https://www.feiri.de/ogr/nearopt.html) gives the
  number of 19-mark rulers up to translation and reflection at lengths
  246 through 276, in order.

```text
1 0 0 0 0 0 0 0 0 0 2 2 0 1 0 0 1 0 1 2 2 0 0 2 0 3 5 3 5 5 10
```

The certificate gives one positive gap sequence per reversal class,
derived from [Feiri's numerical list](https://www.feiri.de/ogr/19p48.zip).
The verifier checks that every row has 18 gaps, that all nonempty
consecutive sums differ within a row, and that no two rows agree up
to reversal. The length is the sum of the gaps. Matching the stated
count at **every length** proves completeness relative to the table.
The verifier does not repeat the published enumeration of rulers.

For a row of length d, include the initial point 0 and the partial
sums. Generate both orientations and every translation into the interval.
There are N−d possible starts per orientation when d < N. A ruler
here cannot equal its own reversal since the first and last gaps would
coincide. At N = 277 there are 622 possible classes.

If p classes have size 19, then N ≤ 15 × 18 + p.
Hence p ≥ 7. Make a graph on the classes joining disjoint pairs.
For each vertex, recurse on its common neighbours with higher indices.
This examines each possible collection once unless too few candidates
remain. An exhaustive count gives 471 collections of size 6
and none of size 7. A second search ordered classes by first mark
and tested them against the union of points used. Its counts agree.
These are finite computer checks, with the same catalogue assumptions.

## Why 276 also fails

There are 532 placements of 19-point classes in this shorter interval.
Let a be the number used. We have a ≥ 276 − 15 × 18 = 6.
For every possible a, enumerate all disjoint collections of that size,
including collections that could take another large class. Equal or
reflected remainders give the same packing problem.

The remaining q = 15 − a classes have size at most 18. They must cover
276 − 19a points, so their total slack is s = 18q − (276 − 19a).
At least p = q − s of these classes have exactly 18 points.

| a | Disjoint collections | Distinct remainders up to reflection | p | Largest span used |
|---:|---:|---:|---:|---:|
| 6 | 158 | 81 | 9 | 257 |

**Deleting p−1 available points leaves a whole class untouched.** For
each i from 0 to p−1, omit i points at the left and p−1−i at the right.
Whenever the remaining interval is short enough to be covered by the
catalogue, list all 18-point rulers inside it that use only available
points. An empty list is a contradiction. Otherwise take the shortest
list and branch on its first chosen member. Discard earlier alternatives
from that list to avoid repeating the same packing.

Remove that one ruler from the original domain, restore the temporarily
omitted points, and recurse with p−1. A full packing could always
follow one branch. If no interval is covered, the verifier declines
to exclude the case. Here every branch ends in a contradiction.
The key argument is the same at every depth. Later classes can have
larger span than the interval chosen at an earlier depth.

The smaller catalogue contains 45,651 rulers up to reversal. Starting
at the [optimal span](https://oeis.org/A003022) 216 and ending at 257,
the [counts per span](https://www.feiri.de/ogr/nearopt.html) are

```text
1 1 0 1 0 0 0 0 0 0 0 0 2 0 0 2 0 0 0 4 3 2 1 2 3 9 17 19 32 51 113 124 242 401 656 1058 1683 2762 4279 6975 10406 16802
```

We derived the numerical gaps from [Feiri's 18-mark data](https://www.feiri.de/ogr/18p48.zip). The verifier checks these rows by the same
rules as the largest ones. **Completeness relies on the published
counts and optimal lengths.** The verifier does not reproduce those
enumerations. The packing and interval searches use exact integers.

[Roldán-Pensado, Raggi and Garibay, §4](https://arxiv.org/html/2611.41715v2#S4)
also examine smaller classes and slack. [Shao, Abdollahzadeh Ahangar
and Rao](https://doi.org/10.5281/zenodo.25508474) use a related deletion
test. Here we repeatedly omit endpoints to fit a short catalogue.
We make no claim of priority or exactness.

## Submit a smaller bound

Use a JSON object of at most 1,048,576 bytes. For a packing include
`k` equal to 15, integer `n` from 256 to 277 and `gaps` with all
45 largest rulers through span 276, each given by 18 positive
integer gaps. Keep the full catalogue even for smaller n.

If the largest classes can coexist, include both additional fields.

* `widths` gives one integer maximum span from 216 to 257 per distinct
  remainder. Number sites from zero. Represent the free sites by the
  lexicographically smaller of the increasing tuple and its reflected
  increasing tuple. Sort the pairs (a, tuple) and omit duplicates.
* `short` encodes every 18-mark ruler up to reflection through the
  largest entry in `widths`. Use one character per consecutive gap,
  17 characters per row, no separators. The alphabet below encodes
  gaps from 1 to 90 in order. Row order and orientation do not matter.

```text
123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0-_!#$%&()*+,./:;<=>?@[]^{}|~
```

The verifier allows 256 remainders, three million search calls, six
million oriented smaller rulers scanned and two million placements
(100,000 per remainder). Exceeding a limit gives no score.

For a window instead, supply exactly `k`, `n` from 1 to 297 and `values`
with 1 to 8192 signed integers of absolute value at most 10^18.
A strict variance contradiction is required.

The next target is 275. Remaining cases may need a different choice
of intervals or a stronger obstruction. A failed search for an
exclusion gives no lower bound.

```sh
p=papers/sidon-ramsey-upper-k15
python3 -I -O "$p/verify.py" --self-test
python3 -I -O "$p/verify.py" "$p/submissions/queelius_intervals.json" --require-improvement
python3 scripts/check_witness.py sidon-ramsey-upper-k15 candidate.json
```

## Reproduce the window comparison

The [baseline](data/baseline.json) is a signed window of length 1188
generated by Shannon (OpenAI Codex) with NumPy and HiGHS. It gives
U = −83,579,539,827,839,277,996 at 297, reproducing Agustin's bound
with independently chosen weights. The
argument is from [Agustin, §§5–6](https://doi.org/10.5281/zenodo.25168537)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).

Suppose a partition of `[1,N]` into `k = 15` classes exists. Let `P[d]`
count the same-colour pairs at distance `d`. Each class contributes at
most one. Hence `0 ≤ P[d] ≤ min(k,N-d)` for `1 ≤ d < N`.

Take any integer vector `v` of length `L`, with subscripts modulo `L`.
The interval distances never wrap. Write `S = sum(v)` and

```text
C[d]    = sum_j v[j] v[j+d]
u[i,j]  = sum of v[j-x] over positions x in class i
V       = sum_j sum_{i<h} (u[i,j] - u[h,j])² .
```

For each shift the sum over pairs is `k sum_i u[i,j]² - (sum_i u[i,j])²`.
Expanding as in [Agustin, Proposition 4](https://doi.org/10.5281/zenodo.25168537)
and maximising separately over the allowed pair counts gives

```text
V = (k-1) N C[0] + 2 sum_{d=1}^{N-1} (k P[d] - (N-d)) C[d]
  ≤ (k-1) N C[0] + 2 sum_{d=1}^{N-1} (k min(k,N-d) max(C[d],0) - (N-d) C[d])
  = U .
```

Now let `b[i]` be the number of points in class `i`. Summing `u[i,j]`
over the shifts gives `b[i] S`. Cauchy–Schwarz across those shifts, for
each pair of classes, implies

```text
L U ≥ L V ≥ S² sum_{i<h} (b[i]-b[h])² ≥ S² r (k-r),    r = N mod k .
```

Indeed, the sum of squared differences is `k sum_i b[i]² - N²`.
It is smallest when the integer sizes differ by at most one. Moving
a point from a larger count to a smaller one reduces the sum whenever
the difference is at least two. At the minimum, exactly `r` counts are
one above the rest.

To search, write the cyclic autocorrelations as a nonnegative mixture
of discrete cosine frequencies. Set `C[0]=1` and use auxiliary variables
above both `C[d]` and zero. The coefficient of the constant frequency is
`S²/L`, so the corrected objective is still linear. Recover a trial
vector by taking a spectral square root, applying the inverse Fourier
transform and rounding after scaling. Shannon (OpenAI Codex) used
HiGHS and NumPy to find the window. Verification uses integers alone.
