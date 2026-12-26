# Sidon–Ramsey upper bound for 12 colours

**157 ≤ SR(12) ≤ 182**, using published counts of short Golomb rulers.
At length 182 the largest classes can coexist. The
[interval certificate](submissions/queelius_intervals.json) shows that
too few classes of the next size fit in the remaining points.

SR(k) is the first length N for which the consecutive integers from
1 to N cannot be partitioned into at most k Sidon sets. Within a Sidon
set all unordered pair sums, including doubles, must be distinct.
Equivalently, all positive differences are distinct. In increasing
order these points form a Golomb ruler. A smaller N is a better score.

[Roldán-Pensado, Raggi and Garibay, Table 1 and §4.2](https://arxiv.org/html/2611.41715v2#S4.SS2)
give the [baseline](data/baseline.json) at 185. The lower bound of
157 uses the [construction by Shao, Abdollahzadeh Ahangar and Rao](https://doi.org/10.5281/zenodo.25508474).
Their twelve disjoint 13-mark rulers partition 156 points.

## Reproducing the paper

The [shortest ruler spans](https://oeis.org/A003022) for 16 and 17
marks are 177 and 199. In an interval of 185 points, the span is only
184. No class can have more than 16 points. A partition needs at
least 185 − 12 × 15 = 5 classes of that size.

[Michael Feiri's table](https://www.feiri.de/ogr/nearopt.html) gives
these numbers of 16-mark rulers up to translation and reversal at
successive spans 177 through 184.

```text
1 1 3 3 6 7 18 21
```

We regenerated the rulers and checked the counts against the table.
Each row records positive consecutive gaps. Every nonempty consecutive
sum of gaps must be unique in that row. The verifier checks this,
rejects duplicates up to reversal and checks the count at every span.
For span d it considers both orientations and all N−d translations
when d < N. A ruler here cannot equal its own reversal since the two
outer gaps would coincide.

This gives 300 placements at length 185. There are 37 disjoint
collections of size 4 and none of size 5, reproducing the paper.
The verifier searches the graph joining disjoint placements, always
continuing with higher-indexed vertices adjacent to every chosen one.

## Why 182 also fails

There are 60 placements of 16-point classes in this shorter interval.
Let a be the number used. We have a ≥ 182 − 12 × 15 = 2.
For every possible a, enumerate all disjoint collections of that size,
including collections that could take another large class. Equal or
reflected remainders give the same packing problem.

The remaining q = 12 − a classes have size at most 15. They must cover
182 − 16a points, so their total slack is s = 15q − (182 − 16a).
At least p = q − s of these classes have exactly 15 points.

| a | Disjoint collections | Distinct remainders up to reflection | p | Largest span used |
|---:|---:|---:|---:|---:|
| 2 | 140 | 72 | 10 | 169 |
| 3 | 4 | 2 | 8 | 159 |

**Deleting p−1 available points leaves a whole class untouched.** For
each i from 0 to p−1, omit i points at the left and p−1−i at the right.
Whenever the remaining interval is short enough to be covered by the
catalogue, list all 15-point rulers inside it that use only available
points. An empty list is a contradiction. Otherwise take the shortest
list and branch on its first chosen member. Discard earlier alternatives
from that list to avoid repeating the same packing.

Remove that one ruler from the original domain, restore the temporarily
omitted points, and recurse with p−1. A full packing could always
follow one branch. If no interval is covered, the verifier declines
to exclude the case. Here every branch ends in a contradiction.
The key argument is the same at every depth. Later classes can have
larger span than the interval chosen at an earlier depth.

The smaller catalogue contains 34,345 rulers up to reversal. Starting
at the [optimal span](https://oeis.org/A003022) 151 and ending at 169,
the [counts per span](https://www.feiri.de/ogr/nearopt.html) are

```text
1 2 2 0 5 7 12 16 49 100 181 319 599 1026 1745 2980 5188 8145 13968
```

We enumerated the smaller rulers by extending increasing prefixes and
rejecting repeated differences. The verifier checks these rows by the same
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
`k` equal to 12, integer `n` from 169 to 185 and `gaps` with all
60 largest rulers through span 184, each given by 15 positive
integer gaps. Keep the full catalogue even for smaller n.

If the largest classes can coexist, include both additional fields.

* `widths` gives one integer maximum span from 151 to 169 per distinct
  remainder. Number sites from zero. Represent the free sites by the
  lexicographically smaller of the increasing tuple and its reflected
  increasing tuple. Sort the pairs (a, tuple) and omit duplicates.
* `short` encodes every 15-mark ruler up to reflection through the
  largest entry in `widths`. Use one character per consecutive gap,
  14 characters per row, no separators. The alphabet below encodes
  gaps from 1 to 90 in order. Row order and orientation do not matter.

```text
123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0-_!#$%&()*+,./:;<=>?@[]^{}|~
```

The verifier allows 256 remainders, three million search calls, six
million oriented smaller rulers scanned and two million placements
(100,000 per remainder). Exceeding a limit gives no score.

The next target is 181. Remaining cases may need a different choice
of intervals or a stronger obstruction. A failed search for an
exclusion gives no lower bound.

```sh
p=papers/sidon-ramsey-upper-k12
python3 -I -O "$p/verify.py" --self-test
python3 -I -O "$p/verify.py" "$p/submissions/queelius_intervals.json" --require-improvement
python3 scripts/check_witness.py sidon-ramsey-upper-k12 candidate.json
```
