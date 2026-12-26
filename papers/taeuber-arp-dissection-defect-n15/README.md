# Nearly equal pieces of the side-15 hexagon

The [partition](submissions/queelius_n15.json) has **defect 4**. It
covers all 1,350 unit triangles of a regular lattice hexagon with
14 pairwise noncongruent convex polyiamonds. Defect means the
largest area minus the smallest. Any number of pieces from two up
is allowed. Rotations and reflections preserve a piece's class.

| Area | 95 | 96 | 97 | 98 | 99 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pieces | 3 | 7 | 1 | 1 | 2 |

The [baseline](data/baseline.json) reconstructs [Roldán, Lemma 6.4
and Proposition 6.5(a)](https://arxiv.org/abs/2612.12915v1) with
x = 26. Cut at r = 4 and split the lower part at q = 3. The areas
451, 440 and 459 give **19**. This is optimal for *three* pieces by
Table 1.

## Check a partition

Give a JSON object with a `pieces` array. List the corners of each piece
in boundary order. Use integer axial vertices `[q,r]` satisfying
`max(|q|,|r|,|q+r|) ≤ 15`. Omit intermediate points on straight sides.
The verifier checks convexity and congruence, then assigns each elementary
triangle to a unique piece by its centroid. A separate check cancelled
oppositely oriented unit edges and compared vertex distance matrices.

```sh
id=taeuber-arp-dissection-defect-n15
python3 -I -O papers/"$id"/verify.py --self-test
python3 -I -O papers/"$id"/verify.py papers/"$id"/submissions/queelius_n15.json
python3 scripts/check_witness.py "$id" candidate.json
```

## Audit the lower bound before searching

[Roldán, §8 and Table 2](https://arxiv.org/abs/2612.12915v1)
rule out defect zero through side 38 and give unrestricted minima through
side 12. The board keeps the published lower bound of **1** here.
Two exhaustive searches found no partition of defect at most **3**.
This computational exclusion still needs independent review. The
verifier checks a proposed partition only. A counterexample is welcome.

Here is a way to repeat the exclusion. If there are k pieces with
minimum area a and defect at most 3, then

```text
ceil(1350/k) − 3 ≤ a ≤ floor(1350/k).
```

Generate every convex piece by intersecting three tight integer strips
on q, r and q+r. After translation, write the bounds as
`0 ≤ q ≤ w`, `0 ≤ r ≤ h` and `s ≤ q+r ≤ w+h−t`.
Enumerate w and h from 1 through 30 and s and t from 0 through
min(w,h). The area is `2wh − s² − t²`. Omit areas zero and 1350.
Try all integer translations with all vertices on or inside the board.
Every convex polyiamond has such support lines because each boundary
edge follows one of the three grid directions. Group the resulting
pieces by translation and the twelve lattice symmetries.

There are 12,064 classes and 9,292,833 placements, counting distinct
orientations and translations. If k ≥ 51, then a ≤ 26. No interval
[a,a+3] starting from 1 through 26 has more than 17 classes.
That leaves 160 candidate (k,a) pairs for k = 2 through 50.
For each, allow only pieces of areas a through a+3 and ask if the
following recurrence succeeds on the full board with no classes used.

```text
cover(remaining unit triangles R, unused classes C, pieces left m):
    if m = 0: return R is empty
    if |C| < m or |R| < m*a or |R| > m*(a+3): return false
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
agreed for every window. The two searches used 1,248,331,655
and 2,688,797,021 visits respectively, counting a root for each part of a
split window. Their traversal orders and pruning differ. Only complete
windows or complete sets of parts count toward the exclusion.

The [sequence](https://oeis.org/A403341), the [author's code](https://github.com/ErikaRoldanRoa/sophie-taeuber-arp-problem)
and [subsequent computations](https://github.com/wxhbjsdfz-cell/sophie-taeuber-arp/tree/main/A403341)
provide further comparisons. Priority for this size is uncertain.
