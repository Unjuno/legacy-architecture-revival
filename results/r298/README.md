# R298 · Catalogue search wins at 48 observations

**H06 FAIL. H10 and Q UNCERTAIN.** Use the catalogue when five
states and its construction index are practical. On 384 synthetic
tasks the learned beam lost 3.76 pp of word accuracy versus catalogue
search. The three paired 99% intervals were [−6.68,−2.21],
[−5.60,−1.78] and [−5.68,−1.39] pp. Even the upper endpoints missed
the −1 pp margin. L gained 14 exact recoveries over E (22 fixes,
8 regressions), varying from −1.56 to +9.38 pp across blocks.
Its standalone 95% floor remains uncertain.

|Construction|Target present|Exact /384|Word %|Local ms|Fixed ms|ms/task at 128|
|---|---:|---:|---:|---:|---:|---:|
|C catalogue|355|320|97.90|7.23|731|12.94|
|E empirical beam|229|222|93.58|13.01|2461|32.24|
|L learned beam|245|236|94.14|12.94|7914|74.77|

## Intervention on the final eight answers

Rows hold the candidate bank constant. Columns identify which bank
chose the eight questions. Cells show exact recoveries. The first
40 observations, tie order within a bank and eight flip bits were
fixed per task. Off-diagonal cells use recorded answers with no new
queries and are diagnostics. Diagonals are the operational paths.

|Bank / questions|C|E|L|
|---|---:|---:|---:|
|C|320|276|277|
|E|219|222|217|
|L|235|232|236|

L missed 139 targets before adaptive questioning and nine more during
selection. Its 245 available targets bound exact recovery below C's
320 even with perfect selection. Switching from L to C banks on L
questions recovered 41 more on net. Then choosing C questions added
43 more. The reverse order gives −1 and +85. This interaction prevents
a unique additive attribution. C also filters for minimality. Five C
banks reached the 1024-row cap, so C is a full initial scan with
bounded retention. Results do not isolate the effect of minimality.

## Accounting and verification

Run `bash scripts/replay_r298.sh /tmp/new298` with the R291 Linux
environment. See [registration](../../research/R298.md) and meta.json.
Pinned single thread, uncontrolled clock, one task per build, GCC
C++17 AVX2/POPCNT, uint8 states, integer votes, float32 MLP and
float64 beam scores. Raw phase times are ns. Local includes common
acquisition, construction, adaptive answers and checked table selection.
Summary local vectors are mean, minimum, median and maximum ms.
Fixed cost includes measured index setup for C, archived [R181](../r181/meta.json)
data generation for E/L, measured prior computation for E, historical
fit and measured loading for L. The shared library load is charged
to C only. The 128-task scenario adds one 128th of fixed time.
The native C search and Python/NumPy beam with native bounds have
different overhead. C reserves 84723248 index bytes during construction.
This is neither peak RSS nor the deployed 11-byte table size.

Independent checks verified topology exclusions, retained loss tiers,
9216 adaptive choices and 3456 transcript replays including all test
labels. Bound checks passed 18432 cases. No deployment, energy, peak
or H1–3 decision. Next isolate C's 35 covered misses by comparing
first-minimum selection and posterior voting at 48 answers, including
the majority shortcut before treating a vote bank as a teacher.
