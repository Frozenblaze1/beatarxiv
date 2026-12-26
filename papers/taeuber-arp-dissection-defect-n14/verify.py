"""Check convex, pairwise noncongruent polyiamonds on the side-14 hexagon."""

import argparse
import itertools
import json
import sys
from pathlib import Path

MAX_BYTES = 65536
BASELINE = 16
MAXIMIZE = False

N = 14


def inside(p):
    q, r = p
    return max(abs(q), abs(r), abs(q + r)) <= N


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def canonical(h):
    cube = [(q, r, -q - r) for q, r in h]
    images = []
    for i, j in itertools.permutations(range(3), 2):
        for sign in (-1, 1):
            points = [(sign * c[i], sign * c[j]) for c in cube]
            x, y = map(min, zip(*points))
            images.append(tuple(sorted((a - x, b - y) for a, b in points)))
    return min(images)


def score(doc: dict) -> int:
    if not isinstance(doc, dict):
        raise TypeError("expected an object")
    pieces = doc.get("pieces")
    if (
        set(doc) != {"pieces"}
        or not isinstance(pieces, list)
        or not 2 <= len(pieces) <= 6 * N * N
    ):
        raise ValueError("expected two or more convex pieces")
    polys = []
    seen = set()
    areas = []
    for h in pieces:
        if (
            not isinstance(h, list)
            or not 3 <= len(h) <= 6
            or any(
                not isinstance(p, list)
                or len(p) != 2
                or any(type(x) is not int for x in p)
                or not inside(p)
                for p in h
            )
        ):
            raise ValueError("invalid bounded lattice polygon")
        if len({tuple(p) for p in h}) != len(h):
            raise ValueError("repeated vertex")
        area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(h, h[1:] + h[:1]))
        if area < 0:
            h = h[::-1]
            area = -area
        edges = list(zip(h, h[1:] + h[:1]))
        if not area or any(
            not (a[0] == b[0] or a[1] == b[1] or sum(a) == sum(b))
            or any(cross(a, b, c) <= 0 for c in h if c != a and c != b)
            for a, b in edges
        ):
            raise ValueError(
                "each piece must be convex with irredundant lattice-edge vertices"
            )
        key = canonical(h)
        if key in seen:
            raise ValueError("congruent pieces are forbidden")
        seen.add(key)
        polys.append(
            (h, [(3 * a[0], 3 * a[1], 3 * b[0], 3 * b[1]) for a, b in edges], area)
        )
        areas.append(area)
    if sum(areas) != 6 * N * N:
        raise ValueError("piece areas do not sum to the hexagon")
    occupied = set()
    for h, edges, area in polys:
        q, r = zip(*h)
        count = 0
        for i in range(min(q), max(q)):
            for j in range(min(r), max(r)):
                for off in (1, 2):
                    x, y = 3 * i + off, 3 * j + off
                    if all(
                        (c - a) * (y - b) - (d - b) * (x - a) > 0
                        for a, b, c, d in edges
                    ):
                        if (x, y) in occupied:
                            raise ValueError("pieces overlap inside a unit triangle")
                        occupied.add((x, y))
                        count += 1
        if count != area:
            raise ValueError("piece coverage does not match its lattice area")
    if len(occupied) != 6 * N * N:
        raise ValueError("unit triangles are missing")
    return max(areas) - min(areas)


def controls(doc):
    pieces = doc["pieces"]
    yield {"pieces": pieces[:-1]}
    # Rotate only the first tile by 180 degrees. Area and shape classes stay
    # unchanged, but some cells now have two owners and others have none.
    rotated = [[-q, -r] for q, r in pieces[0]]
    yield {"pieces": [rotated, *pieces[1:]]}
    # These six triangles really do partition the board. They are congruent.
    ring = [[N, 0], [0, N], [-N, N], [-N, 0], [0, -N], [N, -N]]
    yield {"pieces": [[[0, 0], a, b] for a, b in zip(ring, ring[1:] + ring[:1])]}
    yield {"pieces": [[[True, 0], *pieces[0][1:]], *pieces[1:]]}


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def reject_constant(_):
    raise ValueError("non-finite JSON constant")


def read_witness(path: Path) -> dict:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected a regular JSON file within the byte cap")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds byte cap")
    obj = json.loads(
        data.decode("utf-8"),
        object_pairs_hook=unique_object,
        parse_constant=reject_constant,
    )
    if not isinstance(obj, dict):
        raise TypeError("expected a JSON object")
    return obj


def beats_baseline(value: int) -> bool:
    return value > BASELINE if MAXIMIZE else value < BASELINE


def self_test() -> int:
    fixture = Path(__file__).resolve().parent / "data" / "baseline.json"
    witness = read_witness(fixture)
    value = score(witness)
    if value != BASELINE or beats_baseline(value):
        raise ValueError("baseline scored incorrectly")
    for candidate in controls(witness):
        try:
            score(candidate)
        except ValueError:
            continue
        raise ValueError("negative control accepted")
    print(f"OK: baseline {value}; negative controls rejected.")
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
        if args.require_improvement and not beats_baseline(value):
            raise ValueError(
                f"valid witness ({value}) does not improve the pinned baseline"
            )
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (OSError, TypeError, ValueError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
