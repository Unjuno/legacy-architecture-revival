# R349 · Better retrieval did not improve the selected language

**Keep late calibration for this fixed transcript.** Both frequency
counts and MLP weights improved target inclusion by 1.367 percentage
points. Each lost one exact recovery. Neither justified a second scan.

[Protocol](../../research/R349.md) · [Host and weights](meta.json) ·
[Banks and outputs](tasks.jsonl.gz) · [Intervals](summary.json) ·
[Post hoc changed cases](diagnosis.json)

Run `bash scripts/replay_r349.sh /tmp/new-r349` from the repository
root on Linux AVX2/POPCNT with GCC/G++, Python, NumPy, SciPy,
scikit-learn and R348 archives and prerequisites. Collection revision
56467ed. Seeds 34901–3, 512 fresh synthetic five-state machines each.
R348 H noise flips answers independently with probability .01 for
lengths 0–6 and .09 for lengths 7–8. R348 H calibration tables are
frozen by block. No refitting or external inference.

D supplies all 48 answers, asking twelve sequential questions after
the initial 36. L retains its unweighted 1024-machine shortlist.
E uses the same first 36 answers to rerun retrieval with calibrated
integer costs. C uses smoothed counts, M uses the small MLP's table.
Both L and E minimize the same weighted error on all 48 answers.
Ties use unweighted prefix errors, then canonical transitions and
mask. No additional replies. Only an 11-byte table reaches deployment.

Route | Target included | Exact by seed | Exact total | Word % | Charged ms
---|---:|---|---:|---:|---:
D | 1486 | 436 / 427 / 417 | 1280 | 97.619 | 5.404
LC | 1486 | 437 / 434 / 426 | 1297 | 97.859 | 5.745
EC | 1507 | 437 / 434 / 425 | 1296 | 97.853 | 21.697
LM | 1486 | 435 / 435 / 426 | 1296 | 97.823 | 6.593
EM | 1507 | 435 / 435 / 425 | 1295 | 97.816 | 22.928

## Decisions

H06 inclusion **PASS** for both calibrations. Each gained 23 and
lost two (99% interval +0.586 to +2.279 points). H06 exact **FAIL**
for both. Zero gains, one loss, 1535 unchanged (−0.065 points,
interval −0.260 to 0). This misses the +0.5 point improvement
threshold. With only one discordant task these data cannot establish
a general disadvantage. Counts versus MLP and LC versus D are
descriptive. No H1–3 or real semantic transfer claim.

Post hoc, for each method 22 of 23 newly included targets scored
strictly worse than another candidate and one tied at the minimum.
In the sole lost recovery, 349030172, the target remained present
but eight candidates scored better. The new winner had been absent
from the original bank. More candidates can admit strong distractors
when observed labels are noisy.

H09 local **FAIL**. EC/LC mean cost ratio 3.776 (99% interval
3.703–3.854). Each route pays for the original D supplier, setup
and applicable historical calibration per 512 tasks, acquisition,
selection, checks and 128 length-70 predictions. E also pays for
a second scan. This isolates membership with a fixed transcript.
It does not measure replacing the supplier itself. Pinned Xeon core,
unmanaged clock, GCC -O3 AVX2, integer scoring, Python scalar
execution, batch one, one shuffled run per task. Raw ns. Exclude
imports, compilation, fixtures, storage and audit. No energy or RSS.

## Checks and next decision

An independent R177 scalar enumeration matched 48 ordered shortlists
of 1024 entries each. Replay checked 1536 question policies, 7680
language products and 983040 predictions. Extracting the R348 supplier
also reproduced 48 archived banks, traces and models.

R345, R346 and R349 show that coverage alone is an inadequate
surrogate for exact recovery. Next compare a single reliability-aware
supplier with late scoring, changing the follow-up questions and
avoiding duplicate scans. Include smoothed counts as the deployment
control and measure whether any gains justify the added complexity.
