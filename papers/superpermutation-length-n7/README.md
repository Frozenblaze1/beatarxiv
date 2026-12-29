# A seven-symbol superpermutation shorter than 5,905

## Problem

Fix an alphabet of n symbols. A **permutation** of the alphabet is a word of n letters that uses every symbol exactly once. A **superpermutation** on n symbols is a finite word over the alphabet in which every one of the n! permutations occurs as a block of n consecutive letters. The word is linear: a block never wraps from the end of the word back to its start. The **length** of a word is its number of letters.

For example, with the symbols 0, 1, 2 the word `012010210` has 9 letters, and its blocks of 3 consecutive letters are 012, 120, 201, 010, 102, 021, 210: all six permutations, plus the block 010, which is not one. No shorter word does this for 3 symbols.

This benchmark fixes **n = 7**, with the symbols 0, 1, ..., 6 and 7! = 5,040 permutations. The task is to make the word as short as possible. The length of a shortest superpermutation on 7 symbols is not known: it lies between 5,900 and 5,905.

## Baseline

- **Source:** M. Engen and V. Vatter, *Containing all permutations*, [arXiv:1810.08252v4](https://arxiv.org/abs/1810.08252v4), Section 2. Proposition 2.2 (from Ashlock and Tillotson, 1993): if there is a superpermutation on n - 1 symbols of length m, then there is one on n symbols of length n! + m. Starting from the one-letter word this gives length 1! + 2! + ... + n!.
- **Value:** **5,913** = 1 + 2 + 6 + 24 + 120 + 720 + 5,040 for n = 7. The paper notes that this was once conjectured to be the shortest possible length.
- **Witness:** [`data/baseline.json`](data/baseline.json). It was built for this folder from the construction (see below), not copied from anywhere. The SHA-256 of its 5,913 letters equals the hash that the [Superpermutation Almanac](https://superpermutations.com/n/7) lists for its word W-0006 (Ashlock and Tillotson, 1993).

The baseline is the same proposition that the n = 8 benchmark of this family uses, so the two share one source. It is not the best value in that paper: the same section reports words of 5,908 letters (Egan's construction, Theorem 2.3), 5,907 (Coanda, February 2019) and 5,906 (Egan and Houston).

### The recursive construction

Start from the word `0`. To add the symbol k to a superpermutation on 0, ..., k - 1:

1. list the permutations of 0, ..., k - 1 in the order in which they first occur in the current word;
2. replace each permutation p by the block p k p (for instance 01 becomes 01201);
3. write the blocks one after another, each overlapping the text so far by as many letters as possible.

This gives `0`, `010`, `012010210`, then words of 33, 153, 873 and 5,913 letters. `verify.py --self-test` rebuilds the 5,913-letter word this way and compares it with the pinned file.

## Current record

**5,905** letters. Andrei Teodorescu announced the first words of this length on 17 Aug 2026 in the [Superpermutators group](https://groups.google.com/g/superpermutators/c/D5sKkV2jBuc); the Almanac lists one of them as [W-0021](https://superpermutations.com/w/W-0021). On 29 Dec 2026 the Almanac listed eleven further words of 5,905 letters, submitted between 5 and 28 Dec 2026, and none shorter.

Upper bounds over time, as listed by the Almanac:

| Length | Found by | Date | Almanac word |
| ---: | --- | --- | --- |
| 5,913 | Daniel A. Ashlock and Jenett Tillotson | 1993 | W-0006 |
| 5,912 | Robin Houston | 22 Aug 2014 | W-0009 |
| 5,908 | Greg Egan | 19 Oct 2018 | W-0010 |
| 5,907 | Bogdan Coanda | 1 Feb 2019 | W-0013 |
| 5,906 | Robin Houston and Greg Egan | 2 Mar 2019 | W-0014 |
| 5,905 | Andrei Teodorescu | 17 Aug 2026 | W-0021 |

### The word that is replayed here

[`submissions/halfar_tie_5905.json`](submissions/halfar_tie_5905.json) is a 5,905-letter superpermutation, but it is **not Teodorescu's own word**. The Almanac's text download of W-0021 refused automated access, and the superpermutators corpus on GitHub, which holds the 5,906-letter words, is under AGPL-3.0, a licence this repository cannot absorb. The word used here is a different word of the same length:

- **Origin:** Jakub Halfar, [jhalfar/superpermutations](https://github.com/jhalfar/superpermutations), file `ties/7/7-5905-014.txt` at commit `507371d10375cd0906c3b0c0033f22a81136dd7b`, **Apache-2.0**. That repository lists 98 different words of 5,905 letters known on 9 Oct 2026: 12 by Teodorescu, 1 by Theo H. and 85 first published there. This is one of the 85 (class `7-5905-014`).
- **Changes made here:** the symbols 1, ..., 7 of the upstream file were renamed to 0, ..., 6 (each digit lowered by one) and the word was wrapped in a JSON object. Nothing else was changed.
- **Hashes:** the upstream file has SHA-256 `a6a2523f0ab5d71e8e285977de985d60f70ce6452a46ca8bc074405b6bc8c27a`; its 5,905 letters without the line end have SHA-256 `772c5c389e76b841785a420e2fdefdd8cdf2aaec3d77b83657535c749f922e13`, the value in the upstream table `ties/classes.tsv`. The self-test renames the symbols back and checks this hash.
- **Licence and notice:** the upstream file is distributed under the Apache License, Version 2.0 ([upstream LICENSE](https://github.com/jhalfar/superpermutations/blob/507371d10375cd0906c3b0c0033f22a81136dd7b/LICENSE)); the repository root `LICENSE` is a copy of that licence. `submissions/halfar_tie_5905.json` is a modified copy (see "Changes made here"). The upstream `NOTICE` at that commit says of these words: "ties/ lists words of other people (Teodorescu, Pantone, rumstd, Theo H.) by their SHA-256 only; the 85 words of 5,905 letters stored there are new and were made from Teodorescu's words by replacing the first or the last chain of their kernel." It ends: "By Jakub Halfar, with Claude (Opus 5.5) in Claude Code. Jakub Halfar chose the problem and directed the work; Claude designed and ran the searches and wrote the code and the text."

The literature record credits the value 5,905 to Teodorescu, who found it first, and names Halfar's word as the artifact.

## Target

Any word of **5,904 or fewer** letters over 7 symbols that contains all 5,040 permutations.

## Lower bound

Every superpermutation on 7 symbols has at least **5,900** letters: Jakub Halfar, announced 19 Nov 2026, [bound b/63](https://superpermutations.com/b/63) of the Almanac. It is a Lean proof whose finite searches are evaluated with `native_decide`; the Almanac marks it "native-checked". The bound is quoted here and was not rerun. The Almanac's list for n = 7 starts at 5,884 (the 2011 bound of an anonymous 4chan poster, Theorem 2.5 of the cited paper) and reaches 5,899 and then 5,900 through bounds proved in 2026.

So a word of 5,904, 5,903, 5,902, 5,901 or 5,900 letters is not ruled out, and anything shorter is ruled out only if that proof is right. It is evaluated with native_decide and was rebuilt by the Almanac (checked 11 Dec 2026), but it is not checked by the Lean kernel and is not peer reviewed. The best kernel-checked bound is 5,898 (Almanac b/43, Jakub Halfar, 10 Nov 2026); the bound proved in the cited paper is 5,884 (Theorem 2.5).

## Witness format

```json
{"word": "0123456012345061234501623450126345..."}
```

The verifier accepts a witness exactly when all of the following hold:

1. The file is a regular file of at most 65,536 bytes holding valid UTF-8 JSON. Duplicate keys and the constants `NaN` and `Infinity` are errors.
2. The root is an object with exactly one key, `word`.
3. `word` is a JSON string of at most 35,280 letters (7 × 5,040, the length of all permutations written out one after another). A list, a number, a boolean or `null` is rejected.
4. Every letter is one of the seven ASCII digits `0`, `1`, `2`, `3`, `4`, `5`, `6`. Other digits (such as `7`, or digits of other scripts), spaces and line ends are rejected.
5. Among the blocks `word[i : i + 7]` for i = 0, ..., length - 7, each of the 5,040 permutations of `0123456` occurs at least once. Blocks do not wrap around.

`metric_value` is the number of letters of `word`. Repeated permutations and blocks that are not permutations are allowed; only the length counts.

## What is pinned

[`data/pins.json`](data/pins.json) pins three files:

- `data/baseline.json`: the 5,913-letter baseline word;
- `submissions/halfar_tie_5905.json`: the 5,905-letter word described above;
- [`data/provenance.json`](data/provenance.json): where each word and each quoted number comes from, with the hashes above.

## Verification

```bash
python3 -I -O papers/superpermutation-length-n7/verify.py --self-test
python3 -I -O papers/superpermutation-length-n7/verify.py papers/superpermutation-length-n7/submissions/halfar_tie_5905.json
python3 scripts/check_witness.py superpermutation-length-n7 <candidate.json>
```

The self-test rebuilds the recursive words on 1 to 7 symbols and checks their lengths; for up to 5 symbols, where these lengths are known to be the shortest possible, it checks that dropping any one letter loses a permutation. It then checks the pinned baseline and the 5,905-letter word, and rejects a list of broken inputs: a word with one letter removed or changed, a word that is complete only if blocks wrapped around, the upstream word in its alphabet 1 to 7, digits of other scripts, a word on 6 symbols, an empty word, a word over the cap, words given as lists, numbers or booleans, extra or missing keys, and malformed JSON.

`--require-improvement` compares with the paper baseline 5,913 only. Use `scripts/check_witness.py` to compare with the live record.

## What this does not claim

- A verified word proves an upper bound on the shortest length. It is not a proof that the word is shortest, and it is not peer review.
- The lower bound and the names, dates and hashes of Almanac words were read on 29 Dec 2026 through a web-fetch tool, which returns a reading of a page and not its bytes. The Almanac accepts new words continuously, so check it again before calling a 5,904-letter word new.

## Sources

- M. Engen and V. Vatter, *Containing all permutations*, [arXiv:1810.08252v4](https://arxiv.org/abs/1810.08252v4) (28 Mar 2020), Section 2.
- [Superpermutation Almanac, n = 7](https://superpermutations.com/n/7), with [W-0021](https://superpermutations.com/w/W-0021), [bound b/63](https://superpermutations.com/b/63) and the [word list with hashes](https://superpermutations.com/api/words?n=7). Almanac data are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- A. Teodorescu, [n=7 superpermutation of length 5905](https://groups.google.com/g/superpermutators/c/D5sKkV2jBuc), Superpermutators group, 17 Aug 2026.
- J. Halfar, [jhalfar/superpermutations](https://github.com/jhalfar/superpermutations/blob/507371d10375cd0906c3b0c0033f22a81136dd7b/ties/7/7-5905-014.txt), Apache-2.0.
