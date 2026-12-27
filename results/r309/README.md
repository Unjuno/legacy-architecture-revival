# R309 · Local repair improves predictions but usually stalls too soon

[Protocol](../../research/R309.md) · [Raw](tasks.jsonl) · [Analysis](summary.json)
· [Environment](meta.json)

Run `bash scripts/replay_r309.sh /tmp/fresh-r309` with R300,
R307 and R308 artifacts. Synthetic conditional replay, three blocks
of 128 tasks, same adaptive 48 observations per arm, single pinned
CPU, clock uncontrolled, NumPy integer scoring, batch one task.
No training or deployment timings. G starts from archived R181
greedy edges. B samples legal slots with equal scores and the same
grammar. Both refit masks with ties rejecting, unlike R308 F which
used generated bits for ties. Each round evaluates incumbent index
zero and 40 substitutions. Equal losses retain the incumbent.
Offline generation costs differ. No generator runs during repair.

|Start|Mean edits|Before %|After %|Equivalent before → after|
|---|---:|---:|---:|---:|
|G|4.875|71.60|77.52|0 → 28|
|B|5.552|71.99|76.84|0 → 13|

**H06 local UNCERTAIN.** G gained 5.93 points (218 tasks improved,
59 tied, 107 worsened). All three paired 99% intervals include
the five-point threshold. **H10 local FAIL.** Repaired G led
repaired B by 0.68 points. Block interval upper bounds were
4.35, 3.11 and 4.36 points. A smaller benefit remains possible.
R308 bank selection reached 97.73% on these transcripts under
different construction budgets. H1–3 NOT_RUN.

## Why eight rounds did not suffice

For a five-state minimal target every equivalent five-state system
must be isomorphic. Fixing the start leaves 24 permutations. For
each permutation count mismatched entries in the ten-slot transition
array. The smallest count is necessary because each substitution
changes one slot, and sufficient with free mask replacement and
unrestricted intermediate tables. This diagnostic uses gold only
after search. Observed mask fitting can still prevent recovery.

G's mean distance fell from 5.844 with fixed IDs to 4.875 after
alignment. All 384 G tasks admit a path of at most seven edits.
Yet 334 accepted fewer changes than even the minimum required.
Of 358 strict first improvements only 134 reduced aligned distance.
A productive edit appeared among the four lowest-loss alternatives
on 290 tasks versus 291 for B (ties by slot and target). This
motivates testing a width-four frontier with plateau traversal
against matched restart budgets. It does not establish that a
productive sequence can be identified without gold.

Independent scalar replay verified 6144 rounds, 31488 aligned
distances, 1536 product comparisons and 196608 held-out predictions.
Results are conditional on reused transcripts and fits.
