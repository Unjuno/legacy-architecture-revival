# R268 · Better identification also accelerates the teacher

**H2 UNCERTAIN.** [Protocol c339043](../../research/R268.md).
All 384 R267 voting tasks remained eligible after four adaptive probes.
On 24,576 new test words the compiled model gained 791 correct answers,
3.219 pp (descriptive paired 95% interval 2.494–3.984). But the
teacher gained 749 and now uses a single table on 294 tasks. Its
speed disadvantage narrowed from 2.980× to 1.518×.

|Phase and route|Accuracy %|µs per 64|Mean bytes|Median peak KiB range|
|---|---:|---:|---:|---:|
|Before grouped teacher|94.625|10.188|314|680|
|Before compiled|94.194|3.418|11|632–634|
|Before first table|92.582|2.993|11|632–636|
|After grouped teacher|97.673|4.669|83.55|648|
|After compiled|97.412|3.076|11|632–634|
|After first table|97.371|2.850|11|632–636|

The grouped implementation beat scalar voting in all blocks. After
probing, teacher quality, payload and peak passed throughout. Teacher
gain over first table passed only in block two. Transfer was uncertain
in block two. All three time intervals span the 0.5 threshold.

|Seed|Compiled minus teacher pp [98.75%]|Compiled / teacher time [98.75%]|
|---|---:|---:|
|26701|−0.159 [−0.500,0.110]|0.698 [0.462,1.061]|
|26702|−0.598 [−1.343,−0.110]|0.666 [0.420,1.072]|
|26703|−0.024 [−0.391,0.269]|0.614 [0.408,0.931]|

Exploratory exact product counts over uniform length-70 words put
the benefit of compiling versus taking the first table at 1.597 pp
before and 0.053 pp after (paired 95% interval −0.205 to 0.304 after).
After probing, direct recovered 249 targets versus 246 compiled.
Both use the same serving code. Test direct selection as the default
after probing on fresh data, charging incremental compilation costs
and retaining the voting control. No conclusion about neural H3.

## Reproduction

Run `bash scripts/replay_r268.sh /tmp/new-r268` with assertions enabled.
[Before](before/summary.json) · [after](after/summary.json) ·
[paired changes](changes.json) · [host](meta.json). Runner c69727a.
The before build field is the archived 26.027 ms mean initial build
for selected tasks. After records only the additional 2.952 ms mean
from R267. Neither is included in serving. R267 records screening.
Prior exposure to structures limits independence. No energy estimate.

One pinned CPU, uncontrolled clock, C -O3 integer transitions and
64-bit voting. Two runs with reversed phase order. Four rotated groups
of 16 calls per task per arm per run. Raw ASCII input through label
output, 64 words of length 70 per call. Each peak process loaded
128 models, six Linux VmHWM readings per seed and arm. Peak file
prefixes are first task keys divided by 1000 with integer truncation.
Descriptive intervals use 10000 stratified paired draws seeded 268.
All native labels matched independent integer votes. 5616 vote and
26 rejection tests passed. R249, R250, R264, R265 and both R268
gate summaries reproduced byte for byte. H1/H3 NOT_RUN.
