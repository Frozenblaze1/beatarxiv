#!/usr/bin/env python3
"""Exact verifier for lower bounds on the classical Ramsey number R(5, 10).

A witness is a simple graph on n vertices with no clique of size 5 and no independent set of
size 10. Such a graph certifies R(5, 10) >= n + 1, and metric_value is n + 1.

Paper baseline: R(5, 10) >= 149 (Exoo and Tatarevic, Electron. J. Combin. 22(3) (2015),
#P3.11, Table 1; a 148-vertex graph). That graph carries no licence at its sources, so only
a SHA-256 of it is pinned here; see README.md. Cited upper bound: R(5, 10) <= 381.

Both properties are decided by the same exhaustive search on exact integer bitsets: a
k-clique search by branch and bound with a greedy colouring bound, run for k = 5 on the
graph and for k = 10 on the complement graph. The bound is the standard one: if a vertex
set is partitioned into c sets of pairwise non-adjacent vertices, a clique takes at most one
vertex from each, so the set holds no clique larger than c.

Resource caps. n is at most MAX_N = 380 (with the cited upper bound, no graph on more
vertices can be a witness). The two searches share one work counter: one unit for every call
of the search and one for every vertex it colours. If the counter passes MAX_SEARCH_WORK the
candidate is REJECTED with an error. The budget never causes an acceptance; it only stops a
hostile or very hard input from running for minutes.

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so rejection controls remain active under `python -O`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

CLIQUE_S = 5
IND_T = 10
BASELINE = 149  # R(5, 10) >= 149 from a 148-vertex graph (Exoo and Tatarevic 2015)
MAX_BYTES = 1_000_000
MAX_N = 380  # the cited upper bound is R(5, 10) <= 381
MAX_SEARCH_WORK = 30_000_000  # shared by both searches; exceeding it rejects
WITNESS_KEYS = ("s", "t", "n", "edges")
PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_RECORD = PROBLEM_DIR / "data" / "baseline.json"
# Canonical SHA-256 (see canonical_sha256) of the 148-vertex graph of Exoo and Tatarevic.
BASELINE_SHA256 = "b3645bcbf849b428cdcd67ba75b03cb8b3de2e3855db9ae3a093104605023603"
# The shipped example: the circulant graph on Z_101 with these steps (see README.md).
EXAMPLE_PATH = PROBLEM_DIR / "data" / "example_n101.json"
EXAMPLE_N = 101
EXAMPLE_STEPS = [4, 9, 10, 11, 15, 21, 23, 25, 26, 28, 31, 37, 39, 40, 45, 46, 47, 48, 49]
EXAMPLE_VALUE = 102
# Self-test controls on the example. Without the edge [0, 4] the set
# {0, 3, 4, 6, 20, 22, 63, 85, 87, 99} is independent; with the extra edge [0, 1] the set
# {0, 1, 46, 55, 92} is a clique.
REMOVED_EDGE = [0, 4]
ADDED_EDGE = [0, 1]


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


def _find_clique(adj: list[int], k: int, work: list[int], max_work: int) -> list[int] | None:
    """Exhaustive search for a k-clique in the graph with adjacency bitsets adj.

    Returns the vertices of a k-clique, or None if the graph has no k-clique. work[0] counts
    one unit per call of the inner search and one per vertex coloured; when it passes
    max_work the function raises SearchBudgetExceeded and the caller must reject.
    """

    def _search(cand: int, remaining: int, chosen: list[int]) -> list[int] | None:
        # Invariant: chosen is a clique, cand is a set of common neighbours of chosen, and
        # the task is to find `remaining` pairwise adjacent vertices inside cand.
        work[0] += 1
        if remaining == 0:
            return list(chosen)
        size = cand.bit_count()
        if size < remaining:
            return None
        work[0] += size
        if work[0] > max_work:
            raise SearchBudgetExceeded()
        # Greedy colouring of cand. Every colour class is a set of pairwise non-adjacent
        # vertices, so a clique takes at most one vertex from each class. order lists the
        # vertices class by class; bound[i] is the number of classes that cover order[0..i].
        order: list[int] = []
        bound: list[int] = []
        uncoloured = cand
        colours = 0
        while uncoloured:
            colours += 1
            free = uncoloured
            while free:
                lsb = free & -free
                v = lsb.bit_length() - 1
                free &= ~(lsb | adj[v])
                uncoloured ^= lsb
                order.append(v)
                bound.append(colours)
        for idx in range(len(order) - 1, -1, -1):
            # Here cand is exactly the set order[0..idx]; it is covered by bound[idx] classes
            # and so holds no clique larger than bound[idx].
            if bound[idx] < remaining:
                return None
            v = order[idx]
            chosen.append(v)
            hit = _search(cand & adj[v], remaining - 1, chosen)
            if hit is not None:
                return hit
            chosen.pop()
            # Every clique through v inside cand has been ruled out; drop v.
            cand ^= 1 << v
        return None

    return _search((1 << len(adj)) - 1, k, [])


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


def verify_candidate(doc: Any, max_work: int = MAX_SEARCH_WORK) -> tuple[bool, list[str], int]:
    """Validate a simple graph on n vertices with no K_5 and no independent set of size 10.

    Returns (ok, errors, n + 1).
    """
    err, n, adj = _parse(doc)
    if err:
        return False, [err], 0

    work = [0]
    try:
        clique = _find_clique(adj, CLIQUE_S, work, max_work)
        if clique is not None:
            return False, [f"graph contains K_{CLIQUE_S} on vertices {sorted(clique)}"], 0
        full = (1 << n) - 1
        comp = [full ^ adj[v] ^ (1 << v) for v in range(n)]
        ind_set = _find_clique(comp, IND_T, work, max_work)
    except SearchBudgetExceeded:
        return False, [
            f"the searches passed the work budget of {max_work} units before finishing; "
            "the graph is NOT accepted (resource cap, fails closed)"
        ], 0
    if ind_set is not None:
        return False, [f"graph contains independent set of size {IND_T} on vertices {sorted(ind_set)}"], 0

    return True, [], n + 1


def canonical_sha256(doc: Any) -> str:
    """SHA-256 of the line 's t n' followed by one line 'u v' (u < v) per edge, sorted.

    Call only on a document that verify_candidate accepted. The value depends on the vertex
    labels, so it identifies a file's graph, not its isomorphism class.
    """
    pairs = sorted((min(u, v), max(u, v)) for u, v in doc["edges"])
    lines = [f"{doc['s']} {doc['t']} {doc['n']}"] + [f"{u} {v}" for u, v in pairs]
    return hashlib.sha256("\n".join(lines).encode("ascii")).hexdigest()


def beats_baseline(value: int) -> bool:
    return value > BASELINE


def _check_record() -> str:
    """Return "" when data/baseline.json agrees with the constants above, else the reason."""
    try:
        record = _load_json(BASELINE_RECORD)
    except (OSError, ValueError, RecursionError) as exc:
        return f"cannot load {BASELINE_RECORD.name}: {exc}"
    if not isinstance(record, dict):
        return "data/baseline.json must be a JSON object"
    if record.get("value") != BASELINE or record.get("witness_sha256") != BASELINE_SHA256:
        return "data/baseline.json disagrees with BASELINE or BASELINE_SHA256"
    return ""


def _circulant(n: int, steps: list[int]) -> list[list[int]]:
    """Edges of the circulant graph on Z_n in which x ~ y when x - y or y - x is in steps."""
    edges = set()
    for x in range(n):
        for d in steps:
            y = (x + d) % n
            edges.add((min(x, y), max(x, y)))
    return [list(e) for e in sorted(edges)]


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

    record_err = _check_record()
    if record_err:
        return fail(record_err)

    try:
        example = _load_json(EXAMPLE_PATH)
    except (OSError, ValueError, RecursionError) as exc:
        return fail(f"cannot load {EXAMPLE_PATH.name}: {exc}")
    ok, errs, val = verify_candidate(example)
    if not ok or val != EXAMPLE_VALUE:
        return fail(f"example: ok={ok} val={val} errs={errs}")
    if beats_baseline(val) or beats_baseline(BASELINE) or not beats_baseline(BASELINE + 1):
        return fail("the comparison with the paper baseline is wrong")
    if canonical_sha256(example) == BASELINE_SHA256:
        return fail("the example must not be the hash-pinned baseline graph")

    base_edges = [list(e) for e in example["edges"]]
    base_n = example["n"]
    if base_n != EXAMPLE_N or sorted(base_edges) != _circulant(EXAMPLE_N, EXAMPLE_STEPS):
        return fail("the pinned example is not the circulant graph described in README.md")

    # Small graphs that can be checked by hand. They sit exactly on the two thresholds.
    k4_n, k4_edges = _complete_multipartite([1, 1, 1, 1])
    k5_n, k5_edges = _complete_multipartite([1, 1, 1, 1, 1])
    turan_n, turan_edges = _complete_multipartite([9, 9, 9, 9])
    wide_n, wide_edges = _complete_multipartite([9, 9, 9, 10])
    five_n, five_edges = _complete_multipartite([9, 9, 9, 8, 1])
    positives: list[tuple[str, Any, int]] = [
        ("K_4", _doc(k4_edges, k4_n), 5),
        ("9 isolated vertices", _doc([], 9), 10),
        ("complete 4-partite graph with parts 9, 9, 9, 9", _doc(turan_edges, turan_n), 37),
    ]
    for name, doc, want in positives:
        good_ok, good_errs, good_val = verify_candidate(doc)
        if not good_ok or good_val != want:
            return fail(f"positive control '{name}': ok={good_ok} val={good_val} errs={good_errs}")

    # Complement of the example: the two colours swapped. It has no K_10 and no independent
    # 5-set, which is a witness for (10, 5) but not in this file format.
    present = {(u, v) for u, v in base_edges}
    comp_edges = [[u, v] for u in range(base_n) for v in range(u + 1, base_n) if (u, v) not in present]

    # Each control: (name, document, text that the first error must contain).
    negatives: list[tuple[str, Any, str]] = [
        ("K_5", _doc(k5_edges, k5_n), "contains K_5"),
        ("10 isolated vertices", _doc([], 10), "independent set of size 10"),
        ("complete 4-partite graph with a part of 10", _doc(wide_edges, wide_n), "independent set of size 10"),
        ("complete 5-partite graph", _doc(five_edges, five_n), "contains K_5"),
        ("example, one edge removed", _doc([e for e in base_edges if e != REMOVED_EDGE], base_n),
         "independent set of size 10"),
        ("example, one edge added", _doc(base_edges + [ADDED_EDGE], base_n), "contains K_5"),
        ("example, n one too large (isolated vertex)", _doc(base_edges, base_n + 1), "independent set of size 10"),
        ("example, n one too small", _doc(base_edges, base_n - 1), "endpoints must be in"),
        ("example, colours swapped (complement graph)", _doc(comp_edges, base_n), "contains K_5"),
        ("example, s and t swapped", _doc(base_edges, base_n, s=IND_T, t=CLIQUE_S), "s must be"),
        ("wrong s", _doc(base_edges, base_n, s=6), "s must be"),
        ("wrong t", _doc(base_edges, base_n, t=11), "t must be"),
        ("float s", _doc(base_edges, base_n, s=5.0), "s must be"),
        ("string t", _doc(base_edges, base_n, t="10"), "t must be"),
        ("duplicate edge", _doc(base_edges + [base_edges[0]], base_n), "duplicate edge"),
        ("duplicate edge reversed", _doc(base_edges + [base_edges[0][::-1]], base_n), "duplicate edge"),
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
        ("too many edges", _doc(base_edges, 2), "at most 1 edges"),
        ("bool n", _doc([], True), "n must be"),
        ("float n", _doc(base_edges, float(base_n)), "n must be"),
        ("n = 0", _doc([], 0), "n must be"),
        ("n above the cap", _doc([], MAX_N + 1), "n must be"),
        ("unknown key", dict(_doc(base_edges, base_n), adjacency=[]), "unknown key"),
        ("missing key", {"s": CLIQUE_S, "t": IND_T, "edges": base_edges}, "missing key"),
        ("wrong root type", base_edges, "root must be"),
    ]
    if REMOVED_EDGE not in base_edges or ADDED_EDGE in base_edges or ADDED_EDGE[::-1] in base_edges:
        return fail("the self-test controls do not fit the pinned example")
    for name, doc, expect in negatives:
        bad_ok, bad_errs, _ = verify_candidate(doc)
        if bad_ok:
            return fail(f"negative control '{name}' was accepted")
        if not bad_errs or expect not in bad_errs[0]:
            return fail(f"negative control '{name}' failed for another reason: {bad_errs}")

    # The work budget must reject, never accept: the valid example with a tiny budget fails.
    cap_ok, cap_errs, _ = verify_candidate(example, max_work=1000)
    if cap_ok or not cap_errs or "work budget" not in cap_errs[0]:
        return fail(f"a passed work budget did not reject: ok={cap_ok} errs={cap_errs}")

    print(
        f"OK: example graph on {base_n} vertices verified (R(5,10) >= {val}; the paper baseline "
        f"{BASELINE} is pinned by SHA-256 only), {len(positives)} small graphs accepted, "
        f"{len(negatives) + 1} rejection controls rejected."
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
    parser.add_argument(
        "--check-baseline",
        action="store_true",
        help="Fail unless the witness is the hash-pinned 148-vertex baseline graph (see README.md).",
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

    if args.check_baseline and (val != BASELINE or canonical_sha256(doc) != BASELINE_SHA256):
        print(f"ERROR: valid witness (value {val}) is not the hash-pinned baseline graph", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness ({val}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1

    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
