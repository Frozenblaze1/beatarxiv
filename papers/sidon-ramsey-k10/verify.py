#!/usr/bin/env python3
"""Verify a Sidon partition of [1,N], scoring N+1. Based on sidon-ramsey-k8."""

import argparse
from itertools import combinations_with_replacement
import json
from pathlib import Path
import sys

MAX_BYTES = 16384
MAX_POINTS = 512
COLOURS = 10
BASELINE = 119


def score(document: object) -> int:
    if not isinstance(document, dict) or set(document) != {"parts"}:
        raise ValueError("expected an object with just parts")
    parts = document["parts"]
    if not isinstance(parts, list) or not 1 <= len(parts) <= COLOURS:
        raise ValueError("invalid number of colours")
    points: list[int] = []
    for group in parts:
        if not isinstance(group, list) or not 1 <= len(group) <= MAX_POINTS - len(points):
            raise ValueError("expected nonempty groups with at most 512 points in total")
        if any(type(x) is not int or not 1 <= x <= MAX_POINTS for x in group):
            raise ValueError("points must be positive integers at most 512")
        points.extend(group)
    if sorted(points) != list(range(1, len(points) + 1)):
        raise ValueError("parts must partition [1,N] without gaps or duplicates")
    for i, group in enumerate(parts, 1):
        seen: set[int] = set()
        for a, b in combinations_with_replacement(group, 2):
            if a + b in seen:
                raise ValueError(f"repeated sum {a+b} in part {i}")
            seen.add(a + b)
    return len(points) + 1


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def reject_noninteger(_: str) -> None:
    raise ValueError("expected integer values")


def read_witness(path: Path) -> object:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected a regular file within the byte cap")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds byte cap")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_float=reject_noninteger, parse_constant=reject_noninteger)


def self_test() -> int:
    fixture = Path(__file__).resolve().parent / "data" / "baseline.json"
    value = score(read_witness(fixture))
    if value != BASELINE:
        raise ValueError("baseline scored incorrectly")
    if score({"parts": [[1, 3], [2, 4]]}) != 5:
        raise ValueError("equal sums in different colours are allowed")
    for parts in (
        [[1, 2, 3]],  # 1+3 equals 2+2
        [[1, 2, 4, 5], [3]],  # 1+5 equals 2+4, with no three-term progression
        [[1], [3]],
        [[1], [1]],
        [[True]],
        [[i] for i in range(1, COLOURS + 2)],
    ):
        try:
            score({"parts": parts})
        except ValueError:
            continue
        raise ValueError("negative control accepted")
    print(f"OK: verified the baseline {value} and all controls")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            return self_test()
        if args.candidate is None:
            parser.error("supply a candidate JSON file or --self-test")
        value = score(read_witness(args.candidate))
        if args.require_improvement and value <= BASELINE:
            raise ValueError(f"valid witness ({value}) does not improve the pinned baseline")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
