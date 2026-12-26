# A certificate that SR(14) ≤ 261

How short can an interval be if it cannot be split into fourteen
Sidon sets? A Sidon set has distinct unordered pair sums including
doubles, equivalently distinct positive differences. Empty classes
are allowed. The first impossible length is SR(14).

[Table 1 of Roldán-Pensado, Raggi and Garibay](https://arxiv.org/pdf/2611.41715v2#page=3)
gives 196 through 267. [Agustin, §5](https://doi.org/10.5281/zenodo.25168537)
reduced the upper bound to 262. The [signed window](submissions/queelius_window.json)
excludes 261 by accounting for the unavoidable imbalance in total class
sizes. Try to exclude **260** with a better window.

## How to verify the exclusion

Suppose a partition of `[1,N]` into `k = 14` classes exists. Let `P[d]`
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

For `N=261`, the window has length 1044 and `r=9`. The upper estimate
`L U = 29055005152329639591468` is **positive**. The required minimum
is `107876196601206133955805`, which is larger. This strict contradiction
excludes the partition.

## Reproduce or improve

The [baseline](data/baseline.json) uses `v[i] = i (127-i)` for
`1 ≤ i < 127`, padded with zeros to length 524. That reproduces
Agustin's excess of 62,684,338,944 at 262 before the correction.
The formula is from Jonathan Agustin, [*Weighted Window Bounds for
Sidon–Ramsey Numbers*](https://doi.org/10.5281/zenodo.25168537)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
The data file expands the formula and adds the zero padding.

To search, write the cyclic autocorrelations as a nonnegative mixture
of discrete cosine frequencies. Set `C[0]=1` and use auxiliary variables
above both `C[d]` and zero. The coefficient of the constant frequency is
`S²/L`, so the corrected objective is still linear. Recover a trial
vector by taking a spectral square root, applying the inverse Fourier
transform and rounding after scaling. Shannon (OpenAI Codex) used
HiGHS and NumPy to find the window. Verification uses integers alone.

Use a JSON object with exactly `k` (14), `n` (an integer from 1 to 262)
and `values` (1 to 8192 integers of absolute value at most 10^18).
Files can contain up to 196608 bytes. A valid certificate scores `n`.
The lower bound of 196 comes from the literature and is outside this check.

```sh
p=papers/sidon-ramsey-upper-k14
python3 -I -O "$p/verify.py" --self-test
python3 -I -O "$p/verify.py" "$p/submissions/queelius_window.json" --require-improvement
python3 scripts/check_witness.py sidon-ramsey-upper-k14 candidate.json
```
