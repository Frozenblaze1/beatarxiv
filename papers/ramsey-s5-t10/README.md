# Ramsey Number `R(5, 10)`

- **Source of the baseline:** Geoffrey Exoo and Milos Tatarevic, *New Lower Bounds for 28 Classical Ramsey Numbers*, Electronic Journal of Combinatorics 22(3) (2015), #P3.11, [doi:10.37236/5254](https://doi.org/10.37236/5254), [arXiv:1504.02403](https://arxiv.org/abs/1504.02403). Table 1 lists `R(5,10)`: old bound 144, new bound 149; Section 3.3.1 describes the 148-vertex colouring.
- **Problem:** Maximize `n + 1` via an explicit simple graph on `n` vertices with no `K_5` and no independent set of size 10. Such a graph certifies `R(5, 10) >= n + 1`.
- **Paper baseline:** `R(5, 10) >= 149`. It is still the value in Table Ia of Radziszowski's dynamic survey *Small Ramsey Numbers* (DS1 revision 18 of 24 April 2026, reference [ExT]).
- **Current record:** `R(5, 10) >= 150` (Alexander Russell, 8 December 2026, `submissions/russell_150.json`).
- **Next target:** `R(5, 10) >= 151` (a graph on `>= 150` vertices).
- **Other side:** `R(5, 10) <= 381` (Angeltveit and McKay, as listed in Table Ib of DS1 revision 18; Table Ia of the same revision still prints the older 442).

## Definition

`R(s, t)` is the least `N` such that every simple graph on `N` vertices contains a clique of size `s` or an independent set of size `t`. A **clique** is a set of vertices that are pairwise adjacent; an **independent set** is a set of vertices that are pairwise non-adjacent. A simple graph on `n` vertices with no clique of size 5 and no independent set of size 10 shows `R(5, 10) > n`, that is `R(5, 10) >= n + 1`.

In the language of colourings: colour the edges of the graph red and the non-edges blue. The witness is then a red/blue colouring of the complete graph `K_n` with no red `K_5` and no blue `K_10`. The order matters here: the graph itself must be free of `K_5`, and its complement free of `K_10`.

## Witness format

```json
{"s": 5, "t": 10, "n": 149, "edges": [[0, 1], [0, 3], ...]}
```

- The object has exactly the keys `s`, `t`, `n` and `edges`. `s` is the integer 5 and `t` is the integer 10.
- `n` is the number of vertices, an integer from 1 to 380. The vertices are `0, ..., n - 1`.
- `edges` lists each edge once as `[u, v]`, in either orientation. Loops and repeated edges (also in reversed orientation) are rejected, as are booleans, floats, strings and out-of-range endpoints.
- `metric_value` is `n + 1`.

## Published results

