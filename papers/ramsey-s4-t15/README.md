# Ramsey Number `R(4, 15)`

- **Source of the baseline:** Ansh Nagda, Prabhakar Raghavan and Abhradeep Thakurta, *Reinforced Generation of Combinatorial Structures: Ramsey Numbers*, [arXiv:2603.09172](https://arxiv.org/abs/2603.09172) (v5, 21 April 2026, CC BY 4.0), Table 1, row `r = 4`, column `s = 15`: 159. The paper gives the previous bound as 158 (M. Tatarevic, personal communication, 2020).
- **Problem:** Maximize `n + 1` via an explicit simple graph on `n` vertices with no `K_4` and no independent set of size 15. Such a graph certifies `R(4, 15) >= n + 1`.
- **Paper baseline:** `R(4, 15) >= 159` (`data/nagda_raghavan_thakurta_r415_n158.json`, a graph on 158 vertices). It is the value in Table Ia of Radziszowski's dynamic survey *Small Ramsey Numbers* (DS1 revision 18 of 24 April 2026, reference [NaRT]).
- **Current record:** `R(4, 15) >= 190` (Poojan Vachharajani, 27 December 2026, `submissions/vachharajani_190.json`, a graph on 189 vertices).
- **Next target:** `R(4, 15) >= 191` (a graph on `>= 190` vertices).
- **Other side:** `R(4, 15) <= 364` (Angeltveit and McKay, as listed in Table Ib of DS1 revision 18; Table Ia of the same revision still prints the older 417).

## Definition

`R(s, t)` is the least `N` such that every simple graph on `N` vertices contains a clique of size `s` or an independent set of size `t`. A **clique** is a set of vertices that are pairwise adjacent; an **independent set** is a set of vertices that are pairwise non-adjacent. A simple graph on `n` vertices with no clique of size 4 and no independent set of size 15 shows `R(4, 15) > n`, that is `R(4, 15) >= n + 1`.

In the language of colourings: colour the edges of the graph red and the non-edges blue. The witness is then a red/blue colouring of the complete graph `K_n` with no red `K_4` and no blue `K_15`. The order matters here: the graph itself must be free of `K_4`, and its complement free of `K_15`.

## Witness format

```json
{"s": 4, "t": 15, "n": 189, "edges": [[0, 1], [0, 2], ...]}
```

- The object has exactly the keys `s`, `t`, `n` and `edges`. `s` is the integer 4 and `t` is the integer 15.
- `n` is the number of vertices, an integer from 1 to 363. The vertices are `0, ..., n - 1`.
- `edges` lists each edge once as `[u, v]`, in either orientation. Loops and repeated edges (also in reversed orientation) are rejected, as are booleans, floats, strings and out-of-range endpoints. An edge list cannot describe a non-symmetric adjacency; a 0/1 matrix in place of the list is rejected.
- `metric_value` is `n + 1`.
- The vertex labels do not change the verdict, but they can change the running time a great deal: see *Symmetry* below.

## Published results

The five graphs below are copied here, converted to the witness format and otherwise unchanged, and all are replayed by CI. The date of the 164 graph is the one in its registry certificate; the dates of the 163, 165 and 190 graphs are those of the commits that first show them, in UTC.

| Bound | Graph | Who | Date | File here |
|---|---|---|---|---|
| `>= 159` | 158 vertices, 3,742 edges, degrees 37 to 51 | Nagda, Raghavan, Thakurta (paper baseline) | 10 Mar 2026 (paper) | `data/nagda_raghavan_thakurta_r415_n158.json` |
| `>= 163` | 162 vertices, 3,809 edges, degrees 28 to 52 | Google Research (repository file, no paper) | 22 Oct 2026 (UTC) | `submissions/google_research_163.json` |
| `>= 164` | 163 vertices, 3,856 edges, degrees 31 to 52 | Kanthan, Basios, Lavender, Ledbetter | 13 Dec 2026 | `submissions/kanthan_et_al_164.json` |
| `>= 165` | 164 vertices, 3,899 edges, degrees 30 to 54 | James A. Liu | 19 Dec 2026 | `submissions/liu_165.json` |
| `>= 190` | 189 vertices, 4,914 edges, 52-regular | Poojan Vachharajani | 27 Dec 2026 | `submissions/vachharajani_190.json` |

- **163, Google Research.** The file `R(4, 15) >= 163.txt` in the directory `ramsey_number_bounds/improved_bounds` of the [google-research repository](https://github.com/google-research/google-research/tree/0d94f8c4d92678ce5f7a0eacae725f79174cfb03/ramsey_number_bounds/improved_bounds), SHA-256 `56f3cf76b87efe7d845b2bd59505d44638a9b49e04dfd33dcb4e86426cb4ec23`. Commit `0d94f8c` added it and removed the 159 file; the commit is dated 21 October 2026, 19:02 at UTC-7 (22 October, 02:02 UTC, which is the date the Leaps in Bounds registry uses) and has the message "Add new Ramsey number lower bound graphs and update R(4, 15) bound." Neither the repository nor any paper we found says who found the graph or how, so the record is credited to Google Research. The registry's graph6 copy (`ramsey-4-15-lower-163.g6`) converts to the same edge list.
- **164, Kanthan, Basios, Lavender and Ledbetter.** Certificate [`ramsey-4-15-lower-164`](https://github.com/daniel-munro/leaps-in-bounds/blob/dd537daa19da80a94a0e3ee7e8b9321bdba5519f/certificates/ramsey/ramsey-4-15-lower-164.yml) in the Leaps in Bounds registry (MIT), added on 13 December 2026; graph6 file SHA-256 `193c7fc184dd3e69aaceca44e2ccda03697448eb09a118ee2c423dcd7f819c5c`. The same bytes are `graph/r4-15.g6` in the authors' own [repository](https://github.com/turintech/ramsey-r5-10/tree/aa515bb4535ba422eeb4827fa15e80598edb6ae5) (colourings and papers CC BY 4.0), which also holds the source of their paper *Lower bounds for four classical Ramsey numbers* ([arXiv:2612.34717](https://arxiv.org/abs/2612.34717), manuscript dated 19 December 2026). By the paper's table the graph was found by computer search on 11 December and posted on 13 December. The paper counts 14,486 triangles in it; so does a count made for this folder.
- **165, James A. Liu.** [`graphs/K4_K15_n164.g6`](https://github.com/jamesal1/ramsey_records/blob/5b1f75f7a19d85b54b50cf29472123e931fbcd10/records/K4_K15_n164.md) in the repository `ramsey_records` (Apache-2.0), SHA-256 `5a42625f9b0594ea9f02a98b98cbc6dbedad9c9aae14a8fd0ce23e0419d92747`. The repository's page for it says it was found on 13 December 2026 by a tabu search adapted from the search program that the authors of the baseline paper published for `R(4, 13)`; the graph first appears in the commit `5b1f75f` of 19 December 2026. The Leaps in Bounds registry did not list it when read on 29 December 2026; its notes say that it reviewed this repository as of the commit of 10 December.
- **190, Poojan Vachharajani.** [`graphs/R4_15_n189.g6`](https://github.com/pj-mathematician/ramsey-lower-bounds/blob/37029d79cd80672cf50f9b038f9a8815e2df1dbc/graphs/R4_15_n189.g6) in the repository `ramsey-lower-bounds` (Apache-2.0), SHA-256 `de7559e2e0d0f0ba57ee32a18165707f188797efcd45b7b12bc70c0eea7a1c20`, unchanged since its first commit `37029d7` of 27 December 2026. The repository's README says the dataset was prepared with AI assistance and has had no external review yet; it also gives a Zenodo DOI ([10.5281/zenodo.25695017](https://doi.org/10.5281/zenodo.25695017)), which was not opened here. The graph was uploaded to the [Ramsey Graph Repository](https://www.ramseygraphs.org/cell/4/15) on 28 December, where it was still marked as not checked a day later. **Because the claim is so recent, it was checked here with extra care**; see *How the record graph was checked* below.

No judgement on priority is made. The 164 and 165 graphs were both found in the same week by their finders' accounts; the order above is the order in which they became public.

### The 189-vertex graph

The graph is fully described by a short rule, given in the repository's note and confirmed here by rebuilding the graph from it. Vertex `21u + x` stands for the pair `(u, x)` with a block number `u` in `0..8` and a label `x` in `Z/21`.

- Two vertices `(u, x)` and `(u, y)` of the same block are adjacent when `y - x` is a unit modulo 21, that is one of `1, 2, 4, 5, 8, 10, 11, 13, 16, 17, 19, 20`.
- For blocks `u < v`, the vertices `(u, x)` and `(v, y)` are adjacent when `y - x` is one of `3, 6, 7, 12, 14` modulo 21.

Adjacency depends only on the two blocks and on the difference of the labels. So adding 1 to every label (within each block, modulo 21) is an automorphism. In the numbering `21u + x` this is the block shift for blocks of 21 consecutive labels, which the verifier finds by itself.

## Where the pinned graphs come from

**Baseline (158 vertices).** The paper points to the directory `ramsey_number_bounds/improved_bounds` of the google-research repository for its adjacency matrices. The file `R(4, 15) >= 159.txt` was added there in commit [`62d471c`](https://github.com/google-research/google-research/tree/62d471c0e73cbb808f5bd0341e1d5aa3a5a41ea0/ramsey_number_bounds/improved_bounds) (12 February 2026), was never changed, and was removed by commit `0d94f8c` on 22 October 2026 (UTC), so it is no longer in the current tree. It was read from the repository history (git blob `c77edb50032f90c60b6200ea50ca6209979e05da`, file SHA-256 `8b566457877ae7f56583db0db10a755c3ccc0a6979ec86f07b87cd12f05c8597`). It is a 0/1 matrix as printed by numpy. The graph has 158 vertices, 3,742 edges and 14,121 triangles.

The conversion reads every `0`/`1` character in row-major order, checks that the matrix is symmetric with a zero diagonal, and writes each pair `u < v` with a 1 as an edge `[u, v]`, sorted, as one line of compact JSON. The 162-vertex graph was converted the same way (with `n = 162`).

```python
import json
text = open("R(4, 15) >= 159.txt", encoding="ascii").read()
digits = [c for c in text if c in "01"]
n = 158
rows = [digits[i * n:(i + 1) * n] for i in range(n)]
if len(digits) != n * n or any(rows[i][i] != "0" or rows[i][j] != rows[j][i] for i in range(n) for j in range(n)):
    raise SystemExit("not a symmetric n x n matrix with a zero diagonal")
edges = [[i, j] for i in range(n) for j in range(i + 1, n) if rows[i][j] == "1"]
doc = {"s": 4, "t": 15, "n": n, "edges": edges}
open("nagda_raghavan_thakurta_r415_n158.json", "w").write(json.dumps(doc, separators=(",", ":")) + "\n")
```

The repository's README releases its datasets under CC BY 4.0 and its source files under Apache-2.0, and its LICENSE file is Apache-2.0; the `ramsey_number_bounds` directory has no licence statement of its own. The paper is CC BY 4.0. Credit for the 158-vertex graph goes to the authors of the paper.

**The three graph6 files** were converted with the following script, which keeps the vertex numbering of the file and sorts the edges:

```python
import json, sys
s = open(sys.argv[1]).readline().strip()
b = [ord(c) - 63 for c in s]
n = (b[1] << 12) | (b[2] << 6) | b[3]      # graph6 header for 63 <= n <= 258047
bits = [(x >> i) & 1 for x in b[4:] for i in range(5, -1, -1)]
edges, k = [], 0
for j in range(1, n):
    for i in range(j):
        if bits[k]:
            edges.append([i, j])
        k += 1
edges.sort()
doc = {"s": 4, "t": 15, "n": n, "edges": edges}
open(sys.argv[2], "w").write(json.dumps(doc, separators=(",", ":")) + "\n")
```

## Verifier

`verify.py` reads the witness, rejects malformed input, and then runs one exhaustive search on exact integer bitsets, first for a `K_4` in the graph and then for independent sets in the same way on the complement graph (`u` and `v` are adjacent in the complement when `u != v` and `[u, v]` is not an edge).

**The search.** The search looks for `k` pairwise adjacent vertices inside a given vertex set. At each step it holds a clique `C` and the set `P` of common neighbours of `C` that are still allowed, and must find `r` more pairwise adjacent vertices inside `P`. It takes `r - 1` classes out of `P`; each class is built greedily and consists of pairwise non-adjacent vertices, so a clique has at most one vertex in each class. The classes together therefore hold no clique of size `r`, and every clique of size `r` in `P` contains one of the vertices left over. The search tries each left-over vertex `v` in turn (a clique of size `r - 1` among the neighbours of `v` in `P`) and then removes `v` from `P`. When no vertex is left over, `P` holds no clique of size `r`. Nothing else is pruned, apart from skipping a vertex with fewer than `r - 1` neighbours in `P`.

**Vertex order.** Before the search the vertices are renumbered; a renumbering is a bijection and does not change the graph. Positions are filled from the last to the first, each time with a vertex that has the most neighbours among the vertices not yet placed. On the 162- and 163-vertex graphs above it needs half the work of the file's own order, or less. Any set the search reports is translated back to the labels of the file and checked again pair by pair before it is printed.

**Symmetry.** A graph on about 190 vertices with no usable symmetry is beyond what this search can do in a minute of Python: the 189-vertex record graph needs 382,542,117 work units (about 110 s) when treated that way. The verifier therefore looks for one simple kind of symmetry itself, and uses it only after checking it:

1. For every divisor `b >= 2` of `n`, the *block shift* is the permutation that cuts the labels `0..n-1` into consecutive blocks of `b` labels and sends each label to the next one in its block, the last label of a block going to the first. The verifier tests each of these permutations edge by edge and keeps the ones that are automorphisms of the graph (they map edges to edges and non-edges to non-edges).
2. It computes the orbits of the group generated by the kept shifts. With no shift kept, every orbit is a single vertex.
3. It goes through the orbits in a fixed order. For each orbit it takes one vertex `r` and looks for 14 pairwise non-adjacent vertices among the non-neighbours of `r` that lie outside the orbits already done.

Why step 3 misses nothing: suppose an independent set `S` of size 15 exists, and let `O` be the first orbit in that order that `S` meets. Some element `g` of the group moves a vertex of `S` in `O` to the chosen vertex `r` of `O`. Then `g(S)` is again an independent set of size 15, it contains `r`, and it still avoids all earlier orbits, because every element of the group maps each orbit onto itself. So `g(S)` minus `r` is one of the sets that step 3 looks for at the orbit `O`.

The witness cannot assert a symmetry: there is no field for it, and only permutations that pass the test in step 1 are used. A graph whose labels show no block shift is checked in full by the same search, with every vertex an orbit of its own. Whoever submits a graph with a fixed-point-free automorphism whose cycles all have the same length can number the vertices along the cycles so that it becomes a block shift. The `K_4` search does not use symmetry; it is cheap. A block shift alone may not be enough. The record graph numbered along the third power of its shift (b = 7, 27 orbits) or the seventh power (b = 3, 63 orbits) runs into the cap, and with its nine blocks in another order it needs between 24.4 and 33.9 million units.

**Resource caps.** Two caps keep a hostile file from running for minutes:

- `n <= 363`. Given the cited upper bound `R(4, 15) <= 364`, no graph on more vertices can be a witness.
- The searches share a counter: for every call of the search, one unit plus one unit per vertex of the set `P` it was called with. After 50,000,000 units the candidate is rejected with an error. The cap only ever rejects. A valid graph that needs more would need a maintainer `fix:` PR for the verifier, not a weaker check. The symmetry test itself is not counted; for each divisor of `n` it visits every edge at most twice.

Work and time, measured on a shared 4-core machine (2.8 GHz Xeon) under `python3 -I -O`:

| Input | Work units | Time |
|---|---|---|
| `--self-test` | | 2.2 s |
| baseline, 158 vertices | 7,719,221 | 2.1 s |
| 162 vertices (163) | 16,129,616 | 4.4 s |
| 163 vertices (164) | 15,299,463 | 4.5 s |
| 164 vertices (165) | 16,448,719 | 4.4 s |
| 189 vertices (190), block shift `b = 21` found, 9 orbits | 26,755,839 | 7 to 8 s |
| a search that runs into the cap | 50,000,000 | 13 to 15 s |

The slowest rate seen was 3.2 million units per second, with bitsets padded to 363 vertices.

**How the record graph was checked.** Beyond `verify.py` itself, on 2026-12-29:

1. The same search with the symmetry step left out finished after 382,542,117 units (about 110 s) and found no `K_4` and no independent 15-set.
2. A separate script with the search of the sibling benchmark `ramsey-s5-t10` (its own file reading, the order of the file, no symmetry) also found neither, after 1,042,104,103 of that search's work units (442 s).
3. A third search (it computes the independence number of growing vertex sets one vertex at a time and uses those values as extra bounds, next to the colouring bound) gave independence number exactly 14, in two different vertex orders.
4. The graph was rebuilt from the rule above and compared edge by edge.
5. When one edge and its 20 shifted copies are removed so that an independent 15-set appears while the symmetry stays, `verify.py` finds such a set (tried for five edges).

The repository's own checkers and Lean files were read but not run. The other three record graphs were also checked with the script of item 2.

**Self-test.** The self-test replays the pinned baseline, accepts four small graphs and rejects 39 controls. The small graphs sit on the two thresholds: `K_3` and 14 isolated vertices are accepted, `K_4` and 15 isolated vertices are rejected; the complete 3-partite graph with parts 14, 14, 14 is accepted (value 43), and it is rejected when one part has 15 vertices or when one vertex is moved into a fourth part. On the baseline:

- the single edge `[0, 63]` added: exactly one `K_4` appears, on `0, 25, 63, 150`, and the error must name it;
- the single edge `[15, 20]` removed: exactly one independent 15-set appears, `6, 15, 20, 29, 43, 50, 64, 73, 99, 112, 121, 135, 138, 147, 156`, and the error must name it;
- `n` one too high (the extra isolated vertex completes an independent 15-set) and one too low;
- the complement graph (colours swapped), and `s` and `t` swapped;
- a duplicate edge, the same edge in both orientations, a loop, boolean, float, string and nested endpoints, a 0/1 matrix in place of the edge list, an unknown key, a missing key;
- the valid baseline run with a budget of 1,000 units.

For the symmetry step the self-test uses a graph made of two blocks of `m` labels: the first block is complete bipartite between its even and odd labels, the second has no edges, and every vertex of the first block is adjacent to every vertex of the second. It has no `K_4`, its largest independent set is the second block, and the block shift for `b = m` is an automorphism. With `m = 14` it is accepted (value 29). With `m = 16` it is rejected, and the independent set lies in the orbit that is searched second. With `m = 14` and the edges from vertex 0 to the second block removed, the symmetry is gone and the only independent 15-set is vertex 0 with the second block; the error must name it. The self-test also checks the list of block shifts found for two of these graphs, the orbits of the 3-partite graph, that the baseline has no block shift, and that a non-automorphism and a non-bijection fail the test of step 1.

## Verification

```bash
python3 -I -O papers/ramsey-s4-t15/verify.py --self-test
python3 scripts/check_witness.py ramsey-s4-t15 <candidate.json>
```
