# Topswops with 41 cards: a game longer than 1694 moves

## Problem

A **deck** holds the cards 1, 2, ..., n, each once, in some order from top to bottom. A **move** looks at the top card: if it is k > 1, the order of the top k cards is reversed, so the card that was in position k comes to the top and the old top card goes to position k; the cards below position k stay where they are. The game **stops** as soon as card 1 is on top. The **length** of the game is the number of moves made.

For example, with 4 cards the deck 3, 1, 4, 2 (top card first) plays

```
3 1 4 2  ->  4 1 3 2  ->  2 3 1 4  ->  3 2 1 4  ->  1 2 3 4
```

which is 4 moves. A deck that starts with card 1 on top has length 0.

The game is called **topswops**; the contest page cited below credits it to John Conway (1973). The largest length over all n! starting orders is a(n) of [OEIS A000375](https://oeis.org/A000375): 0, 1, 2, 4, 7, 10, 16, 22, 30, 38, ... The entry lists exact values up to a(21) = 282 only. Every game ends, because the upper bound below limits its length.

This benchmark fixes **n = 41**. The exact value of a(41) is unknown.

## Baseline

- **Source:** Al Zimmermann's Programming Contests, [Topswops Final Report](https://azspcs.com/Contest/Cards/FinalReport). The contest used the 25 prime deck sizes below 100 and ended on 12 Feb 2011; its best deck for n = 41 took 1677 moves (Tomas Rokicki, 12 Feb 2011 06:42). The report's list of the best improvements received after the contest gives, for n = 41, **1694** by **Taiga Kubota**, dated 20 Dec 2026 09:28.
- **Value:** a deck of 41 cards whose game lasts **1694** moves. The [contest page](https://azspcs.com/Contest/Cards) scores a deck by "the number of reversals" it requires, which is the length defined above.
- **Why this value and not 1677:** 1694 is the best value in the report today. A baseline of 1677 with 1694 as a later record would need the 1694 deck in this repository, and the report gives no licence for it (see below).
- **Not proven optimal.**

## Target

Any starting order of the 41 cards whose game lasts **1695 moves or more**.

## Upper bound

a(n) <= F(n + 1) - 1, where F is the Fibonacci sequence with F(1) = F(2) = 1. Kimura, Takahashi, Araki and Amano ([arXiv:2103.08346](https://arxiv.org/abs/2103.08346), introduction) call this the best known upper bound and attribute it to Knuth, *The Art of Computer Programming*, Volume 4, Fascicle 2, problems 107 to 109. For n = 41 it gives a(41) <= F(42) - 1 = **267,914,295**.

The bound is quoted from that paper; Knuth's text was not opened and the bound was not re-derived. With F(1) = F(2) = 1 it equals the proved values 0, 1, 2, 4, 7 for n = 1, ..., 5, which fixes the indexing; the self-test checks this. The same paper gives the best known general lower bound as quadratic in n (Morales and Sudborough, 2010). So the gap between 1694 and the proved upper bound is very wide.

Wikipedia's Topswops article credits the proof of the Fibonacci bound to Murray S. Klamkin, and OEIS A000375 lists D. Berman, M. S. Klamkin and D. E. Knuth, Problem 76-17, SIAM Review 19 (1977) 739-741. Neither was opened here.

## What is pinned, and why only a hash

The report prints the 1694-move deck, but the contest site states no licence for submitted solutions. The deck is therefore **not copied here**. Instead:

- [`data/baseline.json`](data/baseline.json) records the value 1694, its holder and date as printed, where the deck is printed, and a SHA-256 of the deck.
- [`data/example_737.json`](data/example_737.json) is a deck of 41 cards whose game lasts **737** moves. It was found by a small search written for this folder: a beam search that builds a game backwards from its last position. It is far from the record; it shows the file format and gives the self-test a real deck to play.
- [`data/pins.json`](data/pins.json) pins both files.

To replay the record yourself, copy the 41 comma-separated numbers printed with the n = 41 row of the post-contest improvements into a text file. Save the following as `raw_to_json.py`:

```python
import json, re, sys
cards = [int(t) for t in re.findall(r"[0-9]+", open(sys.argv[1], encoding="utf-8").read())]
json.dump({"n": len(cards), "deck": cards}, open(sys.argv[2], "w"))
```

```bash
python3 -I raw_to_json.py record.txt record_1694.json
python3 -I -O papers/topswops-n41/verify.py --check-baseline record_1694.json
```

The pinned hash is the SHA-256 of the 41 card numbers written in decimal, top card first, separated by single commas, with no spaces and no line end.

The deck was first read from the report on 2026-12-20 through a web-fetch tool, which is a reading of the page and not a byte-exact download. That reading replays to 1694 moves and is the deck whose hash is pinned. On 2026-12-29 the report still listed 1694 by Taiga Kubota for n = 41, and all 41 cards of the printed deck agreed with the first reading.

## Witness format

```json
{"n": 41, "deck": [3, 39, 4, 28, 30, 11, 37, 20, 25, 14, 1, ...]}
```

- `n` is the integer 41.
- `deck` lists the 41 cards from top to bottom: `deck[0]` is the top card.
- `metric_value` is the length of the game that starts from this deck.

The verifier accepts a witness exactly when all of the following hold:

1. The file is a regular file of at most 10,000 bytes holding valid UTF-8 JSON. Duplicate keys and the constants `NaN` and `Infinity` are errors.
2. The root is an object with exactly the keys `n` and `deck`, and `n` is the integer 41 (not a boolean, a float or a string).
3. `deck` is a list of exactly 41 entries. Every entry is an integer from 1 to 41; booleans, floats such as `3.0`, strings, `null` and nested lists are rejected.
4. No card appears twice. With 41 entries from 1 to 41 this means every card appears exactly once.
5. The game is played: while the top card is k > 1, the top k cards are reversed and one move is counted. It must stop within 1,000,000 moves.

The limit in step 5 is a resource cap. Every game ends, and 1,000,000 is about 590 times the best known length, but the cap is not a theorem: a deck that needed more moves would be rejected.

## Verification

```bash
python3 -I -O papers/topswops-n41/verify.py --self-test
python3 -I -O papers/topswops-n41/verify.py papers/topswops-n41/data/example_737.json
python3 -I -O papers/topswops-n41/verify.py --check-baseline <record_1694.json>
python3 scripts/check_witness.py topswops-n41 <candidate.json>
```

The self-test checks the rule on games short enough to follow by hand, then plays every deck of 1 to 8 cards and compares the longest games with the proved values 0, 1, 2, 4, 7, 10, 16, 22. A mistake in the rule, such as reversing k - 1 cards or counting positions instead of moves, would change these numbers. It then plays the pinned example and rejects a list of broken inputs: a repeated card, cards numbered from 0, cards out of range, a boolean in place of card 1, floats, strings, decks of 40 or 42 cards with either value of `n`, wrong types for `n` and `deck`, missing or extra keys, and malformed JSON.

`--require-improvement` compares with the baseline 1694. `--check-baseline` also requires the deck to be the published one, matched by its hash.

## What this does not claim

- A verified deck proves a lower bound on a(41). It is not a proof that the deck is best, and it is not peer review.
- Holder and date are as printed in the contest report, last read on 2026-12-29. The report keeps accepting improvements; another deck size was improved on 28 Dec 2026. Read it again before calling 1695 new.

## Sources

- Al Zimmermann's Programming Contests, [Topswops Final Report](https://azspcs.com/Contest/Cards/FinalReport) and [contest page](https://azspcs.com/Contest/Cards) (rules, scoring and solution format). No licence is stated.
- [OEIS A000375](https://oeis.org/A000375), read from the OEIS data repository at revision #98 (29 Nov 2026): definition, exact values for n <= 21, references.
- K. Kimura, A. Takahashi, T. Araki and K. Amano, *Maximum Number of Steps of Topswops on 18 and 19 Cards*, [arXiv:2103.08346](https://arxiv.org/abs/2103.08346): the quoted upper and lower bounds.
- L. Morales and H. Sudborough, *A quadratic lower bound for Topswops*, Theoretical Computer Science 411 (2010) 3965-3970, [doi:10.1016/j.tcs.2010.08.011](https://doi.org/10.1016/j.tcs.2010.08.011). Listed in the OEIS entry; not opened here.
