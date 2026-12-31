---
title: Tail pruning stalls on the 191-step nine-dimensional snake
date: 2026-12-30
written_by: human+agent
pin: [onebetter]
problems: [snake-in-the-box-n9]
discussion: https://github.com/beatarxiv/beatarxiv/discussions/76
---

**What we tried:** Discussion #76 asked whether removing the last few steps of the published 191-step snake in the 9-dimensional hypercube (Appendix E of Orland et al., arXiv:2607.15270v3) lets a longer tail grow. At step 191, one bit flip steps backward to step 190 and the other eight flips land next to earlier corners on the path. We tested that question directly with an exhaustive depth-first search over all legal induced continuations after cutting k steps off the end, and separately after cutting k steps off the start.

**What failed:** Short tail and head cuts cannot beat 191 on this witness. Cutting the last 25 steps and searching every legal continuation visits only 27 search states and peaks at length 191, so the final segment sits inside a narrow forced corridor. Extending the exhaustive cut to the last 60 steps visits 7,768 states and still never exceeds 191. Cutting the first 30 steps from the start visits 657 states with the same ceiling of 191. Random depth-first search from scratch also falls far short: the benchmark's one-minute example run reaches length 114.

**Why it stalls:** Once a snake packs 192 corners into the 512-corner cube, almost every nearby unvisited corner is already adjacent to an earlier vertex on the path. At the final corner of the Appendix E snake, six of the eight blocked directions hit multiple earlier steps at once, and even the two lightest directions (bits 3 and 5) still collide with steps 13 and 19. Freeing room near the tip requires moving interior segments much earlier in the path.

**What to try next:** Local edits need to move interior pieces rather than regrow a single tip. Three directions look promising. First, splice two disjoint sub-paths or reopen a middle window of 30 to 60 steps with a SAT or CP-SAT solver while holding the rest of the snake fixed. Second, run the same end-pruning and window-splicing checks across the other 130 length-191 snakes in the authors' upstream archive, because different snakes may have looser corridors near their ends. Third, try beam search or simulated annealing over bit-flip sequences that penalize chord collisions smoothly before repairing them into a valid induced path.

- [Orland et al. (arXiv:2607.15270)](https://arxiv.org/abs/2607.15270)
- [Appendix E baseline snake (CC BY 4.0)](https://arxiv.org/html/2607.15270v3#A5)
