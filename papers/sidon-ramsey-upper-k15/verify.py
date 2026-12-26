#!/usr/bin/env python3
"""Verify an upper bound on SR(15) by a window or short-ruler census."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys

K = 15
BASELINE = 297
MAX_BYTES = 1_048_576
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


# Optimal spans from A003022 and counts by span up to reflection from
# https://www.feiri.de/ogr/nearopt.html. See README for the assumptions.
MARKS = 19
NEXT = 283
FIRST = 246
COUNTS = (1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 1, 0, 0, 1, 0, 1, 2, 2, 0, 0, 2, 0, 3, 5, 3, 5, 5, 10)
MAX_N = FIRST + len(COUNTS)
SMALL = 216
SHORT_COUNTS = (1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 4, 3, 2, 1, 2, 3, 9, 17, 19, 32, 51, 113, 124, 242, 401, 656, 1058, 1683, 2762, 4279, 6975, 10406, 16802)
ALPHABET = "123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0-_!#$%&()*+,./:;<=>?@[]^{}|~"


@dataclass
class Budget:
    nodes: int = 3_000_000
    orientations: int = 6_000_000
    placements: int = 2_000_000


def masks(gaps: tuple[int, ...]) -> tuple[int, int]:
    """Bit d of 'back' is the distance from the newest mark to an older one."""
    used = back = span = 0
    forward = 1
    for gap in gaps:
        back = (back | 1) << gap
        if back & used:
            raise ValueError("repeated difference")
        used |= back
        span += gap
        forward |= 1 << span
    return forward, back | 1


def large(raw: object) -> tuple[int, ...]:
    if not isinstance(raw, list) or len(raw) != sum(COUNTS):
        raise ValueError("incomplete large catalogue")
    seen = set()
    counts = [0]*len(COUNTS)
    for row in raw:
        if not isinstance(row, list) or len(row) != MARKS-1:
            raise ValueError("wrong number of gaps")
        if any(type(x) is not int or not 1 <= x < MAX_N for x in row):
            raise ValueError("invalid gap")
        span = sum(row)
        if not FIRST <= span < MAX_N:
            raise ValueError("unsupported span")
        counts[span-FIRST] += 1
        seen.update(masks(tuple(row)))
    if tuple(counts) != COUNTS or len(seen) != 2*len(raw):
        raise ValueError("large catalogue mismatch")
    return tuple(sorted(seen))


def smaller(text: object, span: int) -> list[tuple[int, int]]:
    # One character per gap. Rulers with >=3 marks cannot equal their
    # reversal because the two outer gaps would be equal.
    expected = SHORT_COUNTS[:span-SMALL+1]
    size = MARKS-2
    if not isinstance(text, str) or len(text) != sum(expected)*size:
        raise ValueError("incomplete smaller catalogue")
    decode = {c: d for d, c in enumerate(ALPHABET, 1)}
    counts = [0]*len(expected)
    seen = set()
    for start in range(0, len(text), size):
        gaps = tuple(decode.get(c, 0) for c in text[start:start+size])
        d = sum(gaps)
        if not SMALL <= d <= span or 0 in gaps:
            raise ValueError("invalid smaller ruler")
        counts[d-SMALL] += 1
        seen.update(masks(gaps))
    if tuple(counts) != expected or len(seen) != 2*sum(expected):
        raise ValueError("smaller catalogue mismatch")
    return sorted((x.bit_length()-1, x) for x in seen)


class Search:
    """Disjoint smaller classes on one residual domain."""

    def __init__(self, domain: int, span: int, catalogue: list[tuple[int, int]],
                 budget: Budget):
        self.domain, self.span, self.budget = domain, span, budget
        n = domain.bit_length()
        self.rows: list[int] = []
        self.incident = [0]*n
        first, last = [0]*n, [0]*n
        for length, row in catalogue:
            if length > span:
                break
            budget.orientations -= 1
            if budget.orientations < 0:
                raise ValueError("catalogue scan limit")
            starts = domain & (domain >> length)
            while starts:
                b = starts & -starts
                starts -= b
                x = b.bit_length()-1
                placed = row << x
                if placed & domain != placed:
                    continue
                budget.placements -= 1
                if budget.placements < 0 or len(self.rows) >= 100_000:
                    raise ValueError("too many placements")
                bit = 1 << len(self.rows)
                self.rows.append(placed)
                first[x] |= bit
                last[x+length] |= bit
                while placed:
                    j = placed & -placed
                    placed -= j
                    self.incident[j.bit_length()-1] |= bit
        for i in range(n-1):
            first[n-2-i] |= first[n-1-i]
            last[i+1] |= last[i]
        self.inside = [[0]*n for _ in range(n)]
        for a in range(n-SMALL):
            for b in range(a+SMALL, min(n, a+span+1)):
                self.inside[a][b] = first[a] & last[b]
        self.all_rows = (1 << len(self.rows))-1
        # Cache intersections only while their total bit size stays bounded.
        self.cache: list[int | None] = [None]*min(len(self.rows), 128_000_000//max(1, len(self.rows)))

    def compatible(self, i: int) -> int:
        if i < len(self.cache):
            saved = self.cache[i]
            if saved is not None:
                return saved
        mask = self.rows[i]
        used = 0
        while mask:
            b = mask & -mask
            mask -= b
            used |= self.incident[b.bit_length()-1]
        result = self.all_rows ^ used
        if i < len(self.cache):
            self.cache[i] = result
        return result

    def possible(self, free: int, p: int, choices: int) -> bool:
        self.budget.nodes -= 1
        if self.budget.nodes < 0:
            raise ValueError("search limit")
        if not p:
            return True
        # Delete p-1 extreme points. At least one of p disjoint classes
        # avoids the deletion. Pick the window with the fewest choices.
        high, low = free, free
        ends = []
        for _ in range(p):
            y = high.bit_length()-1
            high ^= 1 << y
            ends.append(y)
        best = None
        selected = 0
        for right in reversed(ends):
            b = low & -low
            low -= b
            left = b.bit_length()-1
            if right-left > self.span:
                continue
            inside = choices & self.inside[left][right]
            if not inside:
                return False
            count = inside.bit_count()
            if best is None or count < best:
                selected, best = inside, count
        if best is None or p == 1:
            return True  # No covered window, or a final class still fits.
        # Any packing has a first eligible row. Remove earlier alternatives
        # from consideration. The temporarily deleted sites remain available.
        while selected:
            bit = selected & -selected
            selected -= bit
            choices -= bit
            i = bit.bit_length()-1
            if self.possible(free ^ self.rows[i], p-1, choices & self.compatible(i)):
                return True
        return False


def residuals(n: int, patterns: tuple[int, ...], budget: Budget) -> list[tuple[int, tuple[int, ...]]]:
    """Every possible exact count of MARKS-point classes, including nonmaximal packs."""
    rows = [row << start for row in patterns for start in range(n-row.bit_length()+1)]
    edges = []
    for i, row in enumerate(rows):
        bits = 0
        for j in range(i+1, len(rows)):
            if row & rows[j] == 0:
                bits |= 1 << j
        edges.append(bits)
    minimum = max(0, n-K*(MARKS-1))
    roots = set()

    def visit(free: int, a: int, available: int) -> None:
        budget.nodes -= 1
        if budget.nodes < 0:
            raise ValueError("packing limit")
        if a >= minimum:
            sites = tuple(x for x in range(n) if free & (1 << x))
            mirror = tuple(n-1-x for x in reversed(sites))
            roots.add((a, min(sites, mirror)))
            if len(roots) > 256:
                raise ValueError("too many residual domains")
        while a < K and a+available.bit_count() >= minimum and available:
            b = available & -available
            available -= b
            i = b.bit_length()-1
            visit(free ^ rows[i], a+1, available & edges[i])

    visit((1 << n)-1, 0, (1 << len(rows))-1)
    return sorted(roots)


def score(doc: object) -> int:
    if isinstance(doc, dict) and "values" in doc:
        return Window.parse(doc).score()
    plain = {"k", "n", "gaps"}
    if not isinstance(doc, dict) or set(doc) not in (plain, plain | {"short", "widths"}):
        raise ValueError("invalid fields")
    k, n = doc["k"], doc["n"]
    if type(k) is not int or k != K or type(n) is not int or not K*(MARKS-2) < n <= min(NEXT, MAX_N):
        raise ValueError("invalid parameters")
    budget = Budget()
    roots = residuals(n, large(doc["gaps"]), budget)
    if not roots:
        if "short" in doc:
            raise ValueError("unused second layer")
        return n
    widths = doc.get("widths")
    if not isinstance(widths, list) or len(widths) != len(roots):
        raise ValueError("largest classes can coexist")
    if any(type(w) is not int or not SMALL <= w < SMALL+len(SHORT_COUNTS) for w in widths):
        raise ValueError("invalid span")
    catalogue = smaller(doc["short"], max(widths))
    for (a, sites), width in zip(roots, widths):
        left = K-a
        slack = left*(MARKS-1)-len(sites)
        p = left-slack
        if p <= 0 or len(sites) < p*(MARKS-1):
            raise ValueError("no smaller-class obstruction")
        domain = sum(1 << x for x in sites)
        search = Search(domain, width, catalogue, budget)
        if search.possible(domain, p, search.all_rows):
            raise ValueError("a remaining case was not excluded")
    return n


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def reject_noninteger(_: str) -> None:
    raise ValueError("expected integer values")


def integer(token: str) -> int:
    if len(token) > 32:
        raise ValueError("integer too large")
    return int(token)


def read_witness(path: Path) -> object:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected a regular file within the byte cap")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds byte cap")
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                     parse_int=integer, parse_float=reject_noninteger, parse_constant=reject_noninteger)
    return obj


def self_test() -> int:
    baseline = Window.parse(read_witness(Path(__file__).resolve().parent / "data" / "baseline.json"))
    if baseline.score() != BASELINE:
        raise ValueError("incorrect baseline")
    upper, _ = baseline.bounds()
    if upper != -83_579_539_827_839_277_996 * len(baseline.values):
        raise ValueError("incorrect variance excess")
    for rows in ([], [[1]*(MARKS-1)]*sum(COUNTS)):
        try:
            score({"k": K, "n": MAX_N, "gaps": rows})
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
        value = score(read_witness(args.candidate))
        if args.require_improvement and value >= BASELINE:
            raise ValueError("the pinned upper bound must decrease")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
