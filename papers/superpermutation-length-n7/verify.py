#!/usr/bin/env python3
"""Exact verifier for superpermutations on 7 symbols.

A superpermutation on 7 symbols is a word over the alphabet 0, 1, ..., 6 in which each of
the 7! = 5040 orderings of the alphabet occurs as 7 consecutive letters. The word is
linear: a block of 7 letters never wraps from the end of the word back to its start.
metric_value is the number of letters, so smaller is better.

Pinned paper baseline: 5913 = 1! + 2! + ... + 7!, the recursive construction of Ashlock and
Tillotson (1993) as stated in Engen and Vatter, arXiv:1810.08252v4, Proposition 2.2. The
baseline word is data/baseline.json; the self-test rebuilds it from the construction.

Zero third-party dependencies. Works on strings and integers only. Never relies on
`assert`, so the rejection controls stay active under `python -O`.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path
from typing import Any

N = 7
ALPHABET = "0123456"
UPSTREAM_ALPHABET = "1234567"  # the symbols used by the source of the published 5905-letter word
PERMUTATIONS = 5040            # 7!
BASELINE = 5913                # 1! + 2! + 3! + 4! + 5! + 6! + 7!
MAX_WORD = N * PERMUTATIONS    # 35280: every permutation written out in full, one after another
MAX_BYTES = 65536

PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_PATH = PROBLEM_DIR / "data" / "baseline.json"
PROVENANCE_PATH = PROBLEM_DIR / "data" / "provenance.json"
RECORD_PATH = PROBLEM_DIR / "submissions" / "halfar_tie_5905.json"
# SHA-256 of the 5913 letters of the baseline word (ASCII, no line end). The Superpermutation
# Almanac lists the same hash for its word W-0006 (Ashlock and Tillotson, 1993).
BASELINE_WORD_SHA256 = "6bf25d19ceed8e6ab0b3a80c613ddaf2b277ce84416acc744c6c292a1495a585"
RECORD_VALUE = 5905
# SHA-256 of the published 5905-letter word in its upstream alphabet 1..7 (ASCII, no line end):
# class 7-5905-014 in ties/classes.tsv of github.com/jhalfar/superpermutations.
RECORD_UPSTREAM_SHA256 = "772c5c389e76b841785a420e2fdefdd8cdf2aaec3d77b83657535c749f922e13"


def count_permutations(word: str, alphabet: str) -> int:
    """Number of different permutations of `alphabet` that occur in `word` as consecutive letters.

    A window is a block of len(alphabet) consecutive letters of the word. Windows do not wrap.
    A window counts when its letters are exactly the letters of the alphabet, each once.
    """
    n = len(alphabet)
    full = set(alphabet)
    found: set[str] = set()
    for start in range(len(word) - n + 1):
        window = word[start:start + n]
        if set(window) == full:
            found.add(window)
    return len(found)


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check a superpermutation on 7 symbols. Returns (ok, errors, number of letters)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0
    if set(doc) != {"word"}:
        return False, ["the object must have exactly one key, \"word\""], 0
    word = doc["word"]
    if not isinstance(word, str):
        return False, ["word must be a JSON string of the digits 0 through 6"], 0
    if len(word) > MAX_WORD:
        return False, [f"word has more than {MAX_WORD} letters (resource cap)"], 0
    for position, letter in enumerate(word):
        if letter not in ALPHABET:
            return False, [f"letter {ascii(letter)} at position {position} is not one of the digits 0 through 6"], 0
    found = count_permutations(word, ALPHABET)
    if found != PERMUTATIONS:
        return False, [f"the word contains {found} of the {PERMUTATIONS} permutations"], 0
    return True, [], len(word)


def beats_baseline(value: int) -> bool:
    return value < BASELINE


def recursive_word(n: int) -> str:
    """The recursive superpermutation on the symbols 0..n-1, of length 1! + 2! + ... + n!.

    Start from the word "0". To add symbol k, list the permutations of 0..k-1 in the order in
    which they first occur in the current word, turn each permutation p into the block p k p,
    and write the blocks one after another, each overlapping the text so far as far as it can.
    """
    word = "0"
    for k in range(1, n):
        old = set(ALPHABET[:k])
        order: list[str] = []
        seen: set[str] = set()
        for start in range(len(word) - k + 1):
            window = word[start:start + k]
            if set(window) == old and window not in seen:
                seen.add(window)
                order.append(window)
        out = ""
        for p in order:
            block = p + ALPHABET[k] + p
            overlap = 0
            for size in range(min(len(out), len(block)), 0, -1):
                if out.endswith(block[:size]):
                    overlap = size
                    break
            out += block[overlap:]
        word = out
    return word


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
            return None, f"{path.name} is not a regular file"
        if path.stat().st_size > MAX_BYTES:
            return None, f"{path.name} exceeds {MAX_BYTES} bytes"
        with path.open("rb") as handle:
            raw = handle.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return None, f"{path.name} exceeds {MAX_BYTES} bytes"
        return parse_json(raw.decode("utf-8")), ""
    except (OSError, ValueError, RecursionError) as exc:
        return None, f"cannot read {path.name}: {ascii(str(exc))}"


def _check_provenance() -> str:
    """data/provenance.json must state the values and hashes that this file checks."""
    record, err = _load(PROVENANCE_PATH)
    if err:
        return err
    try:
        stated = (
            record["paper_baseline"]["value"],
            record["paper_baseline"]["word_sha256"],
            record["record_artifact"]["value"],
            record["record_artifact"]["upstream"]["word_sha256"],
        )
    except (KeyError, TypeError):
        return "data/provenance.json lacks the baseline or record fields"
    if stated != (BASELINE, BASELINE_WORD_SHA256, RECORD_VALUE, RECORD_UPSTREAM_SHA256):
        return "data/provenance.json disagrees with the constants in verify.py"
    return ""


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    err = _check_provenance()
    if err:
        return fail(err)

    # 1. The window count at smaller alphabets, against the factorial sums 1, 3, 9, 33, 153, 873.
    #    For up to 5 symbols these lengths are the known minima, so dropping any one letter
    #    must lose a permutation.
    total, factorial = 0, 1
    for n in range(1, N):
        factorial *= n
        total += factorial
        alphabet = ALPHABET[:n]
        word = recursive_word(n)
        if len(word) != total or count_permutations(word, alphabet) != factorial:
            return fail(f"recursive word on {n} symbols: length {len(word)}, expected {total} with all {factorial} permutations")
        if n <= 5:
            for cut in range(len(word)):
                if count_permutations(word[:cut] + word[cut + 1:], alphabet) == factorial:
                    return fail(f"a word shorter than the known minimum {total} was accepted for {n} symbols")
    if count_permutations("012010210", "012") != 6 or count_permutations("01201021", "012") != 5:
        return fail("the 3-symbol examples 012010210 and 01201021 must contain 6 and 5 permutations")

    # 2. The pinned paper baseline: accepted, 5913 letters, equal to the rebuilt construction.
    baseline, err = _load(BASELINE_PATH)
    if err:
        return fail(err)
    ok, errs, value = verify_candidate(baseline)
    if not ok or value != BASELINE:
        return fail(f"baseline: ok={ok}, value={value}, errs={errs}")
    if beats_baseline(value) or not beats_baseline(BASELINE - 1):
        return fail("the baseline must not count as an improvement, and one letter fewer must")
    base_word = baseline["word"]
    if base_word != recursive_word(N):
        return fail("data/baseline.json is not the recursive construction on 7 symbols")
    if hashlib.sha256(base_word.encode("ascii")).hexdigest() != BASELINE_WORD_SHA256:
        return fail("data/baseline.json does not match BASELINE_WORD_SHA256")

    # 3. The published 5905-letter word: accepted, and the same word as the upstream file once
    #    the symbols are renamed back from 0..6 to 1..7.
    record, err = _load(RECORD_PATH)
    if err:
        return fail(err)
    ok, errs, value = verify_candidate(record)
    if not ok or value != RECORD_VALUE or not beats_baseline(value):
        return fail(f"record word: ok={ok}, value={value}, errs={errs}")
    rec_word = record["word"]
    upstream = rec_word.translate(str.maketrans(ALPHABET, UPSTREAM_ALPHABET))
    if hashlib.sha256(upstream.encode("ascii")).hexdigest() != RECORD_UPSTREAM_SHA256:
        return fail("the 5905-letter word does not match RECORD_UPSTREAM_SHA256")

    # 4. The longest word the cap allows: all 5040 permutations written out one after another.
    longest = "".join("".join(p) for p in itertools.permutations(ALPHABET))
    ok, errs, value = verify_candidate({"word": longest})
    if not ok or value != MAX_WORD:
        return fail(f"concatenation of all permutations: ok={ok}, value={value}, errs={errs}")

    # 5. Rejection controls.
    middle = len(rec_word) // 2
    swapped = "5" if base_word[100] != "5" else "4"
    negatives: dict[str, Any] = {
        "baseline without its last letter": {"word": base_word[:-1]},
        "baseline without its first letter": {"word": base_word[1:]},
        "baseline rotated by one letter (complete only if windows wrapped)": {"word": base_word[1:] + base_word[0]},
        "baseline with one letter changed": {"word": base_word[:100] + swapped + base_word[101:]},
        "record word without one middle letter": {"word": rec_word[:middle] + rec_word[middle + 1:]},
        "record word without its last letter": {"word": rec_word[:-1]},
        "record word in the upstream alphabet 1..7": {"word": upstream},
        "last letter replaced by 7": {"word": base_word[:-1] + "7"},
        "full-width digit in place of the first 0": {"word": "\uff10" + base_word[1:]},
        "Arabic-Indic digit in place of the first 0": {"word": "\u0660" + base_word[1:]},
        "line end after the word": {"word": base_word + "\n"},
        "space inside the word": {"word": base_word[:7] + " " + base_word[7:]},
        "recursive word on 6 symbols": {"word": recursive_word(6)},
        "every letter the same": {"word": "0" * BASELINE},
        "empty word": {"word": ""},
        "one letter more than the cap": {"word": longest + "0"},
        "word as a list of letters": {"word": list(base_word)},
        "word as a list of integers": {"word": [int(letter) for letter in base_word]},
        "word as a list holding the word": {"word": [base_word]},
        "word as an integer": {"word": 123456},
        "word as a boolean": {"word": True},
        "word as null": {"word": None},
        "extra key": {"word": base_word, "n": 7},
        "missing key": {},
        "wrong key": {"words": base_word},
        "wrong root type": [{"word": base_word}],
        "root is the bare word": base_word,
    }
    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            return fail(f"negative control '{name}' was accepted")

    # 6. The strict JSON reader.
    if parse_json('{"word": "0"}') != {"word": "0"}:
        return fail("the JSON reader must read a plain object")
    bad_texts = {
        "duplicate key": '{"word": "0", "word": "1"}',
        "NaN": '{"word": NaN}',
        "Infinity": '{"word": -Infinity}',
        "truncated": '{"word": "0123456',
        "two documents": '{"word": "0"} {"word": "1"}',
    }
    for name, text in bad_texts.items():
        try:
            parse_json(text)
        except ValueError:
            continue
        return fail(f"malformed JSON control '{name}' was accepted")

    print(
        f"OK: baseline {BASELINE} verified and rebuilt from the recursive construction, "
        f"published {RECORD_VALUE}-letter word verified, "
        f"{len(negatives) + len(bad_texts)} rejection controls rejected."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the word is shorter than the pinned paper baseline {BASELINE}. "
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
        print(f"ERROR: valid word ({value} letters) is not shorter than the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": value}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
