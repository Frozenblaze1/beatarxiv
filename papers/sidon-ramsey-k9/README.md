# Sidon–Ramsey number SR(9)

`SR(k)` is the least positive integer `n` such that `[1, n]` cannot be partitioned into at most `k` Sidon sets (sets with all unordered pair sums `a + b`, `a <= b`, distinct). An explicit partition of `[1, N]` into at most nine Sidon sets certifies `SR(9) >= N + 1`.

**Closed at 103.** [Roldán-Pensado, Raggi and Garibay](https://arxiv.org/abs/2611.41715v2)
gave a partition of `[1, 102]` and an upper bound of 109.
[Shmalo](https://doi.org/10.5281/zenodo.25183403) reduced the upper bound to 108.
[Yang, Theorem 1](https://hexagonmath.org/2612.05269v2) then excluded a
partition of `[1, 103]`. Every longer partition would restrict to one on
those 103 positions.

## Checking the upper bound

The board verifier checks the partition on 102 points. For the exclusion,
we separately reran the C++ program in Appendix A of [Yang's v2 source](https://hexagonmath.org/src/2612.05269v2).
The program enumerates the largest possible classes, then searches the
remaining points for an exact cover. Four or five classes of size 12 fix
the remaining class sizes. The six-class case also allows further classes of size 12.

Extract the listing as `cover.cpp` (SHA-256 `33474bb3d5601bcf06ad63b88da0ce095a21ced09370584c7ea5640afdf6ec65`).
We used GCC 13.3 on x86-64 and these commands.

```sh
g++ -std=c++17 -O3 -march=x86-64-v3 -pthread -static -Wall -Wextra cover.cpp -o yang
./yang 8 2 3 6
./yang 9 6 4 6
```

Both runs completed with exit code zero. All seven rows matched the family,
transfer and final-test counts in Section 5. For nine colours the program
tested 21,455 final rows and found no partition. This reproduces the author's
computation with the same implementation. It gives no independent check of
the search code.

## Witness and verification

JSON object `{"parts": [[...], ...]}` with one to nine nonempty integer lists partitioning `[1, N]`. Score is `N + 1`.

The normalized baseline SHA-256 is `1bdf887fb7f5261143cede844ab2056665903186e062179dddd8875a920aa96f`.

```sh
python3 -I -O papers/sidon-ramsey-k9/verify.py --self-test
python3 scripts/check_witness.py sidon-ramsey-k9 papers/sidon-ramsey-k9/data/baseline.json --valid-only
```

## Sources

- [Roldán-Pensado, Raggi and Garibay (2026), arXiv:2611.41715v2](https://arxiv.org/abs/2611.41715v2)
- [Yitzchak Shmalo (2026), Nine Sidon sets do not partition {1,...,108}](https://doi.org/10.5281/zenodo.25183403)
- [Yang-Guang Yang (2026), The eight- and nine-colour Sidon–Ramsey numbers, v2](https://hexagonmath.org/2612.05269v2)
- [Authors' certificate `lower_partitions.json` (key `9`) at commit `6f26072`](https://github.com/mraggi/sidon-ramsey-verification/blob/6f2607208a3315d1db6bd29762575250f7f7c230/lower_partitions.json)

## Upstream witness license

The upstream witness data retains the following license and copyright notice.

```text
MIT License

Copyright (c) 2026 Edgardo Roldán, Miguel Raggi and Tania Garibay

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
