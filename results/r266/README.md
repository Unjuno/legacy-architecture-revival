# R266 · Four adaptive questions improve selection

**H06 PASS against both controls on the inspected R265 voting cohort.**
[Protocol bd825b7](../../research/R266.md) · [raw](runs.jsonl) ·
[summary](summary.json) · [host](meta.json).

|Policy|Uniform accuracy at length 70|Exact table /768|Perfect at 70|Extra ms|Single-table banks|
|---|---:|---:|---:|---:|---:|
|No additional questions|93.458%|125|137|0|0|
|Four uniform|94.312%|180|194|5.152|93|
|Four random disagreements|95.503%|269|282|4.596|213|
|Four adaptive|97.409%|488|498|3.039|580|

Adaptive selection minimizes absolute likelihood-weighted vote margin
after each response. Gains were 3.097 pp over uniform (paired 97.5%
interval 2.546–3.686) and 1.906 pp over random disagreements
(1.416–2.419). Against the latter, 330 tasks improved, 343 tied and
95 worsened. The experiment changes both weighting and feedback.
It cannot attribute the gain to feedback alone.

On the 584 banks containing the true table, adaptive beat random
disagreements 98.686% to 96.153%. On the other 184 the direction
reversed slightly, 93.356% versus 93.439%. These splits are descriptive.
No selector can recover a missing table under fixed membership.

Choosing and answering adaptive probes cost 1.477 ms versus 0.341 ms
for random disagreements. Compilation fell from 3.973 to 1.310 ms
as more banks had a decisive majority. Incremental times start from
the stored 16 and include scoring, packing and compilation. The prior
accepted build averaged 28.972 ms in R265 on a separate run. Its
screening costs remain in R265. No equal-time or deployment claim.
R265 teacher comparisons cannot be reused after adding observations.
H1/H2/H3 NOT_RUN. Next compare feedback with a fixed sequence of
weighted questions on independent tasks at matched probe count.

## Verification

Run `bash scripts/replay_r266.sh /tmp/new-r266` with assertions enabled.
Runner 458cca2, one pinned CPU, uncontrolled clock, Python and NumPy
integer operations, one task per build. Scalar replay checked all 9216
answers, policy choices, weights and 2304 compiled tables. The R263
boundary tests and 768 archived R262 question traces passed after
extracting the shared vote matrix. The corrected summary reproduced
byte for byte. The superseded initial_mislabeled_length70.json used
the field exact for perfect agreement at length 70. Use summary.json
for canonical table equality. The primary accuracy contrasts did
not change. No peak RAM or energy comparison.
