#!/usr/bin/env python3
"""Verify an upper bound on SR(14) by integer cyclic autocorrelations."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys

K = 14
BASELINE = 262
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


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def reject_noninteger(_: str) -> None:
    raise ValueError("expected integer values")


def read_witness(path: Path) -> Window:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected a regular file within the byte cap")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds byte cap")
    return Window.parse(json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                                   parse_float=reject_noninteger, parse_constant=reject_noninteger))


def self_test() -> int:
    baseline = read_witness(Path(__file__).resolve().parent / "data" / "baseline.json")
    upper, _ = baseline.bounds()
    if baseline.score() != BASELINE or upper != -62_684_338_944 * len(baseline.values):
        raise ValueError("failed to reproduce Agustin's 14-colour excess")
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
