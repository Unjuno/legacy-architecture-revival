# R244 | Better acquisition narrows the opportunity for transfer

**H2 FAIL for tied-leader acquisition** under [42a1e43](../../research/R244.md).
The speed requirement failed in every block. Accuracy transfer, payload
and peak met their gates. Teacher gain over direct selection was uncertain
in 24203. These are synthetic R242 replays with a classical likelihood
teacher. H1 and H3 NOT_RUN.

|Policy|Unresolved /768|Direct d %|Teacher J %|Compiled c %|d / J / c µs per 64|Speed|H2|
|---|---:|---:|---:|---:|---:|---:|---|
|Stop at 44|204|95.176|95.943|95.807|4.511 / 7.670 / 4.986|1.538×|UNCERTAIN|
|Tie, primary|83|96.840|97.148|97.060|3.782 / 4.866 / 3.886|1.252×|FAIL|
|Disagreement|135|97.052|97.614|97.512|3.994 / 5.429 / 4.041|1.344×|FAIL|

Both extensions used 816 extra answers. J won against G in every
block after averaging runs. Primary c/J time ratios with central 98.75%
paired intervals were 0.816 [0.641,1.041], 0.885 [0.675,1.166] and
0.704 [0.564,0.911]. The target is at most 0.5. Primary per-run speed
ratios with teacher reselection were 1.278× and 1.174×. Primary median
peak per 256 models was 632 KiB for c and 704 KiB for J in each block.
Payloads are 11 and 306 bytes respectively.

## Conditional limit

When the leading candidate holds a strict majority, J already uses the
same single-table execution as c. For the primary policy, this covers
685 tasks and 68.74% of measured J time. If that time stays fixed and
all other costs are nonnegative, dividing total J time by majority J time
bounds speedup at 1.455× even with free unresolved execution. The analogous
point bounds are 1.698× for disagreement and 2.201× before extension.
These exploratory bounds in limit.json depend on measured timings and
the fixed path assumption. They cannot rule out faster shared kernels
or different teachers. Separate policy runs also experience clock noise.

Prefer direct selection for low reuse if a 0.220 pp observed primary
loss against c is acceptable. Primary historical mean components were
4.275 ms common search and acquisition, 0.150 ms bank construction and
0.660 ms compilation. At the observed 0.979 µs saving versus J, compilation
alone takes about 674 batches to amortize. This excludes setup and assumes
stationary costs. In audit.json build_ms, legacy field names ending in
_ns hold milliseconds. Probe scoring is separate in [R243](../r243/README.md).
Next test whether a teacher with more informative candidates improves
accuracy over direct selection on majority cases before optimizing execution.

## Reproduce

Run `bash scripts/replay_r244.sh /tmp/new-r244` from root. Linux Xeon Platinum
8573C, uncontrolled clocks, single thread, GCC 14.2 -O3, Python 3.12.14,
NumPy 2.3.5. Byte transitions and integer votes. Raw ASCII through 64
length-70 decisions, six rotations of 16 calls in two processes. Three
fresh peak processes per route per run. All outputs matched independently
checked R242 labels. 384 scalar comparisons, 2304 invalid inputs and 11
malformed tables passed. All three audit files reproduced byte for byte
from archived timings. See each policy directory for raw samples and peaks.

Correction during R245. The initial prose used the R241 split of 703/65.
The R244 tie/audit.json split is 685/83, independently replicated during
R245. The limit script already used the audit counts. No metrics changed.
