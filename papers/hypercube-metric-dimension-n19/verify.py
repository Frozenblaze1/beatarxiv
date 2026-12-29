#!/usr/bin/env python3
"""Exact verifier for resolving sets of the 19-dimensional hypercube Q_19 (OEIS A303735, n = 19).

The vertices of Q_19 are the 2^19 = 524,288 strings of 19 characters 0 and 1. The distance
between two strings is the number of positions in which they differ. A list of strings,
called landmarks, resolves Q_19 when no two different strings have the same distances to all
the landmarks. The least possible number of landmarks is the metric dimension beta(Q_19),
which is 10 or 11 by the sources quoted in README.md.

A witness is a list of landmarks. Its value is the number of landmarks, so smaller is better.
Baseline: 11 landmarks (arXiv:2612.39091; the pinned certificate is from that paper's
repository, MIT licence). See README.md.

The check is the definition itself: the distances from every one of the 2^19 strings to all
the landmarks are computed, and the 2^19 resulting lists of distances must all be different.

Zero third-party dependencies, integer arithmetic only. Never relies on `assert`, so the
rejection controls stay active under `python -O`.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path
from typing import Any

N = 19                          # dimension of the hypercube
BASELINE = 11                   # pinned paper baseline (number of landmarks; smaller is better)
MAX_LANDMARKS = 19              # format cap: 19 landmarks always suffice (see README.md)
MAX_BYTES = 10_000
FIELD_BITS = 5                  # one 5-bit field per landmark: a distance is at most 19 < 32
PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_PATH = PROBLEM_DIR / "data" / "baseline.json"
# SHA-256 of the certificate file as published (11 lines of + and -, see data/source.json).
UPSTREAM_SHA256 = "eb461e88aa7d6d5aa973b939bce549b27e2d7c3d4278a44a6967acb1af1f8adb"
# beta(Q_1), ..., beta(Q_5) from OEIS A303735. The self-test recomputes them by trying every set.
SMALL_VALUES = (1, 2, 3, 4, 4)


def _is_strict_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def distance(u: str, v: str) -> int:
    """Number of positions in which two strings of the same length differ."""
    return sum(1 for a, b in zip(u, v) if a != b)


def word(index: int, length: int) -> str:
    """`index` written in binary with exactly `length` characters, most significant bit first."""
    return "".join("1" if (index >> (length - 1 - c)) & 1 else "0" for c in range(length))


def _packed_distances(pieces: list[str], length: int) -> list[int]:
    """Entry a is the sum over i of distance(word(a, length), pieces[i]) * 32**i.

    Field i of the integer holds one distance, so the integer encodes the whole list of
    distances as long as every field stays below 32.
    """
    keys = []
    for a in range(1 << length):
        s = word(a, length)
        key = 0
        for i, piece in enumerate(pieces):
            key += distance(s, piece) << (FIELD_BITS * i)
        keys.append(key)
    return keys


def _halves(n: int, landmarks: list[str]) -> tuple[int, list[int], list[int]]:
    """Packed distances on the first n // 2 positions and on the remaining positions.

    Write a string x of n characters as x = s + t with len(s) = n // 2. For every landmark w,
        distance(x, w) = distance(s, w[:n // 2]) + distance(t, w[n // 2:]),
    and the sum is at most n < 32, so adding the two packed integers adds field by field with
    no carry. Hence head[a] + tail[b] encodes the list of distances from the string
    word(a, n // 2) + word(b, n - n // 2) to all the landmarks, and two strings get the same
    integer exactly when they have the same list of distances.
    """
    if not 1 <= n < (1 << FIELD_BITS) or any(len(w) != n for w in landmarks):
        raise ValueError("internal error: bad dimension or landmark length")
    cut = n // 2
    head = _packed_distances([w[:cut] for w in landmarks], cut)
    tail = _packed_distances([w[cut:] for w in landmarks], n - cut)
    return cut, head, tail


def resolves(n: int, landmarks: list[str]) -> bool:
    """True exactly when all 2^n strings have different lists of distances to the landmarks."""
    _, head, tail = _halves(n, landmarks)
    seen: set[int] = set()
    for a, head_key in enumerate(head):
        seen.update([head_key + tail_key for tail_key in tail])
        if len(seen) != (a + 1) * len(tail):
            return False            # two of the strings seen so far share a list of distances
    return len(seen) == 1 << n


def unresolved_pair(n: int, landmarks: list[str]) -> tuple[str, str] | None:
    """Two different strings with the same distances to every landmark, or None if there are none.

    Used for error messages and in the self-test. Acceptance is decided by resolves() alone.
    """
    cut, head, tail = _halves(n, landmarks)
    first: dict[int, int] = {}
    for a, head_key in enumerate(head):
        for b, tail_key in enumerate(tail):
            key = head_key + tail_key
            index = (a << (n - cut)) | b
            if key in first:
                return word(first[key], n), word(index, n)
            first[key] = index
    return None


def _parse(doc: Any) -> tuple[str, list[str]]:
    """Format checks only. Returns (error, landmarks); the error is empty when the format is right."""
    if not isinstance(doc, dict):
        return "root must be a JSON object", []
    if set(doc) != {"n", "landmarks"}:
        return "the object must have exactly the keys \"n\" and \"landmarks\"", []
    if not _is_strict_int(doc["n"]) or doc["n"] != N:
        return f"n must be the exact integer {N}", []
    landmarks = doc["landmarks"]
    if not isinstance(landmarks, list):
        return "landmarks must be a list of strings", []
    if not 1 <= len(landmarks) <= MAX_LANDMARKS:
        return f"landmarks must hold between 1 and {MAX_LANDMARKS} strings", []
    for i, w in enumerate(landmarks):
        if not isinstance(w, str):
            return f"landmarks[{i}] is not a string", []
        if len(w) != N:
            return f"landmarks[{i}] does not have exactly {N} characters", []
        if any(ch != "0" and ch != "1" for ch in w):
            return f"landmarks[{i}] has a character other than 0 and 1", []
    place: dict[str, int] = {}
    for i, w in enumerate(landmarks):
        if w in place:
            return f"landmarks[{place[w]}] and landmarks[{i}] are equal; landmarks must be different", []
        place[w] = i
    return "", list(landmarks)


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check a list of landmarks of Q_19. Returns (ok, errors, number of landmarks)."""
    err, landmarks = _parse(doc)
    if err:
        return False, [err], 0
    if not resolves(N, landmarks):
        pair = unresolved_pair(N, landmarks)
        if pair is None or not _same_distances(pair[0], pair[1], landmarks):
            return False, [f"the landmarks do not resolve Q_{N}"], 0
        u, v = pair
        shared = ", ".join(str(distance(u, w)) for w in landmarks)
        return False, [
            f"the strings {u} and {v} have the same distances to all landmarks ({shared}), "
            f"so the landmarks do not resolve Q_{N}"
        ], 0
    return True, [], len(landmarks)


def beats_baseline(value: int) -> bool:
    return value < BASELINE


def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON key {key!a}")
        out[key] = value
    return out


def _no_nonfinite(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant {token!a} is not allowed")


def parse_json(text: str) -> Any:
    """Strict JSON: duplicate keys and NaN / Infinity are errors."""
    return json.loads(text, object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


def _load(path: Path) -> tuple[Any, str]:
    try:
        if not path.is_file():
            return None, f"{path.name!a} is not a regular file"
        if path.stat().st_size > MAX_BYTES:
            return None, f"{path.name!a} exceeds {MAX_BYTES} bytes"
        with path.open("rb") as handle:
            raw = handle.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return None, f"{path.name!a} exceeds {MAX_BYTES} bytes"
        return parse_json(raw.decode("utf-8")), ""
    except (OSError, ValueError, RecursionError) as exc:
        return None, f"cannot read {path.name!a}: {ascii(str(exc))}"


def _by_definition(n: int, landmarks: list[str]) -> bool:
    """The definition with no packing and no splitting. Only for small n, in the self-test."""
    lists = set()
    for bits in itertools.product("01", repeat=n):
        x = "".join(bits)
        lists.add(tuple(distance(x, w) for w in landmarks))
    return len(lists) == 2 ** n


def _same_distances(u: str, v: str, landmarks: list[str]) -> bool:
    """True when u and v are different strings of N characters 0/1 that no landmark tells apart."""
    for x in (u, v):
        if len(x) != N or any(ch != "0" and ch != "1" for ch in x):
            return False
    return u != v and all(distance(u, w) == distance(v, w) for w in landmarks)


def _flip(w: str) -> str:
    return "".join("1" if ch == "0" else "0" for ch in w)


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    # 1. The distance, on the example of arXiv:2612.39091, Section 1: the landmark 0010 does not
    #    tell 0111 from 1000 (distance 2 each), the landmark 0000 does (distances 3 and 1).
    if (distance("0010", "0111"), distance("0010", "1000")) != (2, 2):
        return fail("distance to the landmark 0010")
    if (distance("0000", "0111"), distance("0000", "1000")) != (3, 1):
        return fail("distance to the landmark 0000")
    if word(5, 4) != "0101" or word(0, 0) != "" or word(6, 3) != "110":
        return fail("binary words")
    if [word(a, 2) for a in range(4)] != ["00", "01", "10", "11"]:
        return fail("order of the binary words")

    # 2. Small cubes. For n = 1, ..., 5 the sets of landmarks are tried in order of size, and the
    #    least size that resolves Q_n must be the known value (every smaller set is tried and must
    #    fail). For n <= 4 each answer is also compared with the bare definition, and each reported
    #    pair is checked.
    for n, want in enumerate(SMALL_VALUES, start=1):
        vertices = [word(a, n) for a in range(1 << n)]
        least = 0
        for size in range(1, n + 1):
            found = False
            for subset in itertools.combinations(vertices, size):
                chosen = list(subset)
                ok = resolves(n, chosen)
                if n <= 4:
                    pair = unresolved_pair(n, chosen)
                    if ok != _by_definition(n, chosen) or ok != (pair is None):
                        return fail(f"n = {n}: the fast check disagrees with the definition on {chosen}")
                    if pair is not None and (
                        pair[0] == pair[1] or any(distance(pair[0], w) != distance(pair[1], w) for w in chosen)
                    ):
                        return fail(f"n = {n}: wrong unresolved pair for {chosen}")
                found = found or ok
                if found and n == 5:
                    break
            if found:
                least = size
                break
        if least != want:
            return fail(f"the least number of landmarks for Q_{n} must be {want}, got {least}")

    # 3. The pinned baseline: 11 landmarks, the published certificate, not an improvement.
    doc, err = _load(BASELINE_PATH)
    if err:
        return fail(err)
    ok, errs, value = verify_candidate(doc)
    if not ok or value != BASELINE:
        return fail(f"baseline witness: ok={ok}, value={value}, errs={errs}")
    base = list(doc["landmarks"])
    as_published = "".join("".join("+" if ch == "0" else "-" for ch in w) + "\n" for w in base)
    if hashlib.sha256(as_published.encode("ascii")).hexdigest() != UPSTREAM_SHA256:
        return fail("data/baseline.json is not the published certificate")
    if beats_baseline(BASELINE) or beats_baseline(BASELINE + 1) or not beats_baseline(BASELINE - 1):
        return fail("only a value below the baseline counts as an improvement")

    def with_landmarks(landmarks: Any, n: Any = N) -> dict[str, Any]:
        return {"n": n, "landmarks": landmarks}

    # 4. A second witness, proved by hand: the all-zero string and the 18 strings with a single 1
    #    in one of the first 18 positions. The first distance is the number of ones of x, and the
    #    distance to the string with its 1 in position i is that number plus 1 - 2 x_i.
    unit = ["".join("1" if c == i else "0" for c in range(N)) for i in range(N)]
    trivial = ["0" * N] + unit[: N - 1]
    ok, errs, value = verify_candidate(with_landmarks(trivial))
    if not ok or value != N or beats_baseline(value):
        return fail(f"the {N} trivial landmarks: ok={ok}, value={value}, errs={errs}")

    # 5. Lists that have the right format but do not resolve Q_19. Each comes with two strings
    #    that no landmark of the list tells apart; this is checked with distance() alone.
    unresolved: dict[str, tuple[list[str], str, str]] = {}
    for i in range(len(base)):
        ten = base[:i] + base[i + 1:]
        pair = unresolved_pair(N, ten)
        if pair is None:
            return fail(f"the baseline without landmark {i} must not resolve Q_{N}")
        if distance(pair[0], base[i]) == distance(pair[1], base[i]):
            return fail(f"landmark {i} of the baseline must tell {pair[0]} from {pair[1]}")
        unresolved[f"baseline without landmark {i}"] = (ten, pair[0], pair[1])
    # The complement of a landmark w gives the distances 19 - distance(x, w): nothing new.
    _, u, v = unresolved["baseline without landmark 2"]
    unresolved["landmark 2 replaced by the complement of landmark 1"] = (
        base[:2] + [_flip(base[1])] + base[3:], u, v
    )
    # Two equal columns: the two strings with a single 1 in one of the last two positions look the same.
    unresolved["last two characters of every landmark equal"] = (
        [w[: N - 1] + w[N - 2] for w in base], unit[N - 2], unit[N - 1]
    )
    # Two opposite columns: the all-zero string and the string with ones in the last two positions only.
    unresolved["last two characters of every landmark opposite"] = (
        [w[: N - 1] + _flip(w[N - 2]) for w in base], "0" * N, "0" * (N - 2) + "11"
    )
    # Four landmarks give at most 20^4 = 160,000 lists of distances, fewer than 2^19 strings.
    if (N + 1) ** 4 >= 2 ** N:
        return fail("counting bound for four landmarks")
    few = base[:4]
    pair = unresolved_pair(N, few)
    if pair is None:
        return fail("four landmarks must not resolve Q_19")
    unresolved["four landmarks"] = (few, pair[0], pair[1])
    # One changed bit in the baseline.
    one_bit = {
        "first bit of the first landmark changed": [_flip(base[0][0]) + base[0][1:]] + base[1:],
        "last bit of the last landmark changed": base[:-1] + [base[-1][: N - 1] + _flip(base[-1][N - 1])],
    }
    for name, changed in one_bit.items():
        pair = unresolved_pair(N, changed)
        if pair is None:
            return fail(f"the baseline with the {name} must not resolve Q_{N}")
        unresolved[name] = (changed, pair[0], pair[1])
    for name, (landmarks, u, v) in unresolved.items():
        if _parse(with_landmarks(landmarks))[0]:
            return fail(f"control '{name}' must have the right format")
        if not _same_distances(u, v, landmarks):
            return fail(f"control '{name}': {u} and {v} must have the same distances to all landmarks")
        if verify_candidate(with_landmarks(landmarks))[0]:
            return fail(f"negative control '{name}' was accepted")

    # 6. Lists with the wrong format. Several of them would resolve the cube they describe.
    shorter = [w[: N - 1] for w in base]                    # 11 landmarks of Q_18
    if len(set(shorter)) != len(shorter) or not resolves(N - 1, shorter):
        return fail("the baseline without its last coordinate must resolve Q_18")
    longer = [w + "0" for w in base]
    w0 = base[0]
    rest = base[1:]
    twenty = trivial + [base[1]]                            # 20 different landmarks that resolve Q_19
    if len(set(twenty)) != MAX_LANDMARKS + 1:
        return fail("the control with 20 landmarks must have 20 different landmarks")
    malformed: dict[str, Any] = {
        "a landmark listed twice (12 entries)": with_landmarks(base + [base[0]]),
        "a landmark replaced by a copy of another": with_landmarks(base[:3] + [base[7]] + base[4:]),
        "20 landmarks": with_landmarks(twenty),
        "no landmark": with_landmarks([]),
        "landmarks of Q_18": with_landmarks(shorter),
        "landmarks of Q_18 with n = 18": with_landmarks(shorter, N - 1),
        "landmarks of 20 characters": with_landmarks(longer),
        "landmarks of 20 characters with n = 20": with_landmarks(longer, N + 1),
        "one landmark of 18 characters": with_landmarks([w0[: N - 1]] + rest),
        "one landmark of 20 characters": with_landmarks([w0 + "0"] + rest),
        "one empty landmark": with_landmarks([""] + rest),
        "a character 2": with_landmarks(["2" + w0[1:]] + rest),
        "plus and minus signs": with_landmarks(["".join("+" if ch == "0" else "-" for ch in w) for w in base]),
        "a space inside a landmark": with_landmarks([" " + w0[1:]] + rest),
        "a line end after a landmark": with_landmarks([w0 + "\n"] + rest),
        "an underscore inside a landmark": with_landmarks([w0[:9] + "_" + w0[10:]] + rest),
        "a binary prefix": with_landmarks(["0b" + w0[2:]] + rest),
        "full-width digits": with_landmarks(["\uff10" * N] + rest),
        "Arabic-Indic digits": with_landmarks(["\u0660" * N] + rest),
        "letters O and l": with_landmarks(["O" + w0[1:], "l" + base[1][1:]] + base[2:]),
        "landmark as an integer": with_landmarks([0] + rest),
        "landmark as a decimal integer of zeros and ones": with_landmarks([10 ** (N - 1) + 1] + rest),
        "landmark as a boolean": with_landmarks([False] + rest),
        "landmark as a float": with_landmarks([0.0] + rest),
        "landmark as null": with_landmarks([None] + rest),
        "landmark as a list of bits": with_landmarks([[int(ch) for ch in w] for w in base]),
        "landmark as a list of characters": with_landmarks([list(w0)] + rest),
        "landmark as an object": with_landmarks([{"bits": w0}] + rest),
        "landmarks inside a list": with_landmarks([base]),
        "landmarks as one string": with_landmarks(",".join(base)),
        "landmarks as an object": with_landmarks({str(i): w for i, w in enumerate(base)}),
        "n as a float": with_landmarks(base, float(N)),
        "n as a string": with_landmarks(base, str(N)),
        "n as a boolean": with_landmarks(base, True),
        "n as null": with_landmarks(base, None),
        "n = 18 with landmarks of 19 characters": with_landmarks(base, N - 1),
        "n missing": {"landmarks": base},
        "landmarks missing": {"n": N},
        "extra key": {"n": N, "landmarks": base, "metric_value": BASELINE - 1},
        "wrong root type": [with_landmarks(base)],
        "root is the bare list": base,
        "root is null": None,
    }
    for name, bad in malformed.items():
        if not _parse(bad)[0] or verify_candidate(bad)[0]:
            return fail(f"negative control '{name}' was accepted")

    # 7. The strict JSON reader.
    if parse_json('{"n": 19, "landmarks": ["01"]}') != {"n": 19, "landmarks": ["01"]}:
        return fail("the JSON reader must read a plain object")
    bad_texts = {
        "duplicate key": '{"n": 19, "landmarks": ["0"], "landmarks": ["1"]}',
        "NaN": '{"n": NaN, "landmarks": []}',
        "Infinity": '{"n": 19, "landmarks": [Infinity]}',
        "truncated": '{"n": 19, "landmarks": ["0101"',
        "two documents": '{"n": 19, "landmarks": []} {"n": 19, "landmarks": []}',
    }
    for name, text in bad_texts.items():
        try:
            parse_json(text)
        except ValueError:
            continue
        return fail(f"malformed JSON control '{name}' was accepted")

    print(
        f"OK: baseline of {BASELINE} landmarks verified on all {2 ** N} strings of Q_{N}, "
        f"{N} trivial landmarks verified, beta(Q_1..Q_{len(SMALL_VALUES)}) recomputed, "
        f"{len(unresolved) + len(malformed) + len(bad_texts)} rejection controls rejected."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness has fewer than {BASELINE} landmarks (the pinned paper baseline). "
        "scripts/check_witness.py compares with the live record.",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.error("provide a candidate JSON or use --self-test")

    doc, err = _load(args.candidate)
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 1
    ok, errs, value = verify_candidate(doc)
    if not ok:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(value):
        print(
            f"ERROR: valid witness ({value} landmarks) does not beat the paper baseline {BASELINE}",
            file=sys.stderr,
        )
        return 1
    print(json.dumps({"verified": True, "metric_value": value}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
