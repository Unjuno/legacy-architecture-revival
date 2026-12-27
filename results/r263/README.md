# R263 · Answer-independent stopping for the final four probes

**Functional and cost PASS.** On 768 fresh synthetic five-state tasks,
the adaptive policy skipped 1,321 of 3,072 optional questions (43.0%,
3.31% of all baseline questions). All emitted tables and packed banks
matched the 52-answer R262 control. Both attained 99.5595% mean
uniform length-70 accuracy and 716 exact target recoveries. This
preserves errors as well as successes.

|Policy|Mean questions|Final probe stage ms|Build ms with setup /768|Single build ms|
|---|---:|---:|---:|---:|
|R262|52|5.129|12.353|520.431|
|Adaptive|50.280|3.462|10.569|518.647|

Time ratio 0.856 (paired 97.5% interval 0.826–0.888). Mean saving
1.720 questions (1.625–1.816). Respectively 150, 169, 246, 152 and
51 tasks skipped zero through four probes. Intermediate ranked lists
changed on 618 tasks. Each arm paid for one scalar fallback. A single
setup costs 508.741 ms, so single-build savings are only 0.34%.
Timing here compares construction on the same host. Do not multiply
ratios across cohorts or infer faster deployed inference.

The [registered proof](../../research/R263.md) uses a strict worst-case
lead, including candidates outside the question pool. A tie requires
continuing. This is sufficient for R262's 16-way compiler with fixed
5% noise. The stopping rule uses only observed errors. No model runs
at deployment. H1/H2/H3 NOT_RUN. Next compare this construction path
and the same emitted tables against a paired lightweight teacher on
fresh inputs, including serving and memory. The twofold inference
criterion is still open.

## Reproduction

```sh
python scripts/test_r263.py
bash scripts/replay_r263.sh /tmp/new-r263
```

Run with assertions enabled. Protocol 98cf7e9, runner 72f8d85.
[Raw pairs](runs.jsonl) · [summary](summary.json) · [environment](meta.json).
Full denotes R262 selective search and short adds stopping. The full
row stores the shared pool. Stage timing follows R260 and includes
decision overhead in the probe stage. One pinned CPU, uncontrolled
clock, batch one, GCC -O3 AVX2 POPCNT, integer scoring, Python/NumPy.
Setup is one library and index load allocated per build or cohort.
RSS covers both arms and audits. Energy and serving not measured.

The scalar replay reconstructs every stopping decision from the stored
48-answer pool, then checks all labels, rank losses, timings and exact
agreement counts. The runner also samples independent ranking every
16 tasks. All 19,208 small boundary checks and 768 archived R262
question replays passed. Research checks are outside the timed builds.
