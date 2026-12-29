# R533 · Two-answer precision check

**PASS for the information limitation.** The optimal two-reply mean was 98.9381% (95% interval 98.9135–98.9626%). Even the upper endpoint is below 99%. All 512 independent histogram checks and aggregate checks passed. The run started with driver commit 6c2bcf8d and recorded HEAD 226e6979 at completion after audit-only additions.

This rules out an average loss of at most one point against a perfect fully informed oracle under the panel prior. It does not establish a gap to an empirical teacher or generalize to additional information. Next test a third reply and separate the value of seeing the candidate group from that of choosing a better question.

[Plan](../../research/R533.md) 14055188 · [driver](../../scripts/r533.py)
6c2bcf8d · [counts](runs.jsonl) · [summary and host](report.json)

R532's primary decision remains UNCERTAIN. This separate study
targets the same equal-weight panel mean with independent sampling.
Each draw selects a graph uniformly with replacement and then
64 distinct bytes uniformly. Exact integration over compatible
hidden orders and optimization over both questions use the R532
oracle. Conditional vote counts are integers. Raw correct arrays
follow draw order within each graph, streams 53301 through 53304
concatenated. Divide each count by its graph's number of compatible
orders n and weight each draw equally. The 262144 groups are
independent draws under the simulation assumption. There are still
only 512 distinct observed graphs.

The [Maurer and Pontil paper](https://arxiv.org/pdf/0907.3740)
(arXiv:0907.3740v1, full text Theorem 4 checked) bounds the
upper deviation of the expectation from the sample mean for IID
scores in [0,1]. Applying it to the score and its complement
with tail probability 0.025 each gives the registered two-sided
95% interval by union bound. Variance uses the unbiased sample
denominator. The interval concerns group and graph sampling under
this prior, excluding uncertainty about the prior itself.

## Replay

    OPENBLAS_NUM_THREADS=1 python scripts/r533.py /tmp/new533
    OPENBLAS_NUM_THREADS=1 python scripts/check_r533.py

R532 environment. CPU, clock and wall seconds in report. Integer
vote counts, chunks of up to 32 groups, binary64 summaries.
The second command checks the archived counts. It rebuilds all
stream assignments, enumerates permutations for each graph's first
draw, and evaluates all 28 by 28 ordered question pairs using
four-leaf vote histograms. It maximizes the second question
separately in each first-answer branch. Constant questions add
no information. Remaining draws receive range and aggregate checks.
