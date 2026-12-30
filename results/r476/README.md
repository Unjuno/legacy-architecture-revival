# R476 · Individual risk caps distinguish two question strategies

[Protocol](../../research/R476.md) 26b3d64 · [Retry host](retry/meta.json)
822cce3 · [V](retry/V.json) · [Lookahead](retry/lookahead.json)
· [Audit](retry/summary.json) e0e9098

**Lookahead PASS, V FAIL.** With 96 individual constraints the
lookahead table meets both design laws for every target's wrong
rate and the uniform average correct floor. Rates are percentages
of attempts. The correct floor is not guaranteed per target.

|Tree and law|Correct|Wrong|Held|Worst target wrong|
|---|---:|---:|---:|---:|
|V independent 5%|42.017|0.643|57.340|0.765|
|V adjacent|50|0|50|0|
|Lookahead independent 5%|63.025|0.894|36.082|0.960|
|Lookahead adjacent|75|0|25|0|
|Lookahead independent 10% stress|38.742|2.726|58.532|2.930|

Among **installed** lookahead rules, 1.398% are wrong at independent
5%. This is a different denominator. At 10% every target breaches
the attempt cap. Individual design caps tolerate changes in the
target prior for wrong installations, not arbitrary noise changes.

Using the [R475 proof](../r475/README.md), even randomized V
decoders cannot exceed 58.115% minimum mean correct under both
laws and individual caps. Rounding down fractional actions explains
why the measured V is much lower. Lookahead has an upper bound of
63.400%, within 0.376 pp of the deterministic result.

## Simpler deployment

The lookahead table is exactly a dictionary of the 48 clean
transcripts. All 464 other binary histories hold. Correct adoption
under independent reversal probability p therefore equals (1−p)
to the ninth power. The last tie is unaffected. This equivalence
was checked after optimization. For these fixed questions one
can build the dictionary directly. No optimizer or external model
is needed to interpret it. The [runtime](../../experiments/faustus_minimal/priority_policy.py)
packs 511 questions and 512 actions in 1023 bytes, excluding Python
objects, order vocabulary and binding. It returns a descriptor for
R471 bind or None. A callback must still supply acquisition answers.

## Replay

Same archives, machine and dependencies as R475. The first attempt
b711c91 stopped before solving because a Kronecker product produced
2304 rows instead of 48. [Original metadata](meta.json) retained.
Corrected the row alignment and reran in a fresh directory.
One preparation plus solve and table formation took 220+1457 ms
for V and 230+1344 ms for lookahead. No runtime speed or RAM claim.

```sh
OPENBLAS_NUM_THREADS=1 python scripts/r475.py /tmp/new476 individual
python scripts/report_r475.py /tmp/new476
python -S scripts/check_r476.py /tmp/new476/lookahead.json
```

All 512 paths and 1536 final reply cases passed in the standard
library runtime, including malformed-action controls. This is a
synthetic exploratory result conditional on R473 laws. Next test
whether an installed-rule risk cap can coexist with useful coverage
without increasing the ten-query budget. No R75 data or H2 claim.
