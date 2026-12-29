#!/usr/bin/env python3
"""Exact verifier for the benchmark turan-3graph-pattern-excess-k5-l26.

A witness is a weighted label pattern on at most 26 labels:

    {"clique": 5, "weights": [w_0, ...], "arrows": [[i, j], ...], "missing": [[i, j, k], ...]}

A multiset of three labels is MISSING when it is {i, i, i}, or {i, i, j} with the arrow
[i, j] listed, or a set of three distinct labels listed under "missing". Every other
multiset of three labels is PRESENT. The verifier checks that every multiset of five labels
contains a missing sub-multiset of size three, computes the total mass N and the missing
mass P (the sum of w_a * w_b * w_c over ordered label triples of missing type) with exact
integers, and reports

    metric_value = floor(10**17 * (1/4 - P / N**3)).

Blowing every label up into a class of vertices in proportion to its mass gives 3-graphs
with no complete 3-graph on five vertices whose edge density tends to 1 - P/N**3, so the
metric is a certified excess over Turan's conjectured density 3/4 in units of 10**-17.

Baseline 77835: M. Teschke (December 2026), Theorem 2, second 26-label pattern, with
N = 432735 and N**3 - 4P = 252291, excess 84097/108045032598220500. See README.md.
"""
from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations, combinations_with_replacement
from math import gcd
from pathlib import Path
from typing import Any

CLIQUE = 5                 # forbidden complete 3-graph: five vertices
MAX_LABELS = 26            # the benchmark's label cap (family parameter l)
MAX_WEIGHT = 10 ** 40      # cap on each mass
MAX_BYTES = 262_144        # cap on the witness file
SCALE = 10 ** 17           # the metric counts units of 10**-17
METRIC_LIMIT = 2 ** 53     # scores must stay exact as IEEE doubles
BASELINE = 77835           # pinned paper baseline (Teschke, Theorem 2, second pattern)
KEYS = {"clique", "weights", "arrows", "missing"}

Arrows = set[tuple[int, int]]
Triples = set[tuple[int, int, int]]


def _is_strict_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON key {key!r}")
        out[key] = value
    return out


def _no_nonfinite(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant {token!r} is not allowed")


def load_json(path: Path) -> Any:
    """Read a capped, strict JSON file. Raises OSError or ValueError."""
    if not path.is_file():
        raise ValueError(f"{path.name} is not a regular file")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"{path.name} exceeds {MAX_BYTES} bytes")
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"{path.name} exceeds {MAX_BYTES} bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


def parse_pattern(doc: Any) -> tuple[list[str], list[int], Arrows, Triples]:
    """Shape checks only. Returns (errors, weights, arrows, missing)."""
    none: tuple[list[int], Arrows, Triples] = ([], set(), set())
    if not isinstance(doc, dict):
        return (["root must be a JSON object"], *none)
    if set(doc) != KEYS:
        return ([f"keys must be exactly {sorted(KEYS)}"], *none)
    if not _is_strict_int(doc["clique"]) or doc["clique"] != CLIQUE:
        return ([f"clique must be the integer {CLIQUE}"], *none)
    weights = doc["weights"]
    if not isinstance(weights, list) or not 1 <= len(weights) <= MAX_LABELS:
        return ([f"weights must be a list of 1 to {MAX_LABELS} masses (label cap)"], *none)
    for w in weights:
        if not _is_strict_int(w) or not 1 <= w <= MAX_WEIGHT:
            return (["every mass must be an integer from 1 to 10**40 (booleans, floats and strings are not)"], *none)
    n = len(weights)
    raw_arrows, raw_missing = doc["arrows"], doc["missing"]
    if not isinstance(raw_arrows, list) or len(raw_arrows) > n * (n - 1):
        return (["arrows must be a list of at most L(L-1) distinct pairs"], *none)
    if not isinstance(raw_missing, list) or len(raw_missing) > n * (n - 1) * (n - 2) // 6:
        return (["missing must be a list of at most L(L-1)(L-2)/6 distinct triples"], *none)
    arrows: Arrows = set()
    for item in raw_arrows:
        if not isinstance(item, list) or len(item) != 2 or not all(_is_strict_int(v) for v in item):
            return (["every arrow must be a list of two integers"], *none)
        i, j = item
        if not (0 <= i < n and 0 <= j < n):
            return ([f"arrow {item} uses a label outside 0..{n - 1}"], *none)
        if i == j:
            return ([f"arrow {item} needs two different labels ({{i, i, i}} is always missing)"], *none)
        if (i, j) in arrows:
            return ([f"duplicate arrow {item}"], *none)
        arrows.add((i, j))
    missing: Triples = set()
    for item in raw_missing:
        if not isinstance(item, list) or len(item) != 3 or not all(_is_strict_int(v) for v in item):
            return (["every missing triple must be a list of three integers"], *none)
        i, j, k = item
        if not 0 <= i < j < k < n:
            return ([f"missing triple {item} must satisfy 0 <= i < j < k <= {n - 1}"], *none)
        if (i, j, k) in missing:
            return ([f"duplicate missing triple {item}"], *none)
        missing.add((i, j, k))
    return [], list(weights), arrows, missing


