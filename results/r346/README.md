# R346 · A refresh changed 231 question sequences and netted four recoveries

**Keep the frozen shortlist on this synthetic workload.** Refreshing
after 40 answers increased mean cost by 69%. Accuracy gains remain
uncertain. [Protocol](../../research/R346.md) · [Host](meta.json) ·
[Traces, banks and outputs](tasks.jsonl.gz) · [Analysis](summary.json) ·
[Returned targets](returns.json)

From the repository root run `bash scripts/replay_r346.sh /tmp/new-r346`
with the R343 archives and dependencies, Linux AVX2/POPCNT, Python,
NumPy, SciPy, scikit-learn and GCC/G++. Collection revision 3bc7061.
Three 512-task blocks, fresh canonical minimal five-state binary
graphs, seeds 34601–3. Same 36 initial questions and four sequential
questions for every path. The last eight follow the first letter's
bank. Final selection uses the second letter's bank, minimizing errors
over all 48 observed answers. F retains the 1024 machines selected at
36, R rebuilds at 40. Flips are shared by position at 5% probability.

Route | Exact by seed | Total /1536 | Long word % | Mean ms
---|---|---:|---:|---:
FF | 457 / 446 / 454 | 1357 | 98.830 | 4.743
FR | 454 / 445 / 457 | 1356 | 98.824 | diagnostic
RF | 455 / 450 / 454 | 1359 | 98.809 | diagnostic
RR | 454 / 452 / 455 | 1361 | 98.874 | 8.015

H06 contrasts in percentage points, paired 99% intervals:

* RR−FF UNCERTAIN. 13 gains, nine losses, +0.260 [−0.521, +1.042].
* RR−FR UNCERTAIN. Changing questions with the new decoder fixed
  gave 11 gains and six losses, +0.326 [−0.326, +1.042].
* FR−FF FAIL. Changing only the final bank gave three gains and
  four losses, −0.065 [−0.521, +0.391]. The upper bound misses +0.5.

Initially 43 targets were absent. Refresh returned 24 but displaced
three others (1493 to 1514 present). Among the 24, FR recovered zero,
RR two. Post hoc, eight reached minimum error under FR and ten under
RR. In 346010445 new questions broke a five-way tie. In 346020192
they removed a zero-error competitor's advantage. Both became unique
minima within the refreshed bank. These cases illustrate a mechanism
without establishing a reliable population gain.

H09 local FAIL. RR/FF mean time 1.690 [1.651, 1.733]. The scan alone
averaged 2.784 ms. RR also restarts acquisition after four rounds.
Each path pays for initial observations, retrieval, inquiry, validation,
128 scalar length-70 queries and setup per 512 tasks. One shuffled
measurement per task and path, batch one, pinned Xeon core, unmanaged
clock, GCC -O3 AVX2 integer voting, Python execution, raw ns. Excludes
imports, compilation, fixtures, logging and evaluation. No deployment
generator calls, energy, peak memory or H1–3 claims.

Independent full-array voting on archived banks verified 3072 traces,
6144 winners and language products and 786432 predictions. This check
does not independently enumerate the catalogue. Given R345 and R346,
avoid further unconditional rescans. Next test a different source of
information, such as longer distinguishing words on the same budget,
against the strongest frozen policy. Keep selection and acquisition
effects separate.
