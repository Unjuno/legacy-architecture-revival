# R486 · A concentrated pair law defeats the selected extension

[Protocol](../../research/R486.md) 347a78e2 · [Audit and assignment certificate](summary.json)
6b05b5d9 · [Packed policy](policy.bin) · [Runtime](../../experiments/faustus_minimal/priority_policy.py)

**Stress FAIL.** Fresh uniform signed coordinate choice equalizes
all 48 physical targets at the R485 l1m1 uniform means, provided
noise is independent of the chosen frame. Each target therefore
passes all three primary gates after balancing. But at the same
5% marginal flip probability, concentrating the paired errors gives
72.5% correct per attempt and **4.396% wrong among installations**.
This law maximizes violation of the 1% cap for this policy. The
result does not exclude other eleven-question designs.

## Witness

With probability 29/40 use clean answers. Otherwise choose a
uniform slot i and reverse i and permutation[i]. Use zero-based
permutation [10,9,7,5,1,3,8,2,6,4,0]. Every slot appears twice in
the eleven oriented pairs. All clean targets succeed. Of 1920
equal-weight cells, 1392 are correct, 64 wrong and 464 held.

As in R482, scale unordered pair probabilities conditional on a
pair by 11/2 in a symmetric zero-diagonal matrix. Its row and
column sums are one. Hence a linear optimum is attained by a
permutation with no fixed points. For each pair the cost is
99 times wrong count minus correct count over the 48 orders.
Subset dynamic programming maximizes the assignment sum. The
integer row and column prices u,v in summary.json dominate each
permitted edge cost and sum to the attained score, proving the
maximum. The constant clean contribution is subtracted separately.

## Use and replay

```sh
python -S scripts/r486.py /tmp/new486
```

From repo root with R485 results. Same CPython environment. Every
frame permutes the target vocabulary. All 48 frames × 1024 strict
paths × three guard responses passed translation and inverse-output
checks. Invalid Boolean replies held. Repeated output matched byte
for byte. No sampling uncertainty. The payload is 2047 bytes,
excluding interpreter and vocabulary. For a trusted local payload
use acquire_balanced(policy, ask, rng, depth=10) with a fresh draw
each acquisition. The callback still supplies answers. Only the
resulting order can run independently of it. The next question is
whether an optimally chosen final comparison can control all pair
laws while preserving independent coverage. No language data or
teacher runtime claim.
