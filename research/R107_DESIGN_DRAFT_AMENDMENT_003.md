# R107 design draft amendment 003: shape-only operator preflight record

Status: **exploratory resource probe; not preregistered; no R107 examples or labels**. This records two append-only shape-only CPU operator attempts. It does not alter the H3 decision gates and is not an architecture comparison.

## H / T / D / C / U

- **H:** The proposed eight-layer operator tensor shapes can execute on the available CPU without excessive process memory.
- **T:** Run deterministic arithmetic-pattern tensors and regular shape-only edge indices through the proposed relation projection, gather/index-add, self projection, residual LayerNorm/ReLU and query head. Cover sparse/dense edge-count shapes and Q={1,16,64,256,1056}; record batch size, device, threads, wall time and process HWM.
- **D:** No acceptance threshold was preregistered, so there is **no PASS/FAIL** for this exploratory probe. All cells returned timed samples. The exact observations are in the raw reports; no R107 graph or label was created. R107 H3 remains `NOT_RUN`.
- **C:** Regular index patterns do not reproduce sampled graph relation-degree distributions, graph parsing/building, marker cost, output I/O, process/checkpoint load, or training/backpropagation. Only five repeats were collected; the slowest observed repeat is not a stable tail estimate.
- **U:** These numbers indicate tensor-kernel feasibility only. Full-route runtime, architecture speedup, model quality, training compute and the 2× criterion remain unknown.

## Recorded attempts

- [Attempt 001](../results/r107_tensor_preflight_20261208_attempt001/README.md) used batch size 4 only, which matches the proposed training batch but not single-graph serving. It observed 1.399–4.073 ms median operator time per graph across Q and density shapes, with 222,792 KiB process HWM. The original raw JSON is preserved, but the exact runner source was not hashed at invocation. A companion runner is retained to re-express its operation shapes; exact byte replay is not claimed.
- [Attempt 002](../results/r107_tensor_preflight_20261208_attempt002/README.md) added batch size 1 to represent serving more closely. At Q=256 it observed 1.735 ms sparse-shape and 2.214 ms dense-shape median operator time per graph; across all cells process HWM was 212,448 KiB. This still excludes every full-route component listed above.

Both attempts used Python 3.12.14, CPU-only PyTorch 2.6.0, one thread, no random tensor values, no data corpus, and no trained parameters. Attempt 001's batch-size limitation is retained rather than replaced by attempt 002.

## Effect on the design

The kernel-only batch-1 measurements suggest the proposed inference operators are not an immediate CPU-memory blocker on this host. They do **not** show that the overall study fits its authorized compute budget: graph generation/isomorphism, training/backprop, file parsing, route workers, peak serving RSS and full timing repetitions are still unmeasured. Do not use these figures as the R107 speed ratio or as evidence for H1/H2/H3. The design remains **NOT_PREREGISTERED** pending exact-commit source/code review and a complete resource plan. Overall objective remains **ACTIVE / NOT COMPLETE**.
