# R246 | A wider compiler improves imitation but misses all newly available targets

**H06 UNCERTAIN** under [b29a08e](../../research/R246.md). Keep the
[R245](../r245/README.md) 1024-cap teacher fixed. Widening the student
search gained 36 of 49,152 correct words (+0.073 pp), below the 0.1 pp
target in aggregate. Only 23 choices changed. Fourteen tasks improved,
five worsened and 749 tied. Each selected artifact is still 11 bytes.

|Cap|Target in options|Exact /768|Probe disagreements /196608|Test disagreements /49152|Correct /49152|
|---|---:|---:|---:|---:|---:|
|16|723|588|699|187|47715|
|64|744|587|614|159|47739|
|256|755|587|593|158|47746|
|1024|757|587|585|161|47751|

Disagreements measure imitation of the teacher. Correctness uses the
hidden generating table. Of 34 targets newly reachable beyond rank 16,
29 disagreed more often with the teacher on the probes than the winning
candidate and five tied but lost by stable order. None won. Nine of the
34 had a strict majority leader. Across all 638 such tasks the leader
agrees on every possible input because its weight exceeds the remaining
sum. With the leader first, no added option can improve that objective.

Task 24201044 is the only lost exact recovery. The true leader gave 64/64
correct but disagreed on 16 probes. A later candidate matched the teacher
on all 256 probes yet got only 60/64 correct. More search can amplify
teacher error. Prefer the 16-option baseline pending further evidence.
Next compare hard imitation to minimizing expected word error under the
same weighted candidate distribution, retaining vote confidence.

|Seed|1024 minus 16 pp [paired 95%]|
|---|---:|
|24201|+0.055 [−0.061,0.195]|
|24202|+0.098 [0.000,0.244]|
|24203|+0.067 [−0.006,0.159]|

## Reproduce

Run `bash scripts/replay_r246.sh /tmp/new-r246` from root. Reuses synthetic
R242 observations and R245 references. All 768 control choices, labels and
teacher test outputs matched. Scalar C++ verified every probe error on
the 130 disputed tasks. A separate Python traversal checked all 3,072
student outputs against the targets. Positive width, majority and tie
fixtures passed. Summary replay matched byte for byte. Each interval uses
10,000 paired task draws within block. Single CPU thread, uncontrolled
clock, g++ -O3 AVX2 and POPCNT, byte transitions and int64 votes.
meta.json includes CPU time and peak RSS for collection including checks.
Shared computation prevents per-arm cost inference. Deployment timing,
H1–3 and fresh confirmation remain untested in this replay.
