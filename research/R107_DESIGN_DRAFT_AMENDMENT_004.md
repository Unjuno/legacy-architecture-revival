# R107 design draft amendment 004: training-step shape preflight

Status: **exploratory resource probe; not preregistered; no task data or labels**. This append-only amendment records the first BCE-backward/AdamW training-step timing. It does not alter the R107 H3 gates.

## H / T / D / C / U

- **H:** The draft GNN's proposed batch-four training tensor path can execute on the available CPU with a plausible kernel-only workload under the 50-epoch/three-seed cap.
- **T:** Run two shape-only density cells (160 and 640 directed labeled primitive facts/graph), batch 4, 80 nodes, 12 relation channels, width 64, eight layers, Q=1,056, BCE forward/backward and AdamW update; two warmups and seven timed repeats. Edges are unique and non-self, inverse channels are explicit. Use fixed arithmetic features and alternating 0/1 placeholder targets. No semantic graph, task label, or R107 record.
- **D:** Attempt 003 measured median batch steps 38.205 ms sparse and 46.875 ms dense, with process HWM 322,416 KiB. A naive maximum schedule of 18,750 steps projects to 11.94–14.65 minutes by density (13.29 minutes at a hypothetical 50/50 mix). This is not a pass/fail: no threshold was preregistered and this is not total study runtime.
- **C:** The graph indices have unrealistic regular degree patterns; no serialization, input pipeline, graph-isomorphism duplicate rejection, validation/checkpoint selection, scoring, cold startup, or full confirmation timing is included. The fit sampler may use fewer than 1,056 query rows, while realistic I/O and coordination add costs.
- **U:** The measurement suggests no immediate kernel-only CPU or memory blocker, but it does not bound full resource use or establish GNN adequacy, accuracy, inference speed, or H3. R107 remains `NOT_PREREGISTERED`; no task data/model was produced.

## Archive

See [attempt 003](../results/r107_training_preflight_20261208_attempt003/README.md), [machine report](../results/r107_training_preflight_20261208_attempt003/report.json), and [runner](../scripts/preflight_r107_training_ops.py). Attempts 001 and 002 are preserved separately and excluded from the attempt-003 summary. Overall objective remains **ACTIVE / NOT COMPLETE**.
