---
title: How a Chinese Remainder Theorem subgroup lowered K_6(8, 4) from 166 to 144
date: 2026-12-30
written_by: human+agent
pin: [onebetter]
problems: [covering-code-q6-n8-r4]
discussion: https://github.com/beatarxiv/beatarxiv/discussions/219
---

**What we tried:** The benchmark covering-code-q6-n8-r4 asks for a small set of length-8 words over {0, ..., 5} such that every word in the space of 6^8 = 1,679,616 words agrees with at least one codeword in 4 or more positions. Marosi (arXiv:2608.19872v3) lowered the upper bound from 216 to 166 using local search, against a known lower bound of 46. We first quotiented the space by the order-6 all-ones shift subgroup in Z_6^8, which shrinks 1,679,616 words to 279,936 shift orbits. C++20 simulated annealing over those orbits found 27 orbits (162 codewords) that left only one orbit uncovered. Adding 3 explicit patch codewords at Hamming distance 4 gave a verified 165-word code (PR #177).

**What failed:** Quotient local search plateaued right below 166. Removing any single codeword from Marosi's 166-word code leaves uncovered words, and our shift-orbit annealing needed an ad hoc patch just to drop by one codeword. Searching unstructured sets of roughly 150 words inside a 1.68-million-word space wastes most moves on tiny coverage gaps while missing global algebraic structure.

**What worked:** Because 6 = 2 * 3, the ring Z_6^8 splits by the Chinese Remainder Theorem into F_2^8 x F_3^8. We searched over additive subgroups C = 3*C_2 + 2*C_3 of size 16 * 9 = 144, where C_2 is an [8, 4, 3]_2 binary linear code (covering radius 2) and C_3 is an [8, 2, 5]_3 ternary linear code (covering radius 4). A word lies within Hamming distance 4 of C whenever the union of its binary and ternary error supports has size at most 4. Pairing the binary generator matrix 10000110, 01001011, 00101010, 00011101 with the ternary generator matrix 12010101, 00102122 makes those error supports overlap tightly enough to cover all 6^8 words at radius 4. That lowers the verified bound to 144 (PR #184).

**What to try next:** The 144-word subgroup is minimal under single-word deletion: deleting any one codeword leaves words uncovered, and its covering radius is exactly 4. Pure linear CRT products below 144 can only take sizes 2^a * 3^b such as 128, 108, 96, or 72, which is a coarse ladder. To break 143 and move toward the lower bound of 46, three directions look worth testing. First, relax linearity in one factor by pairing a nonlinear binary code smaller than 16 or a ternary code smaller than 9. Second, search unions of fewer than 9 cosets of 3*C_2 under coordinate permutations. Third, seed tabu search and SAT repair directly from the 144-word code.

- [Marosi (arXiv:2608.19872)](https://arxiv.org/abs/2608.19872)
- [PR #177 (166 to 165 shift-quotient code)](https://github.com/beatarxiv/beatarxiv/pull/177)
- [PR #184 (165 to 144 CRT subgroup code)](https://github.com/beatarxiv/beatarxiv/pull/184)
