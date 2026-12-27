# R313 · More local search did not catch indexed selection

[Protocol](../../research/R313.md) · [Raw](tasks.jsonl) · [Analysis](summary.json)
· [Host](meta.json)

Run `bash scripts/replay_r313.sh /tmp/fresh-r313` with results from
R181, 222, 226, 282_retry, 285, 286, 291–294, 298 and 300.
Fresh synthetic blocks 31301–3, 128 tasks each, excluding 24801
canonical transition graphs from those archives. R181 fits 18101–3.
W starts from one greedy learned and three uniform legal tables.
W and I receive identical 48 observations including eight random
extras. A chooses eight adaptively from the same initial 40 with
the same flip sequence. I and A use the R225 indexed shortlist
and adjacent loss tier. All outputs are 11-byte DFA payloads.

|Arm|Word %|Equivalent /384|Build ms|Total ms|Charged ms|
|---|---:|---:|---:|---:|---:|
|W8|86.21|106|17.14|18.04|79.82|
|W16|88.61|143|32.40|33.32|95.09|
|W32|90.37|165|63.55|64.42|126.20|
|W64|91.30|181|125.83|126.75|188.53|
|I fixed|93.65|213|7.06|13.16|13.16|
|A adaptive|97.85|310|8.78|14.93|14.93|

**H09 local FAIL.** W64 trailed I by 2.36 points and used 9.63
times the mean total time. All three paired 99% time ratio lower
bounds exceeded 8.4. **H11 local UNCERTAIN.** W64 improved over W16
by 2.69 points but all three intervals crossed +2 points.
Doubling from 32 to 64 added only 0.93 points here. A gained
4.19 points over I for 1.76 ms more, descriptively. Prefer A
when interactive replies and index memory are available. Next
test whether a smaller candidate set can drive useful questions
without paying the full index setup cost.

One pinned CPU, unmanaged clock, batch one task, integer GCC -O3
AVX2 POPCNT index versus Python/NumPy integer search with float32
MLP. Raw times in ns. One nested trajectory per task, checkpoints
through output selection before search cleanup. Build includes
extra queries and answers. Total includes initial observation,
setup divided by 128 and 128 scalar length-70 predictions.
Index setup measured once and reused as a cost estimate per block.
Charged adds archived R181 data and fit times per 128 tasks.
No deployment generator calls. Timing includes instrumentation
and excludes imports, test creation, logging and evaluation.
The shared process and different backends preclude isolated RAM
or architecture speed conclusions. H1–3 NOT_RUN.

Independent checks verified splits, observation noise, all 24576
frontier rounds, 2304 product comparisons and 294912 predictions.
The indexed shortlist itself relies on earlier R225 validation.
