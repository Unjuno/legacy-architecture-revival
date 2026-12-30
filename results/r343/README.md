# R343 · Faster delayed acquisition replicates, quality margin unresolved

[Protocol](../../research/R343.md) · [Tasks](tasks.jsonl.gz) ·
[Host](meta.json) · [Summary](summary.json) · [Process peaks](rss.json) ·
[Standalone peaks](native_peak_kib.json)

Use `bash scripts/replay_r343.sh /tmp/new-r343` then
`bash scripts/deploy_r343.sh /tmp/new-r343` from the repository root.
Requires R342 archives and prerequisites, GCC/G++, Python with NumPy,
SciPy and scikit-learn, Linux procfs and AVX2/POPCNT. Original
collection commit 750761d. All 3072 synthetic tasks use fresh minimal
binary five-state graphs. Seeds 34301–3 in order below.

Policy | Exact per seed | Total | Long word % | Local ms | Delayed ms | Max build process KiB
---|---|---:|---:|---:|---:|---:
D | 904 / 913 / 917 | 2734 | 98.840 | 4.699 | 74.112 | 144152
T | 904 / 911 / 902 | 2717 | 98.897 | 5.461 | 32.164 | 144148
W | 899 / 908 / 904 | 2711 | 98.869 | 5.481 | 32.376 | 144144

H09 **UNCERTAIN** for both. D asks twelve sequential follow-ups.
T and W ask 4+4+3+1. Relative to D, T gained 41 and lost 58,
−0.553 points (99% interval −1.400 to +0.293). W gained 40 and
lost 63, −0.749 (−1.628 to +0.098). Neither clears the −1 margin.
R342's T quality result did not replicate conclusively. The speed
effect replicated on 96 matched delayed tasks with T/D 0.434
(0.427–0.442) and W/D 0.437 (0.430–0.445). Both cost more locally.
Long-word accuracy ranks T above D despite fewer exact languages.

H06 **UNCERTAIN**. T restricts the final split to minimum-loss
machines in a tie. Versus W this gained 13 and lost seven with 3052
unchanged, +0.195 points (−0.163 to +0.586). No reliable benefit.

One pinned CPU, clock unmanaged, GCC -O3 integer votes and scalar
Python execution, batch one. One shuffled measurement per condition.
Local time includes shared initial acquisition (charged to each),
retrieval, 12 follow-ups, checks, 128 length-70 queries and index
setup divided by 1024. Same 5% positional noise. Delayed trials
repeat acquisition independently with a local 5 ms sleep per round
including the first 36 questions. No bandwidth or network claim.
Raw ns. Imports, compilation, fixtures, scoring and storage excluded.

## Memory boundaries

Three fresh processes per arm replayed 64 tasks each. Python and
imports already reached 119968–119992 KiB. The 24276524-byte index
raised each high water mark by 23836 KiB, followed by another
324 KiB in replay. The tiny differences in maxima track import
variation. These data cannot establish a policy-specific RAM gain.

Post hoc we streamed only validated 11-byte tables and test words
through the R187/R234 C driver in 24 processes per arm, two 64-word
batches per table and 128 tables per process. Every arm had median
620 KiB and range 620–624 KiB. All 1179648 labels matched. Standalone
execution needs neither index nor generator. Process peaks include
runtime and buffers, and cannot be interpreted as model sizes.

Prefer D locally. Treat grouped acquisition as a latency option with
unresolved exact risk. Next compare the value of teacher voting over
direct selection on these noisy traces before attempting compilation.
R283 found little room on its own distribution. Check agreement and
teacher gains first. No H1–3, power or real semantic inference claim.

Full-list replay verified 9216 policies and product comparisons plus
1179648 predictions conditional on the stored banks. All 576 isolated
construction paths matched their original traces, models and labels.
