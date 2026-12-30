# R325 · Native weighted query selection

[Protocol](../../research/R325.md) · [Timings](tasks.jsonl) ·
[Summary](summary.json) · [Host](meta.json) · [Reference](../r324/README.md)

Run `bash scripts/replay_r325.sh /tmp/new-r325` with R324 artifacts.
Replay keys 32401–32403 (512 synthetic tasks each). Link timing
records in ns by key to R324 banks, traces, models and predictions.
N uses GCC C++17 -O3 AVX2, P uses the NumPy reference. Both use the
same native indexed scan, Python observation source and scalar
Python executor. A asks 12 adaptive questions after 36 observations,
B asks eight after 40. No learned component. One pinned CPU, batch
one, unmanaged clock. One shuffled measurement per task per path.
Means include setup / 512, all 48 local observations, selection,
validation and 128 predictions. Exclude compile, imports, evaluation,
fixture creation and logging. No remote latency, energy or RSS data.

Native selection constructs a breadth-first table of byte votes
for 511 words per candidate with one padding byte. Each round
accumulates integer yes weights only for rows within one mismatch
of the best. With at most 1024 candidates and maximum weight 19,
twice the total is at most 38912, safe for signed 32-bit sums.
Strict improvement in shuffled order preserves tie priority.
A synchronous callback obtains one answer after each choice.

## Results

Path | Exact /1536 | Scan ms | Active ms | Total mean ms
---|---:|---:|---:|---:
NA | 1300 | 2.508 | 0.659 | 4.285
NB | 1274 | 2.895 | 0.608 | 4.583
PA | 1300 | 2.526 | 3.977 | 7.590
PB | 1274 | 2.851 | 2.570 | 6.535

H09 local PASS. Native A/B mean time ratio 0.935 (paired 99%
interval 0.901–0.970). The 0.387 ms scan saving exceeded the
0.051 ms extra active time. Both secondary checks passed.
Native/reference ratios were 0.565 (0.533–0.599) for A and
0.701 (0.669–0.736) for B. NumPy alone still favored B.
These are construction plus execution costs. The deployed DFA
executor never changed. This cannot establish faster inference.

All 6144 paths matched R324 banks, questions, answers, model bytes,
predictions and equivalence flags. The independent R324 audit
passed again. Sixteen additional synthetic edge cases passed,
including one candidate and 1024 identical rows. Task resampling
does not capture cross-host effects. No new quality sample here.

Prefer native A on this workload. Next compare a direct learned
table, learned initialization plus search and classical reconstruction
on identical 48-answer logs. Charge the adaptive question supplier
to each consumer and separate fixed random logs to isolate reliance
on the catalogue. R298 and R313 used different build budgets.
