# Stepping stones with 10 ones: count past 100

## Problem

The board is the infinite square grid. The **neighbours** of a cell are the eight cells that share a side or a corner with it: cell (r, c) has the neighbours (r + dr, c + dc) with dr and dc in {-1, 0, 1}, not both 0.

1. Put a stone marked **1** on each of **n** distinct cells. Any cells may be used, and ones may touch.
2. Then place stones marked 2, 3, 4, ..., m **in this order**. Stone k must go on an empty cell such that the stones on its eight neighbours, **at the moment k is placed**, sum to exactly k. Stones placed later do not count for k, and no stone is ever moved or removed.

The score is m, the largest number placed. The largest possible score is a(n) of [OEIS A337663](https://oeis.org/A337663) (the puzzle of Thomas Ladouceur and Jeremy Rebenstock, shown in the Numberphile video "Stones on an Infinite Chessboard"). The OEIS entry gives a(1), ..., a(6) = 1, 16, 28, 38, 49, 60, and only lower and upper bounds for larger n.

This benchmark fixes **n = 10**. The exact value of a(10) is unknown.

## Baseline

- **Source:** Al Zimmermann's Programming Contests, [Stepping Stones Final Report](https://azspcs.com/Contest/SteppingStones/FinalReport). The contest (n = 7 to 31, ended 5 Nov 2022) finished with 99 for n = 10 (Rafaël Bocquet, 17 Aug 2022). The report's list of improvements submitted after the contest gives, for n = 10, **100** by **Mark Beyleveld**, dated 9 Sep 2026 12:18.
- **Value:** a play from 10 ones that places the stones 2, 3, ..., **100**.
- **OEIS:** A337663 (revision #391 of 27 Oct 2026) still lists the contest value 99 for n = 10.
- **Not proven optimal.**

## Target

Any legal play from 10 ones that places stone **101** or further.

## Upper bound

The bound used here is the one with a full written proof: a(n) <= (1083392 n + 2048)/1519 (Robert Gerbicz, 26 Apr 2021, in the comments of the OEIS entry), so a(10) <= 7133. Every stone above 1 has a neighbour of at most half its value, so within 11 steps one reaches a 1 or a stone of at most k/2048, and each such stone has only 23 × 23 cells within 11 steps.

The OEIS entry also lists two smaller bounds that rest on short notes and are not used for the benchmark: a(n) <= 183n (Darroch and Gerbicz), which would give 1830, and a(n) < 86n + 32 (Jonathan F. Waldmann, 17 Aug 2022, [attached note](https://oeis.org/A337663/a337663_3.txt)), an informal counting argument that would give 891.

## What is pinned, and why only a hash

The report prints the 100-stone board, but the contest site states no licence for submitted solutions. The board is therefore **not copied here**. Instead:

- [`data/baseline.json`](data/baseline.json) records the value 100, its holder and date as printed, where the board is printed, and a SHA-256 of the play. The hash does not depend on how the board is translated, rotated or reflected, or on the order in which the ones are listed.
- [`data/example_m59.json`](data/example_m59.json) is a legal play from 10 ones that reaches **59**. It was found by a small randomized search written for this folder. It is far from the record; it shows the file format and gives the self-test a real play to check.
- [`data/pins.json`](data/pins.json) pins both files.

To replay the record yourself, copy the raw solution printed with the n = 10 row of the post-contest improvements into a text file. The report writes a board as comma-separated rows in parentheses, where a positive integer is a stone and a negative integer -j stands for j empty cells, for example `(-1, 72, 73, -14, 88, 43), (71, 1, ...), ...`. Save the following as `raw_to_json.py`:

```python
import json, re, sys
rows = re.findall(r"\(([^()]*)\)", open(sys.argv[1], encoding="utf-8").read())
ones, cell_of = [], {}
for r, row in enumerate(rows):
    c = 0
    for token in row.split(","):
        v = int(token)
        if v < 0:
            c -= v                      # -j stands for j empty cells
        elif v == 1:
            ones.append([r, c]); c += 1
        elif v > 1 and v not in cell_of:
            cell_of[v] = [r, c]; c += 1
        else:
            raise SystemExit(f"unexpected entry {v} in row {r}")
m = max(cell_of)
stones = [cell_of[k] for k in range(2, m + 1)]   # KeyError if a number is missing
json.dump({"n": len(ones), "ones": ones, "stones": stones}, open(sys.argv[2], "w"))
```

```bash
python3 -I raw_to_json.py record.txt record_100.json
python3 -I -O papers/stepping-stones-n10/verify.py --check-baseline record_100.json
```

The board was first read from the report on 2026-12-20 through a web-fetch tool, which is a reading of the page and not a byte-exact download. That transcription replays to 100 and is the play whose hash is pinned. On 2026-12-29 the report still listed 100 by Mark Beyleveld for n = 10, and the first four rows of its raw solution agreed with the transcription.

## Witness format

```json
{"n": 10, "ones": [[1, 9], [4, 2], ...], "stones": [[5, 9], [5, 8], ...]}
```

- `n` is the integer 10.
- `ones` lists the 10 cells of the stones marked 1, each as `[row, column]`.
- `stones` lists the cells of the stones 2, 3, ..., m in the order of play: `stones[0]` is the cell of stone 2, `stones[1]` the cell of stone 3, and so on. `metric_value` is m = `len(stones) + 1`.
- Coordinates are integers from 0 to 9999. The grid is infinite, so translate the play until every coordinate is non-negative.

The verifier replays the game on an empty board and rejects a witness unless all of the following hold:

1. The root is an object with exactly the keys `n`, `ones` and `stones`, and `n` is the integer 10 (not a boolean or a float).
2. `ones` has exactly 10 entries and `stones` has between 1 and 8000 entries. Every entry is a list of two integers from 0 to 9999; booleans, floats, strings and nested lists are rejected.
3. The 10 cells of the ones are distinct.
4. For k = 2, 3, ..., m in turn: the cell of stone k is empty (it holds no one and none of the stones 2, ..., k - 1), and the values on its eight neighbours, counting only the ones and the stones 2, ..., k - 1, sum to exactly k. Then stone k is put on the board.

The file itself must be a regular file of at most 500,000 bytes of valid UTF-8 JSON. Duplicate keys, `NaN` and `Infinity`, numbers with a fraction or an exponent, and integer literals longer than 12 characters are rejected while parsing. All arithmetic uses Python integers.

Because the stones are listed in order of play, "the sum at the moment of placing" needs no interpretation: when stone k is checked, the board holds nothing that was placed after it. Using exactly 10 ones loses nothing, since an unused one can be parked far away from the rest of the play.

## Verification

```bash
python3 -I -O papers/stepping-stones-n10/verify.py --self-test
python3 -I -O papers/stepping-stones-n10/verify.py papers/stepping-stones-n10/data/example_m59.json
python3 -I -O papers/stepping-stones-n10/verify.py --check-baseline <record_100.json>
python3 scripts/check_witness.py stepping-stones-n10 <candidate.json>
```

The self-test replays the pinned example, two plays that reach the proved optima a(2) = 16 and a(3) = 28 (found by the same search), and rejection controls: stones out of order, a stone left out, a stone on an occupied cell, a stone whose neighbours do not sum to it, plays that would be legal only with four neighbours or with neighbours two steps away, a wrong number of ones, repeated ones, out-of-range cells, booleans, floats and malformed JSON.

## Sources

- Al Zimmermann's Programming Contests, [Stepping Stones Final Report](https://azspcs.com/Contest/SteppingStones/FinalReport) and [contest page](https://azspcs.com/Contest/SteppingStones) (rules and solution format). No licence is stated.
- [OEIS A337663](https://oeis.org/A337663), read from the OEIS data repository at revision #391: definition, exact values for n <= 6, bounds, links. Attached files read: [contest results for n = 7 to 12](https://oeis.org/A337663/a337663_12.txt) and [Waldmann's note](https://oeis.org/A337663/a337663_3.txt).
