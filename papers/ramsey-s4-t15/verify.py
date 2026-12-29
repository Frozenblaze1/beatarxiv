#!/usr/bin/env python3
"""Exact verifier for lower bounds on the classical Ramsey number R(4, 15).

A witness is a simple graph on n vertices with no clique of size 4 and no independent set of
size 15. Such a graph certifies R(4, 15) >= n + 1, and metric_value is n + 1.

Paper baseline: R(4, 15) >= 159 (Nagda, Raghavan and Thakurta, arXiv:2603.09172, Table 1; a
158-vertex graph, pinned in data/). Cited upper bound: R(4, 15) <= 364 (Radziszowski's survey
DS1 rev. 18, Table Ib).

Both properties are decided by the same exhaustive search on exact integer bitsets: a
k-clique search by branch and bound, run for k = 4 on the graph and on the complement graph
for independent sets. The bound is the standard colouring bound: if a vertex set is covered
by c sets of pairwise non-adjacent vertices, a clique takes at most one vertex from each, so
the set holds no clique larger than c. Before the search the vertices are renumbered (a
bijection, so nothing about the graph changes); the order only affects the running time.

Symmetry. The search for an independent 15-set goes through the vertices orbit by orbit.
The verifier tests a fixed list of candidate permutations, the block shifts of the given
vertex labels (see _block_shifts), and keeps those that it has checked to be automorphisms
of the graph. Orbits are taken under the group they generate; with no such automorphism
every orbit is a single vertex and the search is the plain one. The argument that one
representative per orbit is enough is given in verify_candidate. Nothing is taken on trust
from the witness: a graph without such a symmetry is checked in full, only more slowly.

Resource caps. n is at most MAX_N = 363 (with the cited upper bound, no graph on more
vertices can be a witness). The searches share one work counter: for every call of the
search, one unit plus one unit per vertex of its candidate set. If the counter passes
MAX_SEARCH_WORK the candidate is REJECTED with an error. The budget never causes an
acceptance; it only stops a hostile or very hard input from running for minutes.

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so rejection controls remain active under `python -O`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

CLIQUE_S = 4
IND_T = 15
BASELINE = 159  # R(4, 15) >= 159 from a 158-vertex graph (Nagda, Raghavan, Thakurta 2026)
MAX_BYTES = 1_000_000
MAX_N = 363  # the cited upper bound is R(4, 15) <= 364
MAX_SEARCH_WORK = 50_000_000  # shared by both searches; exceeding it rejects
WITNESS_KEYS = ("s", "t", "n", "edges")
PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_FILE = PROBLEM_DIR / "data" / "nagda_raghavan_thakurta_r415_n158.json"
BASELINE_N = 158
BASELINE_EDGES = 3742
# Self-test controls on the pinned baseline graph (see README.md).
# With the extra edge [0, 63] the set {0, 25, 63, 150} is a clique; no other K_4 appears.
ADDED_EDGE = [0, 63]
ADDED_CLIQUE = [0, 25, 63, 150]
# Without the edge [15, 20] the 15 vertices below are independent; no other 15-set is.
REMOVED_EDGE = [15, 20]
REMOVED_INDEPENDENT = [6, 15, 20, 29, 43, 50, 64, 73, 99, 112, 121, 135, 138, 147, 156]


class SearchBudgetExceeded(Exception):
    """Raised when the searches pass their shared work budget."""


def _is_strict_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def _no_nonfinite(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant {token!r} is not allowed")


def _load_json(path: Path) -> Any:
    """Read a JSON file strictly: size cap before decoding, no duplicate keys, no NaN/Infinity."""
    if not path.is_file():
        raise ValueError("not a regular file")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


def _parse(doc: Any) -> tuple[str, int, list[int]]:
    """Check the shape of a witness. Returns (error, n, adjacency bitsets); error is "" if fine."""
    if not isinstance(doc, dict):
        return "root must be a JSON object", 0, []
    unknown = sorted(key for key in doc if key not in WITNESS_KEYS)
    if unknown:
        return f"unknown key {unknown[0]!r}; the keys are s, t, n, edges", 0, []
    missing = [key for key in WITNESS_KEYS if key not in doc]
    if missing:
        return f"missing key {missing[0]!r}", 0, []

    s = doc["s"]
    t = doc["t"]
    n = doc["n"]
    if not _is_strict_int(s) or s != CLIQUE_S:
        return f"s must be exact integer {CLIQUE_S}", 0, []
    if not _is_strict_int(t) or t != IND_T:
        return f"t must be exact integer {IND_T}", 0, []
    if not _is_strict_int(n) or n < 1 or n > MAX_N:
        return f"n must be an exact integer in 1..{MAX_N}", 0, []

    edges_raw = doc["edges"]
    if not isinstance(edges_raw, list):
        return "edges must be a list of [u, v] pairs", 0, []
    max_edges = n * (n - 1) // 2
    if len(edges_raw) > max_edges:
        return f"simple graph on {n} vertices has at most {max_edges} edges", 0, []

    adj = [0] * n
    for idx, edge in enumerate(edges_raw):
        if not isinstance(edge, list) or len(edge) != 2:
            return f"edges[{idx}] must be a 2-element list [u, v]", 0, []
        u, v = edge
        if not _is_strict_int(u) or not _is_strict_int(v):
            return f"edges[{idx}] endpoints must be exact integers", 0, []
        if u < 0 or u >= n or v < 0 or v >= n:
            return f"edges[{idx}] endpoints must be in 0..{n - 1}", 0, []
        if u == v:
            return f"edges[{idx}] is a self-loop [{u}, {v}]", 0, []
        if (adj[u] >> v) & 1:
            return f"duplicate edge {[min(u, v), max(u, v)]}", 0, []
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return "", n, adj


def _search_order(adj: list[int]) -> list[int]:
    """Return the vertices in the order used by the searches; order[i] is the vertex at position i.

    Positions are filled from the last to the first. Each step takes, among the vertices not
    yet placed, one with the most neighbours among the vertices not yet placed (the smallest
    label on a tie). Any order gives the same verdict; this one keeps the search short.
    """
    n = len(adj)
    alive = (1 << n) - 1
    placed: list[int] = []
    while alive:
        best = -1
        best_deg = -1
        rest = alive
        while rest:
            lsb = rest & -rest
            rest ^= lsb
            v = lsb.bit_length() - 1
            deg = (adj[v] & alive).bit_count()
            if deg > best_deg:
                best_deg = deg
                best = v
        placed.append(best)
        alive ^= 1 << best
    placed.reverse()
    return placed


def _find_clique(
    adj: list[int], non: list[int], k: int, start: int, work: list[int], max_work: int
) -> list[int] | None:
    """Exhaustive search for a k-clique (k >= 1) inside the vertex set start (a bitset).

    adj[v] is the set of neighbours of v, and non[v] must be the set of vertices other than v
    that are not adjacent to v. Returns the vertices of a k-clique of the graph that lies
    inside start, or None if there is none. work[0] grows by one unit per call of the inner
    search and one per vertex of its candidate set; when it passes max_work the function
    raises SearchBudgetExceeded and the caller must reject.
    """

    def _search(cand: int, remaining: int, chosen: list[int]) -> list[int] | None:
        # Invariant: chosen is a clique, every vertex of cand is adjacent to every vertex of
        # chosen, and the task is to find `remaining` >= 1 pairwise adjacent vertices in cand.
        work[0] += 1 + cand.bit_count()
        if work[0] > max_work:
            raise SearchBudgetExceeded()
        # Take remaining - 1 classes out of cand. A class is built greedily and consists of
        # pairwise non-adjacent vertices, so a clique has at most one vertex in each class.
        left = cand
        classes = 1
        while classes < remaining and left:
            free = left
            while free:
                lsb = free & -free
                free &= non[lsb.bit_length() - 1]
                left ^= lsb
            classes += 1
        # cand minus left is covered by remaining - 1 classes and so holds no clique of size
        # `remaining`. Every such clique in cand therefore has a vertex in left.
        if remaining == 1:
            if left:
                return chosen + [left.bit_length() - 1]
            return None
        while left:
            v = left.bit_length() - 1
            child = cand & adj[v]
            if child.bit_count() >= remaining - 1:
                chosen.append(v)
                hit = _search(child, remaining - 1, chosen)
                if hit is not None:
                    return hit
                chosen.pop()
            # No clique of size `remaining` in cand contains v; drop v.
            cand ^= 1 << v
            left ^= 1 << v
        return None

    return _search(start, k, [])


def _is_automorphism(adj: list[int], perm: list[int]) -> bool:
    """True if perm is a bijection of the vertices that maps edges to edges and non-edges to non-edges."""
    n = len(adj)
    if sorted(perm) != list(range(n)):
        return False
    for v in range(n):
        image = 0
        row = adj[v]
        while row:
            lsb = row & -row
            row ^= lsb
            image |= 1 << perm[lsb.bit_length() - 1]
        # perm is a bijection, so this says: perm[u] ~ perm[v] exactly when u ~ v.
        if image != adj[perm[v]]:
            return False
    return True


def _block_shifts(adj: list[int]) -> list[list[int]]:
    """The block shifts of the given vertex labels that are automorphisms of the graph.

    For a divisor b >= 2 of n, cut 0..n-1 into consecutive blocks of b labels; the block shift
    sends each label to the next one in its block, and the last label of a block to the first.
    Every shift returned has passed _is_automorphism. A graph has such a symmetry only if its
    labels were chosen to show it; when none is found the list is empty and nothing is lost.
    """
    n = len(adj)
    shifts: list[list[int]] = []
    for b in range(2, n + 1):
        if n % b:
            continue
        perm = [v - v % b + (v % b + 1) % b for v in range(n)]
        if _is_automorphism(adj, perm):
            shifts.append(perm)
    return shifts


def _orbits(n: int, perms: list[list[int]]) -> list[list[int]]:
    """Orbits on 0..n-1 of the group generated by the given permutations.

    Each orbit is collected by applying the permutations until nothing new appears. Applying
    a permutation of a finite set repeatedly also reaches the images under its inverse, so
    this is the orbit under the whole group. With no permutations every orbit is one point.
    """
    seen = [False] * n
    orbits: list[list[int]] = []
    for v in range(n):
        if seen[v]:
            continue
        seen[v] = True
        orbit = [v]
        todo = [v]
        while todo:
            x = todo.pop()
            for perm in perms:
                y = perm[x]
                if not seen[y]:
                    seen[y] = True
                    orbit.append(y)
                    todo.append(y)
        orbits.append(orbit)
    return orbits


def _pairwise(adj: list[int], vertices: list[int], adjacent: bool) -> bool:
    """True if the vertices are distinct and every two of them are adjacent (or none are)."""
    if len(set(vertices)) != len(vertices):
        return False
    for i, u in enumerate(vertices):
        for v in vertices[i + 1:]:
            if bool((adj[u] >> v) & 1) != adjacent:
                return False
    return True


def verify_candidate(doc: Any, max_work: int = MAX_SEARCH_WORK) -> tuple[bool, list[str], int]:
    """Validate a simple graph on n vertices with no K_4 and no independent set of size 15.

    Returns (ok, errors, n + 1).
    """
    err, n, adj = _parse(doc)
    if err:
        return False, [err], 0

    # Renumber: position i holds vertex order[i]. g is the same graph on the positions.
    order = _search_order(adj)
    if sorted(order) != list(range(n)):
        return False, ["internal error: the search order is not a permutation of the vertices"], 0
    pos = [0] * n
    for i, v in enumerate(order):
        pos[v] = i
    g = [0] * n
    for i in range(n):
        row = adj[order[i]]
        for j in range(i):
            if (row >> order[j]) & 1:
                g[i] |= 1 << j
                g[j] |= 1 << i
    full = (1 << n) - 1
    co = [full ^ g[i] ^ (1 << i) for i in range(n)]  # the complement graph on the positions

    work = [0]
    hit: list[int] | None = None
    try:
        hit = _find_clique(g, co, CLIQUE_S, full, work, max_work)
        if hit is not None:
            clique = sorted(order[i] for i in hit)
            if len(clique) != CLIQUE_S or not _pairwise(adj, clique, True):
                return False, ["internal error: the clique search returned a set that is not a clique"], 0
            return False, [f"graph contains K_{CLIQUE_S} on vertices {clique}"], 0

        # Independent sets, orbit by orbit. The orbits are those of the group generated by the
        # verified block shifts (single vertices when there is none). Suppose an independent
        # set of size IND_T exists, and let O be the first orbit, in the order of the loop
        # below, that it meets. Some element of the group moves one of its vertices in O to
        # the representative r of O. The image is again independent, has the same size,
        # contains r, and still avoids all earlier orbits, because every element of the group
        # maps each orbit onto itself. So it is enough to look, for every orbit, for
        # IND_T - 1 pairwise non-adjacent vertices among the non-neighbours of r that lie
        # outside the earlier orbits. Any set found is checked again pair by pair.
        shifts = [[pos[perm[v]] for v in order] for perm in _block_shifts(adj)]
        orbits = sorted(_orbits(n, shifts), key=max, reverse=True)
        if sorted(x for orbit in orbits for x in orbit) != list(range(n)):
            return False, ["internal error: the orbits do not partition the vertices"], 0
        alive = full
        for orbit in orbits:
            r = max(orbit)
            hit = _find_clique(co, g, IND_T - 1, co[r] & alive, work, max_work)
            if hit is not None:
                hit = hit + [r]
                break
            for x in orbit:
                alive ^= 1 << x
    except SearchBudgetExceeded:
        return False, [
            f"the searches passed the work budget of {max_work} units before finishing; "
            "the graph is NOT accepted (resource cap, fails closed)"
        ], 0
    if hit is not None:
        ind_set = sorted(order[i] for i in hit)
        if len(ind_set) != IND_T or not _pairwise(adj, ind_set, False):
            return False, ["internal error: the search returned a set that is not independent"], 0
        return False, [f"graph contains independent set of size {IND_T} on vertices {ind_set}"], 0

    return True, [], n + 1


def beats_baseline(value: int) -> bool:
    return value > BASELINE


def _complete_multipartite(parts: list[int]) -> tuple[int, list[list[int]]]:
    """Order and edges of the complete multipartite graph with the given part sizes."""
    part_of: list[int] = []
    for idx, size in enumerate(parts):
        part_of.extend([idx] * size)
    n = len(part_of)
    edges = [[u, v] for u in range(n) for v in range(u + 1, n) if part_of[u] != part_of[v]]
    return n, edges


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    def _doc(edges: Any, n: Any, s: Any = CLIQUE_S, t: Any = IND_T) -> dict[str, Any]:
        return {"s": s, "t": t, "n": n, "edges": edges}

    try:
        baseline_doc = _load_json(BASELINE_FILE)
    except (OSError, ValueError, RecursionError) as exc:
        return fail(f"cannot load baseline {BASELINE_FILE.name}: {exc}")
    ok, errs, val = verify_candidate(baseline_doc)
    if not ok or val != BASELINE:
        return fail(f"baseline: ok={ok} val={val} errs={errs}")
    if beats_baseline(val) or beats_baseline(BASELINE) or not beats_baseline(BASELINE + 1):
        return fail("the comparison with the paper baseline is wrong")

    base_edges = [list(e) for e in baseline_doc["edges"]]
    base_n = baseline_doc["n"]
    if base_n != BASELINE_N or len(base_edges) != BASELINE_EDGES:
        return fail("the pinned baseline is not the expected graph")
    if ADDED_EDGE in base_edges or ADDED_EDGE[::-1] in base_edges:
        return fail("the added-edge control does not fit the pinned baseline")
    if REMOVED_EDGE not in base_edges:
        return fail("the removed-edge control does not fit the pinned baseline")

    # Small graphs that can be checked by hand. They sit exactly on the two thresholds.
    k3_n, k3_edges = _complete_multipartite([1, 1, 1])
    k4_n, k4_edges = _complete_multipartite([1, 1, 1, 1])
    turan_n, turan_edges = _complete_multipartite([14, 14, 14])
    wide_n, wide_edges = _complete_multipartite([14, 14, 15])
    four_n, four_edges = _complete_multipartite([14, 14, 13, 1])
    # Two blocks of size m: the first is the complete bipartite graph on its even and odd
    # labels, the second has no edges, and every vertex of the first block is joined to every
    # vertex of the second. No K_4; the largest independent set is the second block. The
    # shift inside the blocks of size m is an automorphism, so these exercise the orbit search.
    def _two_blocks(m: int) -> tuple[int, list[list[int]]]:
        edges = [[u, v] for u in range(m) for v in range(u + 1, m) if (v - u) % 2 == 1]
        edges += [[u, v] for u in range(m) for v in range(m, 2 * m)]
        return 2 * m, edges

    sym14_n, sym14_edges = _two_blocks(14)
    sym16_n, sym16_edges = _two_blocks(16)
    positives: list[tuple[str, Any, int]] = [
        ("K_3", _doc(k3_edges, k3_n), 4),
        ("14 isolated vertices", _doc([], 14), 15),
        ("complete 3-partite graph with parts 14, 14, 14", _doc(turan_edges, turan_n), 43),
        ("two blocks of 14 (bipartite block joined to an empty block)", _doc(sym14_edges, sym14_n), 29),
    ]
    for name, doc, want in positives:
        good_ok, good_errs, good_val = verify_candidate(doc)
        if not good_ok or good_val != want:
            return fail(f"positive control '{name}': ok={good_ok} val={good_val} errs={good_errs}")

    # The symmetry helpers on graphs where the answer is known.
    def _shift(n: int, b: int) -> list[int]:
        return [v - v % b + (v % b + 1) % b for v in range(n)]

    _, _, turan_adj = _parse(_doc(turan_edges, turan_n))
    _, _, sym16_adj = _parse(_doc(sym16_edges, sym16_n))
    _, _, base_adj = _parse(baseline_doc)
    if _block_shifts(turan_adj) != [_shift(42, b) for b in (2, 7, 14)]:
        return fail("block shifts of the complete 3-partite graph are not the shifts for b = 2, 7, 14")
    if sorted(sorted(o) for o in _orbits(42, _block_shifts(turan_adj))) != [
        list(range(0, 14)), list(range(14, 28)), list(range(28, 42))
    ]:
        return fail("the orbits of the complete 3-partite graph are not its three parts")
    if _block_shifts(sym16_adj) != [_shift(32, b) for b in (2, 4, 8, 16)]:
        return fail("block shifts of the two-block graph are not the shifts for b = 2, 4, 8, 16")
    if _block_shifts(base_adj) or [len(o) for o in _orbits(base_n, [])] != [1] * base_n:
        return fail("the pinned baseline should have no block shift, and no permutations give single orbits")
    if _is_automorphism(turan_adj, _shift(42, 3)) or _is_automorphism(turan_adj, [0] * 42):
        return fail("a non-automorphism or a non-bijection passed the automorphism check")

    # Complement of the baseline: the two colours swapped. It has no K_15 and no independent
    # 4-set, which is a witness for (15, 4) but not in this file format.
    present = {(u, v) for u, v in base_edges}
    comp_edges = [[u, v] for u in range(base_n) for v in range(u + 1, base_n) if (u, v) not in present]
    fewer_edges = [e for e in base_edges if e != REMOVED_EDGE]

    # Each control: (name, document, text that the first error must contain).
    negatives: list[tuple[str, Any, str]] = [
        ("K_4", _doc(k4_edges, k4_n), "contains K_4 on vertices [0, 1, 2, 3]"),
        ("15 isolated vertices", _doc([], 15), "independent set of size 15"),
        ("complete 3-partite graph with a part of 15", _doc(wide_edges, wide_n), "independent set of size 15"),
        ("complete 4-partite graph", _doc(four_edges, four_n), "contains K_4"),
        ("two blocks of 16 (an independent 16-set in the second orbit searched)", _doc(sym16_edges, sym16_n),
         "independent set of size 15"),
        ("two blocks of 14 with vertex 0 cut off from the second block (symmetry broken)",
         _doc([e for e in sym14_edges if e[0] != 0 or e[1] < 14], sym14_n),
         f"independent set of size 15 on vertices {[0] + list(range(14, 28))}"),
        ("baseline, one edge added (planted K_4)", _doc(base_edges + [ADDED_EDGE], base_n),
         f"contains K_4 on vertices {ADDED_CLIQUE}"),
        ("baseline, one edge removed", _doc(fewer_edges, base_n),
         f"independent set of size 15 on vertices {REMOVED_INDEPENDENT}"),
        ("baseline, n one too large (isolated vertex)", _doc(base_edges, base_n + 1), "independent set of size 15"),
        ("baseline, n one too small", _doc(base_edges, base_n - 1), "endpoints must be in"),
        ("baseline, colours swapped (complement graph)", _doc(comp_edges, base_n), "contains K_4"),
        ("baseline, s and t swapped", _doc(base_edges, base_n, s=IND_T, t=CLIQUE_S), "s must be"),
        ("wrong s", _doc(base_edges, base_n, s=5), "s must be"),
        ("wrong t", _doc(base_edges, base_n, t=16), "t must be"),
        ("float s", _doc(base_edges, base_n, s=4.0), "s must be"),
        ("bool t", _doc(base_edges, base_n, t=True), "t must be"),
        ("string t", _doc(base_edges, base_n, t="15"), "t must be"),
        ("duplicate edge", _doc(base_edges + [base_edges[0]], base_n), "duplicate edge"),
        ("edge listed in both directions", _doc(base_edges + [base_edges[0][::-1]], base_n), "duplicate edge"),
        ("self-loop", _doc([[0, 0]] + base_edges, base_n), "self-loop"),
        ("bool as int", _doc([[False, True]] + base_edges[1:], base_n), "exact integers"),
        ("float endpoint", _doc([[0, 1.0]] + base_edges[1:], base_n), "exact integers"),
        ("string endpoint", _doc([["0", "1"]] + base_edges[1:], base_n), "exact integers"),
        ("nested endpoint", _doc([[[0], 1]] + base_edges[1:], base_n), "exact integers"),
        ("negative endpoint", _doc([[-1, 1]] + base_edges[1:], base_n), "endpoints must be in"),
        ("endpoint equal to n", _doc([[0, base_n]] + base_edges[1:], base_n), "endpoints must be in"),
        ("3-element edge", _doc([[0, 1, 2]] + base_edges[1:], base_n), "2-element list"),
        ("edge as object", _doc([{"u": 0, "v": 1}] + base_edges[1:], base_n), "2-element list"),
        ("edges as object", _doc({"0": [0, 1]}, base_n), "edges must be a list"),
        ("adjacency matrix in place of the edge list", _doc([[0, 1, 0], [1, 0, 0], [0, 0, 0]], 3), "2-element list"),
        ("too many edges", _doc(base_edges, 2), "at most 1 edges"),
        ("bool n", _doc([], True), "n must be"),
        ("float n", _doc(base_edges, float(base_n)), "n must be"),
        ("n = 0", _doc([], 0), "n must be"),
        ("n above the cap", _doc([], MAX_N + 1), "n must be"),
        ("unknown key", dict(_doc(base_edges, base_n), adjacency=[]), "unknown key"),
        ("missing key", {"s": CLIQUE_S, "t": IND_T, "edges": base_edges}, "missing key"),
        ("wrong root type", base_edges, "root must be"),
    ]
    for name, doc, expect in negatives:
        bad_ok, bad_errs, _ = verify_candidate(doc)
        if bad_ok:
            return fail(f"negative control '{name}' was accepted")
        if not bad_errs or expect not in bad_errs[0]:
            return fail(f"negative control '{name}' failed for another reason: {bad_errs}")

    # The work budget must reject, never accept: the valid baseline with a tiny budget fails.
    cap_ok, cap_errs, _ = verify_candidate(baseline_doc, max_work=1000)
    if cap_ok or not cap_errs or "work budget" not in cap_errs[0]:
        return fail(f"a passed work budget did not reject: ok={cap_ok} errs={cap_errs}")

    print(
        f"OK: baseline R(4,15) >= {val} verified ({base_n} vertices), {len(positives)} small graphs "
        f"accepted, {len(negatives) + 1} rejection controls rejected."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness beats the pinned paper baseline {BASELINE} "
        "(not the live record; scripts/check_witness.py checks that).",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.error("provide a candidate JSON or use --self-test")

    try:
        doc = _load_json(args.candidate)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(doc)
    if not ok:
        for err in errs:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness ({val}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1

    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
