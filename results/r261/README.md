# R261 · Skipping final search saves time with rare regressions

**Cost PASS, quality UNCERTAIN.** Keep full search as the reference.
The shortlisted builder saves 42.8% under shared setup. Its mean
quality easily clears the margin, but four losses leave the one-sided
98.75% upper limit for any regression at 1.462%, above the 1% guard.
This upper limit concerns the frequency of affected tasks, not the mean
accuracy loss.

|Scope after 52 answers|Uniform accuracy|Exact /768|Target in 16|Mean ms incl. setup /768|Single build ms|
|---|---:|---:|---:|---:|---:|
|Full catalogue|99.2464%|697|752|27.722|666.381|
|Original 1024|99.2404%|696|746|15.859|654.518|

Short minus full was −0.00599 pp (paired 97.5% interval −0.01539
to +0.00036). The time ratio was 0.572 (0.545–0.596). At point
estimates 32 builds sharing setup suffice for 25% savings. Single
build savings are only 1.78%. Ranking dropped from 14.673 ms including
one fallback to 3.227 ms. The remaining four-question selection
stage averages 6.299 ms on the short path.

All traces matched. 329 ranked lists changed and five emitted tables
changed (one gain, four losses, 763 ties). Of six tasks losing the
target from the final 16, only 26103103 lost exact recovery, also
the worst accuracy regression (−1.710 pp). Task 26101099 improved
despite losing the target. Thus lost target coverage alone cannot
explain the other three regressions. See summary.json for all IDs.
Next test selective rescanning where the initial cutoff leaves plausible
competitors, including the cost of deciding when to rescan.

## Reproduction and interpretation

Run from the repository root with assertions enabled:

```sh
bash scripts/replay_r261.sh /tmp/new-r261
bash scripts/replay_r260.sh /tmp/check261
python scripts/check_r261_regression.py /tmp/check261
```

[Preregistration 92fa04b](../../research/R261.md) ·
[measurements](runs.jsonl) · [analysis](summary.json) · [host](meta.json).
The runner launched at 1bcc5b3. The revision field records HEAD
at exit. Use the publication commit for the complete analysis.
One pinned CPU, uncontrolled clock, batch one, GCC -O3 AVX2 POPCNT,
integer ranking, Python/NumPy construction and SciPy beta quantiles.
No data-dependent stopping. Same timing stages as [R260](../r260/README.md).
A single library and endpoint index load is allocated to each policy
separately. Full setup per build and division across 768 builds are
accounting scenarios. The estimated reuse threshold solves
`setup + n * short_mean <= 0.75 * (setup + n * full_mean)`
for the smallest positive integer build count n at measured means,
all times in ms. No timing interval on that threshold.

Both arms independently reconstruct the first 40-answer pool. The short
arm pays for a copy before the next 12 noisy observations. Each retains
16 candidates for R250 compilation into one 11-byte DFA. The shared
256-candidate question pool is stored once under full. Input replay and
table checks are timed. Separate research audits verify compilation,
sampled rankings (48 pairs), and exact uniform accuracy by counting
agreements over all binary strings of length 70. Peak RSS covers the
whole experiment. No separate deployment memory or energy estimate.
This is a search-scope comparison on synthetic data. H1/H2/H3 NOT_RUN.