def is_missing(arrows: Arrows, missing: Triples, x: int, y: int, z: int) -> bool:
    """Whether the multiset {x, y, z} of labels is of missing type. Requires x <= y <= z."""
    if x == z:                       # {x, x, x}: three vertices with one label
        return True
    if x == y:                       # {x, x, z}: arrow [x, z]
        return (x, z) in arrows
    if y == z:                       # {x, z, z}: arrow [z, x]
        return (z, x) in arrows
    return (x, y, z) in missing


def find_clique_plain(n: int, arrows: Arrows, missing: Triples) -> tuple[int, ...] | None:
    """The definition itself: try every multiset of five labels and each of its ten
    sub-triples. Returns a multiset with no missing sub-triple, or None."""
    for five in combinations_with_replacement(range(n), CLIQUE):
        # positions in increasing order give label triples in nondecreasing order
        if not any(is_missing(arrows, missing, a, b, c) for a, b, c in combinations(five, 3)):
            return five
    return None


def _bits(mask: int):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def find_clique_pruned(n: int, arrows: Arrows, missing: Triples) -> tuple[int, ...] | None:
    """A second complete search. It grows a nondecreasing list a <= b <= c <= d <= e and keeps
    a prefix only while all its sub-triples are present, so it reaches every multiset of
    five labels without a missing sub-triple."""
    present = [[0] * n for _ in range(n)]   # bit z of present[x][y]: {x, y, z} is present
    for x in range(n):
        for y in range(x, n):
            mask = 0
            for z in range(n):
                a, b, c = sorted((x, y, z))
                if not is_missing(arrows, missing, a, b, c):
                    mask |= 1 << z
            present[x][y] = present[y][x] = mask
    for a in range(n):
        for b in range(a, n):
            cand_c = present[a][b] & -(1 << b)                      # c >= b with abc
            for c in _bits(cand_c):
                cand_d = cand_c & present[a][c] & present[b][c] & -(1 << c)   # d >= c with abd, acd, bcd
                for d in _bits(cand_d):
                    cand_e = cand_d & present[a][d] & present[b][d] & present[c][d] & -(1 << d)
                    if cand_e:
                        return (a, b, c, d, (cand_e & -cand_e).bit_length() - 1)
    return None


def missing_mass(weights: list[int], arrows: Arrows, missing: Triples) -> int:
    """P: the sum of w_x * w_y * w_z over all ordered label triples of missing type."""
    n = len(weights)
    total = 0
    for x in range(n):
        for y in range(n):
            for z in range(n):
                a, b, c = sorted((x, y, z))
                if is_missing(arrows, missing, a, b, c):
                    total += weights[x] * weights[y] * weights[z]
    return total


def verify_candidate(doc: Any) -> tuple[bool, list[str], int, dict[str, Any]]:
    """Check validity only. Returns (ok, errors, metric_value, details)."""
    errors, weights, arrows, missing = parse_pattern(doc)
    if errors:
        return False, errors, 0, {}
    n = len(weights)
    plain = find_clique_plain(n, arrows, missing)
    pruned = find_clique_pruned(n, arrows, missing)
    if (plain is None) != (pruned is None):
        return False, ["internal error: the two clique searches disagree; witness not accepted"], 0, {}
    if plain is not None:
        return False, [f"the five labels {list(plain)} have no missing sub-triple, so blow-ups contain a "
                       "complete 3-graph on five vertices"], 0, {}
    total = sum(weights)
    cube = total ** 3
    mass = missing_mass(weights, arrows, missing)
    numerator = cube - 4 * mass          # excess over 3/4 is numerator / (4 * cube)
    if numerator < 0:
        return False, ["the pattern is free of five-cliques but its density 1 - P/N^3 is below 3/4"], 0, {}
    metric = SCALE * numerator // (4 * cube)
    if metric >= METRIC_LIMIT:
        return False, ["internal error: score at or above 2**53 (it would contradict the proved upper "
                       "bound on the Turan density); witness not accepted"], 0, {}
    g = gcd(numerator, 4 * cube)
    details = {"labels": n, "total_mass": str(total), "missing_mass": str(mass),
               "excess": f"{numerator // g}/{4 * cube // g}"}
    return True, [], metric, details


