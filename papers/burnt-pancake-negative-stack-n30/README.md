# Thirty burnt pancakes, all negative

Minimize signed prefix reversals from (-1,-2,…,-n) to (1,2,…,n). A move reverses the first k positions and negates all signs in that prefix; this is not the diameter over all stacks.

- **Baseline:** 47 flips, independently reconstructed from published constructions.
- **Best verified:** 46 flips (`submissions/queelius_2026_burnt_pancake_n30_46.json`), improving the bound recorded on BeatArXiv from 47 to 46.
- **Opposite bound:** 46, signed pancake lower bound in Jäger–Oijid Corollary 2 (attained).

The pinned baseline sequence replays the published lift of the 45-flip 29-pancake construction. On 26 December 2026, a C++20 Nested Monte Carlo Search restricted to optimal $\Delta(3v) = +4$ flips under Cibulka's potential (Jäger–Oijid Lemma 5) found a verified 46-flip sequence matching the proven lower bound of 46 flips.

## Witness and verification

JSON object with flips, an array of positive integer prefix lengths 1…30; each flip also negates the reversed prefix.

The normalized baseline SHA-256 is `9d58610671d8e3cee47ff981bcf8cc07d5be0a79ed979e3d01b90780a1179431`.

```sh
python3 -I -O papers/burnt-pancake-negative-stack-n30/verify.py --self-test
python3 scripts/check_witness.py burnt-pancake-negative-stack-n30 papers/burnt-pancake-negative-stack-n30/submissions/queelius_2026_burnt_pancake_n30_46.json
```

The witness verifier checks that the sequence sorts `(-1,…,-30)` to `(1,…,30)` in 46 flips; the matching lower bound of 46 flips is the published result in Cibulka (2011) and Jäger–Oijid Corollary 2.

## Sources

- [Jäger and Oijid, Corollary 2](https://arxiv.org/abs/2601.09447v2)
- [Jäger and Oijid v1, §3.2 Lemma 7 case S5](https://arxiv.org/html/2601.09447v1)
- [Cohen and Blum, Theorem 7 case (a)](https://doi.org/10.1016/0166-218X(94)00009-3)
- [Bouzy 2016, Table 1](https://helios2.mi.parisdescartes.fr/~bouzy/publications/bouzy-burntpancakes-socs2016-2pages.pdf#page=2)
