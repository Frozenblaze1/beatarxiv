"""Certify a lower bound on the limiting covered fraction, in parts per billion."""

import argparse
import json
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

MARKS = 7
BASELINE = 882352941
SCALE = 10**9
MAX_BYTES = 1024 * 1024
MAX_ROWS = 8192
MAX_SPAN = 10**6
MAX_WEIGHT = 10**40


def integer(value: object, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError("expected a bounded integer")
    return value


@dataclass(frozen=True)
class Row:
    pattern: tuple[int, ...]
    weight: int

    @classmethod
    def parse(cls, obj: object, span: int) -> "Row":
        if not isinstance(obj, dict) or obj.keys() != {"pattern", "weight"}:
            raise ValueError("expected a pattern and a weight")
        raw = obj["pattern"]
        if not isinstance(raw, list) or len(raw) != MARKS:
            raise ValueError("wrong number of marks")
        b = tuple(integer(x, 0, span) for x in raw)
        if b[0] != 0 or b != tuple(sorted(b)):
            raise ValueError("marks must be nondecreasing from zero")
        if b[-1] == span and (b[1] == 0 or b[-2] == span):
            raise ValueError("a full-span row needs unique endpoints")
        return cls(b, integer(obj["weight"], 1, MAX_WEIGHT))


@dataclass(frozen=True)
class Mixture:
    span: int
    patterns: tuple[Row, ...]

    @classmethod
    def parse(cls, obj: object) -> "Mixture":
        if not isinstance(obj, dict) or obj.keys() != {"marks", "span", "patterns"}:
            raise ValueError("expected marks, span and patterns")
        integer(obj["marks"], MARKS, MARKS)
        n = integer(obj["span"], 1, MAX_SPAN)
        rows = obj["patterns"]
        if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_ROWS:
            raise ValueError("invalid row count")
        return cls(n, tuple(Row.parse(row, n) for row in rows))

    def coverage(self) -> Fraction:
        """The endpoint sorting lemma in README.md gives the load on every gap."""
        load: Counter[int] = Counter()
        links: Counter[int] = Counter()
        mass = 0
        for row in self.patterns:
            b, weight = row.pattern, row.weight
            mass += weight
            for a, c in combinations(b, 2):
                load[c - a] += weight
            if b[-1] == self.span:
                for x in b[1:-1]:
                    links[x] += weight
                    links[self.span - x] += weight
        load[0] *= 2
        load[self.span] *= 2
        peak = Fraction(max(load.values()))
        # On [k,k+1] the load is L_k + slope*x - q*x*x. An interior
        # maximum needs q>0, hence a full-span link at k+1.
        for j, right in links.items():
            k = j - 1
            q = right - links[k]
            slope = load[j] - load[k] + q
            if 0 < slope < 2 * q:
                peak = max(peak, load[k] + Fraction(slope**2, 4 * q))
        return Fraction(comb(MARKS, 2) * mass, self.span) / peak

    def score(self) -> int:
        ratio = self.coverage()
        return SCALE * ratio.numerator // ratio.denominator


def unique_object(pairs):
    obj = {}
    for name, value in pairs:
        if name in obj:
            raise ValueError("duplicate key")
        obj[name] = value
    return obj


def reject(value: str):
    raise ValueError("only integer JSON numbers are allowed")


def small_int(s: str) -> int:
    if len(s) > 42:
        raise ValueError("integer too large")
    return int(s)


def read(path: Path) -> Mixture:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected a regular file up to one MiB")
    with path.open("rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("file too large")
    doc = json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=unique_object,
        parse_int=small_int,
        parse_float=reject,
        parse_constant=reject,
    )
    return Mixture.parse(doc)


def self_test() -> None:
    fixture = Path(__file__).resolve().parent / "data" / "baseline.json"
    if read(fixture).score() != BASELINE:
        raise ValueError("baseline mismatch")
    # This mixture peaks inside an interval, strictly above all knot loads.
    example = {
        "marks": MARKS,
        "span": 3,
        "patterns": [{"pattern": [0, 1, 1, 2, 2, 2, 3], "weight": 1}],
    }
    if Mixture.parse(example).coverage() != Fraction(5, 8):
        raise ValueError("interior peak missed")
    # The differences of 2^i-1 are distinct. Only the full span has load two.
    xs = [2**i - 1 for i in range(MARKS)]
    sample = {
        "marks": MARKS,
        "span": xs[-1],
        "patterns": [{"pattern": xs, "weight": 3}],
    }
    if Mixture.parse(sample).coverage() != Fraction(comb(MARKS, 2), 2 * xs[-1]):
        raise ValueError("endpoint multiplicity")
    for bad in (
        {**example, "span": True},
        {**example, "patterns": []},
        {**sample, "patterns": [{"pattern": [0, 0, *xs[2:]], "weight": 1}]},
        {**sample, "patterns": [{"pattern": [*xs[:-2], xs[-1], xs[-1]], "weight": 1}]},
        {**sample, "patterns": [{"pattern": xs, "weight": False}]},
    ):
        try:
            Mixture.parse(bad)
        except ValueError:
            continue
        raise ValueError("negative control accepted")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            self_test()
            print("OK")
            return 0
        if args.candidate is None:
            parser.error("provide a witness or --self-test")
        value = read(args.candidate).score()
        if args.require_improvement and value <= BASELINE:
            raise ValueError("candidate does not improve the baseline")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
