# Nearly equal pieces of the side-14 hexagon

The [partition](submissions/queelius_n14.json) has **defect 5**. It
covers all 1,176 unit triangles of a regular lattice hexagon with
19 pairwise noncongruent convex polyiamonds. Defect means the
largest area minus the smallest. Any number of pieces from two up
is allowed. Rotations and reflections preserve a piece's class.

| Area | 59 | 60 | 61 | 62 | 63 | 64 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pieces | 2 | 5 | 1 | 1 | 5 | 5 |

The [baseline](data/baseline.json) doubles the coordinates of the
six pieces in [Roldán, Figure 9](https://arxiv.org/pdf/2612.12915v1#page=32).
The areas 48, 51, 48, 47, 49 and 51 quadruple. The resulting defect
is **16**. Roldán's Table 1 gives 36 when exactly three pieces are required.

## Check a partition

Give a JSON object with a `pieces` array. List the corners of each piece
in boundary order. Use integer axial vertices `[q,r]` satisfying
`max(|q|,|r|,|q+r|) ≤ 14`. Omit intermediate points on straight sides.
The verifier checks convexity and congruence, then assigns each elementary
triangle to a unique piece by its centroid. A separate check cancelled
oppositely oriented unit edges and compared vertex distance matrices.

```sh
id=taeuber-arp-dissection-defect-n14
python3 -I -O papers/"$id"/verify.py --self-test
python3 -I -O papers/"$id"/verify.py papers/"$id"/submissions/queelius_n14.json
python3 scripts/check_witness.py "$id" candidate.json
```

## Audit the lower bound before searching

[Roldán, §8 and Table 2](https://arxiv.org/abs/2612.12915v1)
rule out defect zero through side 38 and give unrestricted minima through
side 12. The board keeps the published lower bound of **1** here.
Two exhaustive searches found no partition of defect at most **4**.
This computational exclusion still needs independent review. The
verifier checks a proposed partition only. A counterexample is welcome.

Here is a way to repeat the exclusion. If there are k pieces with
minimum area a and defect at most 4, then

```text
ceil(1176/k) − 4 ≤ a ≤ floor(1176/k).
```

Generate every convex piece by intersecting three tight integer strips
on q, r and q+r. After translation, write the bounds as
`0 ≤ q ≤ w`, `0 ≤ r ≤ h` and `s ≤ q+r ≤ w+h−t`.
Enumerate w and h from 1 through 28 and s and t from 0 through
min(w,h). The area is `2wh − s² − t²`. Omit areas zero and 1176.
Try all integer translations with all vertices on or inside the board.
Every convex polyiamond has such support lines because each boundary
edge follows one of the three grid directions. Group the resulting
pieces by translation and the twelve lattice symmetries.

There are 9,414 classes and 6,307,629 placements, counting distinct
orientations and translations. If k ≥ 46, then a ≤ 25. No interval
[a,a+4] starting from 1 through 25 has more than 21 classes.
That leaves 188 candidate (k,a) pairs for k = 2 through 45.
For each, allow only pieces of areas a through a+4 and ask if the
following recurrence succeeds on the full board with no classes used.

```text
cover(remaining unit triangles R, unused classes C, pieces left m):
    if m = 0: return R is empty
    if |C| < m or |R| < m*a or |R| > m*(a+4): return false
    choose a triangle u in R
    for each placement P containing u, contained in R, of class c in C:
        if cover(R minus P, C minus {c}, m-1): return true
    return false
```

Every completion has exactly one piece containing u. A triangle with
two exposed edges forces a 60-degree corner, which can shorten this
list considerably. The remaining area can also be bounded by the m
smallest and m largest unused class areas.

One search used strip supports and separating lines. A second built
pieces by boundary walks and compared occupied rows. The class counts
agreed for every window. The two searches used 62,379,272,776
and 171,418,345,777 visits respectively, counting a root for each part of a
split window. Their traversal orders and pruning differ. Only complete
windows or complete sets of parts count toward the exclusion.

The [sequence](https://oeis.org/A403341), the [author's code](https://github.com/ErikaRoldanRoa/sophie-taeuber-arp-problem)
and [subsequent computations](https://github.com/wxhbjsdfz-cell/sophie-taeuber-arp/tree/main/A403341)
provide further comparisons. Priority for this size is uncertain.
