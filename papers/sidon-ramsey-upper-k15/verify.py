#!/usr/bin/env python3
"""Verify an upper bound on SR(15) by a window or short-ruler census."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys

K = 15
BASELINE = 297
MAX_BYTES = 196608
MAX_PERIOD = 8192
MAX_ABS = 10**18


@dataclass(frozen=True)
class Window:
    n: int
    values: tuple[int, ...]

    @classmethod
    def parse(cls, obj: object) -> "Window":
        if not isinstance(obj, dict) or set(obj) != {"k", "n", "values"}:
            raise ValueError("expected exactly k, n and values")
        k, n, v = obj["k"], obj["n"], obj["values"]
        if type(k) is not int or k != K:
            raise ValueError("wrong number of colours")
        if type(n) is not int or not 1 <= n <= BASELINE:
            raise ValueError("interval length out of range")
        if not isinstance(v, list) or not 1 <= len(v) <= MAX_PERIOD:
            raise ValueError("invalid window length")
        if any(type(x) is not int or abs(x) > MAX_ABS for x in v):
            raise ValueError("expected bounded signed integers")
        return cls(n, tuple(v))

    def bounds(self) -> tuple[int, int]:
        """Upper and lower bounds for L times the sum of pairwise squares."""
        n, v = self.n, self.values
        period = len(v)
        upper = (K - 1) * n * sum(x * x for x in v)
        for d in range(1, n):
            # Only the window wraps. Pairs at distance d lie in the interval.
            shift = d % period
            c = sum(x * y for x, y in zip(v, v[shift:] + v[:shift]))
            # Maximise over 0 <= P_d <= min(K,n-d) with the correct sign.
            pairs = min(K, n - d) if c > 0 else 0
            upper += 2 * (K * pairs - (n - d)) * c
        r = n % K
        lower = r * (K - r) * sum(v) ** 2
        return period * upper, lower

    def score(self) -> int:
        upper, lower = self.bounds()
        if upper >= lower:
            raise ValueError("the window does not give a strict contradiction")
        return self.n


# Counts up to reversal for lengths SHORTEST, SHORTEST+1, ...
# Source: Feiri, https://www.feiri.de/ogr/nearopt.html
# SHORTEST and NEXT are the optimal lengths at MARKS and MARKS+1.
MARKS = 19
SHORTEST = 246
NEXT = 283
COUNTS = (1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 1, 0, 0, 1, 0, 1, 2, 2, 0, 0, 2, 0, 3, 5, 3, 5, 5, 10)
MAX_N = SHORTEST + len(COUNTS)
MAX_CALLS = 3_000_000


@dataclass(frozen=True)
class Packing:
    n: int
    rows: tuple[tuple[int, ...], ...]

    @classmethod
    def parse(cls, obj: object) -> "Packing":
        if not isinstance(obj, dict) or set(obj) != {"k", "n", "gaps"}:
            raise ValueError("expected k, n and gaps")
        k, n, raw = obj["k"], obj["n"], obj["gaps"]
        if type(k) is not int or k != K:
            raise ValueError("wrong number of colours")
        if type(n) is not int or not K*(MARKS-1) < n <= min(NEXT, MAX_N):
            raise ValueError("packing length out of range")
        if not isinstance(raw, list) or len(raw) != sum(COUNTS):
            raise ValueError("expected the full catalogue")
        seen = set()
        counts = [0]*len(COUNTS)
        for row in raw:
            if not isinstance(row, list) or len(row) != MARKS-1:
                raise ValueError("wrong number of gaps")
            if any(type(d) is not int or not 1 <= d < MAX_N for d in row):
                raise ValueError("expected small positive gaps")
            length = sum(row)
            if not SHORTEST <= length < MAX_N:
                raise ValueError("unsupported length")
            counts[length-SHORTEST] += 1
            gaps = min(tuple(row), tuple(reversed(row)))
            if gaps in seen:
                raise ValueError("repeated ruler up to reversal")
            seen.add(gaps)
            # A difference is the sum of a nonempty consecutive block.
            used = set()
            for start in range(len(gaps)):
                d = 0
                for step in gaps[start:]:
                    d += step
                    if d in used:
                        raise ValueError("repeated difference")
                    used.add(d)
        if tuple(counts) != COUNTS:
            raise ValueError("ruler length census mismatch")
        return cls(n, tuple(sorted(seen)))

    def placements(self) -> list[int]:
        masks = []
        for row in self.rows:
            for gaps in (row, row[::-1]):
                x = 0
                mask = 1
                for gap in gaps:
                    x += gap
                    mask |= 1 << x
                masks.extend(mask << shift for shift in range(self.n-x))
        return masks

    def score(self) -> int:
        rows = self.placements()
        forward = []
        for i, mask in enumerate(rows):
            bits = 0
            for j in range(i+1, len(rows)):
                if mask & rows[j] == 0:
                    bits |= 1 << j
            forward.append(bits)
        calls = 0

        def possible(bits: int, needed: int) -> bool:
            nonlocal calls
            calls += 1
            if calls > MAX_CALLS:
                raise ValueError("packing search exceeded its budget")
            if needed == 1:
                return bits != 0
            while bits.bit_count() >= needed:
                choice = bits & -bits
                bits -= choice
                if possible(bits & forward[choice.bit_length()-1], needed-1):
                    return True
            return False

        if possible((1 << len(rows))-1, self.n-K*(MARKS-1)):
            raise ValueError("the required number of large classes can coexist")
        return self.n



def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def reject_noninteger(_: str) -> None:
    raise ValueError("expected integer values")


def read_witness(path: Path) -> Window | Packing:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected a regular file within the byte cap")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds byte cap")
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                     parse_float=reject_noninteger, parse_constant=reject_noninteger)
    if isinstance(obj, dict) and "gaps" in obj:
        return Packing.parse(obj)
    return Window.parse(obj)


def self_test() -> int:
    baseline = read_witness(Path(__file__).resolve().parent / "data" / "baseline.json")
    if not isinstance(baseline, Window) or baseline.score() != BASELINE:
        raise ValueError("incorrect baseline")
    upper, _ = baseline.bounds()
    if upper != -83_579_539_827_839_277_996 * len(baseline.values):
        raise ValueError("incorrect variance excess")
    for rows in ([], [[1]*(MARKS-1)]*sum(COUNTS)):
        try:
            Packing.parse({"k": K, "n": MAX_N, "gaps": rows})
        except ValueError:
            continue
        raise ValueError("invalid catalogue accepted")
    for k, n, values in (
        (K, BASELINE - 1, list(baseline.values)),  # changing the score alone fails
        (K, BASELINE, [0]),  # equality cannot prove exclusion
        (K, BASELINE, [1, -1]),  # negative correlations need the lower pair count
        (K, BASELINE, []),
        (K + 1, BASELINE, list(baseline.values)),
        (K, BASELINE, [False, *baseline.values[1:]]),  # zero disguised as a bool
    ):
        try:
            Window.parse({"k": k, "n": n, "values": values}).score()
        except ValueError:
            continue
        raise ValueError("negative control accepted")
    print(f"OK: baseline {BASELINE} and all controls")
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
        value = read_witness(args.candidate).score()
        if args.require_improvement and value >= BASELINE:
            raise ValueError("the pinned upper bound must decrease")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