def beats_baseline(value: int) -> bool:
    return value > BASELINE


def _without(doc: dict[str, Any], key: str, item: list[int]) -> dict[str, Any]:
    out = dict(doc)
    out[key] = [entry for entry in doc[key] if entry != item]
    return out


def _with(doc: dict[str, Any], **changes: Any) -> dict[str, Any]:
    out = dict(doc)
    out.update(changes)
    return out


def self_test() -> int:
    data = Path(__file__).resolve().parent / "data"
    try:
        baseline = load_json(data / "baseline.json")
        small = load_json(data / "teschke_small.json")
    except (OSError, ValueError, RecursionError) as exc:
        print(f"SELF-TEST FAILED: cannot read pinned data: {exc}", file=sys.stderr)
        return 1

    # Turan's construction: two classes, all triples that meet both. Density exactly 3/4.
    turan = {"clique": 5, "weights": [1, 1], "arrows": [], "missing": []}
    # The same construction with each class split into three labels (labels 0-2 and 3-5).
    split = {"clique": 5, "weights": [1, 1, 1, 1, 1, 1],
             "arrows": [[0, 1], [0, 2], [1, 0], [1, 2], [2, 0], [2, 1],
                        [3, 4], [3, 5], [4, 3], [4, 5], [5, 3], [5, 4]],
             "missing": [[0, 1, 2], [3, 4, 5]]}

    # (name, witness, score, N, N^3 - 4P): the last two as printed in the source
    positives = [
        ("baseline (Teschke, Theorem 2, second pattern)", baseline, BASELINE, 432735, 252291),
        ("Teschke, Theorem 2, first pattern", small, 13117, 260929, 9321),
        ("Turan two-class pattern", turan, 0, 2, 0),
        ("Turan pattern on six labels", split, 0, 6, 0),
    ]
    for name, doc, want, want_total, want_numerator in positives:
        ok, errs, value, details = verify_candidate(doc)
        if not ok or value != want:
            print(f"SELF-TEST FAILED ({name}): {errs or value}", file=sys.stderr)
            return 1
        total, mass = int(details["total_mass"]), int(details["missing_mass"])
        if total != want_total or total ** 3 - 4 * mass != want_numerator:
            print(f"SELF-TEST FAILED ({name}): N or N^3 - 4P differs from the source", file=sys.stderr)
            return 1
        if beats_baseline(value):
            print(f"SELF-TEST FAILED: {name} counted as an improvement", file=sys.stderr)
            return 1
    # the missing mass of the first pattern as printed in Teschke's Section 8
    if verify_candidate(small)[3]["missing_mass"] != "4441268793433942":
        print("SELF-TEST FAILED: missing mass of the first pattern", file=sys.stderr)
        return 1
    if verify_candidate(baseline)[3]["excess"] != "84097/108045032598220500":
        print("SELF-TEST FAILED: exact excess of the baseline", file=sys.stderr)
        return 1

    weights = baseline["weights"]
    reversed_arrows = [[j, i] for i, j in baseline["arrows"]]
    # an under-listed pattern would score higher: each of these must expose a five-clique
    with_clique: dict[str, Any] = {
        "baseline with its first arrow removed": _without(baseline, "arrows", baseline["arrows"][0]),
        "baseline with its last arrow removed": _without(baseline, "arrows", baseline["arrows"][-1]),
        "baseline with its first missing triple removed": _without(baseline, "missing", baseline["missing"][0]),
        "baseline with its last missing triple removed": _without(baseline, "missing", baseline["missing"][-1]),
        "baseline with every arrow reversed": _with(baseline, arrows=reversed_arrows),
        "six-label Turan pattern without the arrow [0, 1]": _without(split, "arrows", [0, 1]),
        "six-label Turan pattern without the triple [0, 1, 2]": _without(split, "missing", [0, 1, 2]),
        "three labels with nothing missing": {"clique": 5, "weights": [1, 1, 1], "arrows": [], "missing": []},
    }
    malformed: dict[str, Any] = {
        # lists
        "duplicate arrow": _with(baseline, arrows=baseline["arrows"] + [baseline["arrows"][0]]),
        "arrow [i, i]": _with(baseline, arrows=baseline["arrows"] + [[3, 3]]),
        "arrow with a label out of range": _with(baseline, arrows=baseline["arrows"] + [[0, 26]]),
        "arrow with a negative label": _with(baseline, arrows=baseline["arrows"] + [[-1, 0]]),
        "arrow with a boolean label": _with(turan, arrows=[[True, 0]]),
        "arrow of length three": _with(baseline, arrows=baseline["arrows"] + [[0, 1, 2]]),
        "missing triple with a repeated label": _with(baseline, missing=baseline["missing"] + [[0, 0, 1]]),
        "missing triple not in increasing order": _with(split, missing=[[2, 1, 0], [3, 4, 5]]),
        "duplicate missing triple": _with(baseline, missing=baseline["missing"] + [baseline["missing"][0]]),
        "missing triple with a float": _with(split, missing=[[0, 1, 2.0], [3, 4, 5]]),
        "more arrows than L(L-1)": _with(turan, arrows=[[0, 1], [1, 0], [0, 1]]),
        # masses
        "zero mass": _with(baseline, weights=[0] + weights[1:]),
        "negative mass": _with(baseline, weights=[-81] + weights[1:]),
        "boolean mass": _with(baseline, weights=[True] + weights[1:]),
        "float mass": _with(baseline, weights=[81.0] + weights[1:]),
        "string mass": _with(baseline, weights=["81"] + weights[1:]),
        "mass above the cap": _with(turan, weights=[MAX_WEIGHT + 1, MAX_WEIGHT + 1]),
        "no labels": _with(turan, weights=[]),
        # scope
        "27 labels (above the cap)": {"clique": 5, "weights": [1] * 27, "arrows": [], "missing": []},
        "clique 4": _with(baseline, clique=4),
        "clique 6": _with(baseline, clique=6),
        "clique true": _with(baseline, clique=True),
        "extra key": _with(baseline, note="x"),
        "missing key": {"clique": 5, "weights": [1, 1], "arrows": []},
        "root is a list": [baseline],
        # free of five-cliques but below 3/4
        "unbalanced two-class pattern": {"clique": 5, "weights": [1, 2], "arrows": [], "missing": []},
        "one label": {"clique": 5, "weights": [1], "arrows": [], "missing": []},
    }
    for name, doc in {**with_clique, **malformed}.items():
        if verify_candidate(doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1
    # each five-clique control is well formed, and BOTH searches must expose its clique
    for name, doc in with_clique.items():
        errs, _, arrows, missing = parse_pattern(doc)
        for label, search in (("plain", find_clique_plain), ("pruned", find_clique_pruned)):
            found = None if errs else search(len(doc["weights"]), arrows, missing)
            if found is None or any(is_missing(arrows, missing, a, b, c) for a, b, c in combinations(found, 3)):
                print(f"SELF-TEST FAILED: the {label} search missed the five-clique in '{name}'", file=sys.stderr)
                return 1
    for text in ('{"clique": 5, "clique": 5, "weights": [1, 1], "arrows": [], "missing": []}',
                 '{"clique": 5, "weights": [1, NaN], "arrows": [], "missing": []}',
                 '{"clique": 5, "weights": [1, Infinity], "arrows": [], "missing": []}'):
        try:
            json.loads(text, object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)
        except ValueError:
            continue
        print("SELF-TEST FAILED: a duplicate key or non-finite constant was parsed", file=sys.stderr)
        return 1
    print(f"OK: baseline {BASELINE} verified with {len(positives) - 1} further valid patterns "
          f"(none counts as an improvement); {len(with_clique) + len(malformed) + 3} rejection controls rejected.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true",
                        help="Fail unless the witness beats the pinned paper baseline "
                             "(not the live record; scripts/check_witness.py checks that).")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.error("provide a candidate JSON or use --self-test")
    try:
        doc = load_json(args.candidate)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: cannot read witness: {exc}", file=sys.stderr)
        return 1
    ok, errs, value, details = verify_candidate(doc)
    if not ok:
        for err in errs:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(value):
        print(f"ERROR: valid witness ({value}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": value, **details}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
