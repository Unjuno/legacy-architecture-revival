# R354 · Training on the deployment question policy

[Protocol](../../research/R354.md) · [Task log](tasks.jsonl.gz) ·
[Environment and loss curves](meta.json) · [Estimates](summary.json)

Run `bash scripts/replay_r354.sh /tmp/new-r354` from a full checkout
with prior result archives, Linux AVX2/POPCNT, G++, Python, NumPy,
SciPy and scikit-learn. Collection revision 4824692 fixed an omitted
import at 876746f before any data were collected. One pinned CPU,
uncontrolled frequency (2300 MHz snapshot), single BLAS/OpenMP
thread. Time fields in ns except cpu_s. Each NPZ stores two float32
weight matrices followed by two bias vectors. Each model emits one
11-byte table, ten binary-alphabet destinations and one acceptance
mask. All 128 test words use scalar integer traversal without model
calls. An independent checker repeats the decodes, product comparisons,
flip streams and test predictions. It trusts R350 retrieval and scoring.

All training arms share the initial bank scan for accounting, even
though a standalone passive collector could omit it. Only the final
12 observations change. P samples without replacement, L prioritizes
disagreement, C additionally weights questions by reliability estimated
from 64 simulated flips per length. At test time **all** paths include
C acquisition and receive identical answers. B scores its existing
1024 candidates using estimated log odds. The direct decoders only
see signed observations. They receive no bank contents or fitted rates.

Totals charge setup once, synthetic training data once per policy,
three fits and 768 online tasks including shared calibration per 16.
Batch distributions exclude setup and calibration. Timings omit
compilation, archival I/O, reference labels, audit, discarded diagnostic
branches and process startup. They describe this implementation and
reuse schedule. No peak RAM, power, real data or teacher comparison.

|Training or scorer|Word accuracy|Exact languages / 768|Exact graphs|Constant masks|Total s|
|---|---:|---:|---:|---:|---:|
|P|58.26%|0|0|17|23.108|
|L|58.98%|0|0|23|24.018|
|C|59.62%|0|0|31|23.639|
|B|99.23%|711|711|0|3.996|

C minus P gained 1.36 points (99% interval 0.12 to 2.56),
C minus L gained 0.64 (−0.70 to 2.05). Both H10 policy contrasts
are UNCERTAIN at the one-point margin. C minus B lost 39.61
points (−41.03 to −38.20), FAIL for local H08 quality parity.
The code emitted executable tables, but matching acquisition alone
did not restore any exact transition graph. Every fit raised a
convergence warning at the fixed 20 epochs. Training size differs
from R353, so cross-cycle changes cannot isolate policy effects.
All 2304 decodes, 3072 products and 393216 word labels passed replay.

Keep B when acquisition already pays for retrieval. Next freeze the
training logs and vary only optimization duration on fresh targets,
tracking observed consistency and joint recovery. This tests whether
underfitting explains the failure before changing the slot decoder.
Project H1–H3 remain open.