- **R(5, 10) ≥ 150**, Alexander Russell, 8 December 2026: certificate [`ramsey-5-10-lower-150`](https://github.com/daniel-munro/leaps-in-bounds/blob/8264f218e9945e2a70bffb4640cb5af5ff72e1d6/certificates/ramsey/ramsey-5-10-lower-150.yml) in the Leaps in Bounds registry, and the same file in Russell's own [repository](https://github.com/AlexxRussell/ramsey-lower-bounds/tree/0290c21ef1e17b917bb46c6715511ab840a4472d) (`R5_10_K149.g6`, commit of the same day). `submissions/russell_150.json` is that graph6 file (SHA-256 `c745fdf3ba240dee0a0e70245a6d539d8922ddaaf6f1a536aa29aa378eab87ab`), converted to an edge list and otherwise unchanged: 149 vertices, 4,324 edges, degrees 55 to 62. The certificate says it was found by heuristic local search starting from previously known constructions, with AI agents assisting. Both repositories are under the [MIT licence](https://github.com/daniel-munro/leaps-in-bounds/blob/8264f218e9945e2a70bffb4640cb5af5ff72e1d6/LICENSE). This is the first public posting of the bound that we found.
- **The same bound, independently:** Leslie Kanthan, Mike Basios, Greg Lavender and Carl Ledbetter, *Lower bounds for four classical Ramsey numbers*, [arXiv:2612.34717](https://arxiv.org/abs/2612.34717) (manuscript dated 19 December 2026; a third-party index gives 21 December as its arXiv submission date, and arXiv itself could not be read when this was written), give a different 149-vertex graph with 4,281 edges ([repository](https://github.com/turintech/ramsey-r5-10/tree/aa515bb4535ba422eeb4827fa15e80598edb6ae5), `graph/r5-10.g6`, CC BY 4.0). By the paper's own table it was found on 4 December and posted on 9 December; the timestamp of 4 December covers a manifest that is not published. This verifier accepts that graph too (value 150). It is not copied here, and no judgement on priority is made.

## What is pinned, and why the baseline is a hash only

The 2015 graph is the file `g510.148` in the data archive of the journal article and on Exoo's page `cs.indstate.edu/ge/RAMSEY/ExTa`. Neither place states a licence, so the graph is **not copied here**. Instead:

- [`data/baseline.json`](data/baseline.json) records the value 149 and a SHA-256 of the graph's edge list in the witness format. The hash was computed from the copy in the Leaps in Bounds registry (`certificates/ramsey/ramsey-5-10-lower-149.g6`, 148 vertices, 4,224 edges, file SHA-256 `cf8c91fde2836b2104f57981b00217f0a3b4cb2313719384835a4e1b725f4419`). The registry's certificate says this is the complement of the 1-entries of `g510.148`. The original file was not downloaded for this folder.
- [`data/example_n101.json`](data/example_n101.json) is a valid witness made for this folder: the circulant graph on `Z_101` in which `x` and `y` are adjacent when `x - y` or `y - x` is, modulo 101, one of `4, 9, 10, 11, 15, 21, 23, 25, 26, 28, 31, 37, 39, 40, 45, 46, 47, 48, 49`. It has 101 vertices and 1,919 edges, every vertex has degree 38, and it certifies only `R(5, 10) >= 102`. It was found by drawing random step sets and testing each one. It shows the file format and gives the self-test a real graph to check; the self-test rebuilds it from the step list and compares.
- [`data/pins.json`](data/pins.json) pins both files.

To replay the baseline yourself, download the registry file (or convert `g510.148`), save the following as `g6_to_json.py`, and run it:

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
json.dump({"s": 5, "t": 10, "n": n, "edges": edges}, open(sys.argv[2], "w"))
```

```bash
python3 -I g6_to_json.py ramsey-5-10-lower-149.g6 baseline_n148.json
python3 -I -O papers/ramsey-s5-t10/verify.py --check-baseline baseline_n148.json
```

This was done on 2026-12-29: the converted graph matched the pinned hash and verified with value 149. The same snippet turns Russell's graph6 file into `submissions/russell_150.json` (up to the order of the edges).

## Verifier

`verify.py` reads the witness, rejects malformed input, and then runs one exhaustive search twice on exact integer bitsets:

1. `K_5`: a clique search for 5 pairwise adjacent vertices in the graph.
2. Independent 10-set: the same search for 10 pairwise adjacent vertices in the complement graph (`u` and `v` are adjacent in the complement when `u != v` and `[u, v]` is not an edge).

The search is a depth-first branch and bound. At each step it holds a clique `C` and the set `P` of common neighbours of `C`, and must find `r` more pairwise adjacent vertices inside `P`. It colours `P` greedily: each colour class is a set of pairwise non-adjacent vertices, so a clique contains at most one vertex of each class. If the vertices still to be tried are covered by fewer than `r` classes, no clique of the required size exists there and the branch is closed. Nothing else is pruned, so a search that ends without a clique proves that there is none.

Two resource caps keep a hostile file from running for minutes:

- `n <= 380`. Given the cited upper bound `R(5, 10) <= 381`, no graph on more vertices can be a witness.
- The two searches share a counter: one work unit for every call of the search and one for every vertex it colours. After 30,000,000 units the candidate is rejected with an error. The record graph needs 2,352,207 units (44,114 for `K_5`), the example 169,687. The cap only ever rejects. A valid graph that needs more would need a maintainer `fix:` PR for the verifier, not a weaker check.

Measured on a shared 4-core machine: self-test 0.2 s, replay of the record graph 1.1 s. The slowest input tried was a 380-vertex graph built to exhaust the budget (the join of a blown-up 5-cycle with a complete bipartite graph, which has no `K_5` but many `K_4`): rejected after 11 s. At the slowest rate seen (2.0 million units per second) the budget lasts 15 s.

The self-test checks the pinned example, three small graphs that must be accepted and 35 controls that must be rejected. The small graphs sit on the two thresholds: `K_4` and 9 isolated vertices are accepted, `K_5` and 10 isolated vertices are rejected; the complete 4-partite graph with parts 9, 9, 9, 9 is accepted (value 37), and it is rejected when one part has 10 vertices or when one vertex is moved into a fifth part. On the example: the single edge `[0, 4]` removed (the independent 10-set `0, 3, 4, 6, 20, 22, 63, 85, 87, 99` appears), the single edge `[0, 1]` added (a `K_5` appears on `0, 1, 46, 55, 92`), `n` one too high (the extra isolated vertex completes an independent 10-set) and one too low, the complement graph (colours swapped), `s` and `t` swapped, a duplicate edge in both orientations, a loop, boolean, float, string and nested endpoints, an unknown key, and the valid example run with a budget of 1,000 units.

## Verification

```bash
python3 -I -O papers/ramsey-s5-t10/verify.py --self-test
python3 scripts/check_witness.py ramsey-s5-t10 <candidate.json>
```
