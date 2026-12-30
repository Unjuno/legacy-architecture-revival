# R340 · Choosing questions in parallel

[Registration](../../research/R340.md) · [Tasks](tasks.jsonl) ·
[Intervals](summary.json) · [Environment and fits](meta.json)

Run `bash scripts/replay_r340.sh /tmp/new-r340` with R339 and its
dependencies. Fresh synthetic seeds 34001–3, 256 tasks each after
51085 topology exclusions. Refit R339 models on R327 training
data. All three NPZs matched R339 byte for byte. All fits reached
the ten-epoch limit. Reuse the 36-answer prefix within task and
couple independent 5% errors by reply position. The last twelve
questions are chosen without replacement. All paths return one
11-byte DFA selected from the same indexed list of 1024.

## Batch design

At each batch start, assign weight 19 to minimum-loss rows, one
to rows one behind and zero to others. Partition by predicted
answer signatures on questions already chosen in this batch.
For every unused question, sum the product of yes and no weights
within each group. Each product counts the weighted pairs it would
newly distinguish. Maximize that sum, then use total unpartitioned
pair separation and finally the seeded order. The score is bounded
by (19 × 1024)² / 4, safe in signed 32 bits. No answer is obtained
until the whole batch has been chosen.

L uses MLP uncertainty. S ranks by unpartitioned separation.
B uses the partition score and H adds MLP tie priorities. Q
recomputes the groups in three rounds of four with updated losses.
D uses R336 lazy adaptive voting after every answer.

Policy | Exact /768 | Word % | Warm ms | Charged ms | +1 ms/round | +5 ms/round
---|---:|---:|---:|---:|---:|---:
L | 433 | 93.96 | 4.39 | 15.47 | 17.47 | 25.47
S | 507 | 95.56 | 5.51 | 6.33 | 8.33 | 16.33
B | 611 | 97.47 | 5.44 | 6.26 | 8.26 | 16.26
H | 610 | 97.47 | 5.72 | 16.80 | 18.80 | 26.80
Q | 670 | 98.82 | 5.32 | 6.15 | 10.15 | 26.15
D | 674 | 98.83 | 4.52 | 5.34 | 18.34 | 70.34

H06 local PASS. B gained 193 exact recoveries and lost 15 against
L (+23.18 points). Descriptively B also gained 123 and lost 19
versus S. H10 UNCERTAIN. Learned ties changed 600 traces and
netted one fewer recovery. Prefer B under one follow-up round.

H09 UNCERTAIN. Q gained 17 and lost 21 versus D (−0.52 points).
All three modeled 99% time ratio upper bounds were below 0.38,
but none of the exact recovery lower bounds cleared −.01.
Prefer D locally. Q merits fresh confirmation for delayed replies.
Using observed charged means, Q saves nine rounds at 0.804 ms
extra local cost. A twofold time advantage requires a delay of at
least (2 × 6.149 − 5.345) / (13 − 2 × 4) ≈ 1.39 ms per round.
This is a time-only sensitivity calculation, not a measured
network result or teacher comparison. Next test Q against D on
more fresh graphs with a replayable delayed oracle.

One pinned CPU, unmanaged clock, single-task shuffled measurements,
GCC -O3 AVX2, integer voting, float32 neural inputs. Raw ns.
Warm includes local simulated replies, scan, ranking, construction,
format checks and 128 length-70 predictions. Charged adds setup
and applicable data and fitting per 256. Last columns assume
perfect parallelism within each round, including the first 36
as one round. Exclude imports, compilation, archive output and
evaluation. No energy, RSS or H1–3 claim. Independent full-list
audit verified 4608 query policies and products and 589824 labels.
