# R86 marker vs R85 GNN H3 confirmation

**Status: pre-data preregistration bundle; no R86 confirmation data or timing outputs exist.** See [the scope and decision gates](../../research/R86_MARKER_GNN_H3_CONFIRMATION_PLAN.md). This package will compare the exact R84 bitset marker with the three frozen R85 checkpoints on fresh depth-5–8 graphs.

Planned source set:

- `generate_confirm.py`: deterministic confirmation-only project CC0 generator; creates label-free route input, separate gold, and Q timing subsets.
- `audit_confirm.py`: independent RNG-to-topology reproduction, candidate-query/hash-selection reconstruction, graph/query/BFS/marker/checkpoint/data audit before route execution.
- `route_worker.py`: input-only, per-route fresh-process execution and timing; it never opens gold.
- `benchmark.py`: alternates marker/GNN/seed/repeat order, samples `VmHWM`, and writes raw route reports.
- `verify_h3.py`: joins outputs to gold only after their hashes are saved, replays predictions independently, and computes the frozen cluster bootstrap and H3 decision.

## Pre-data mechanics and budget check

`mechanics_fixture.py` generated no R86 corpus or route outputs. On one 16-node / 31-edge fixture (seed 98,600,017), BFS, the independent integer-bitset oracle and frozen marker agreed on all 256 queries; independent candidate enumeration selected the same per-stratum query IDs; the Q subsets had the preregistered depth/negative counts; the frozen R85 GNN PyTorch and NumPy logits had zero prediction mismatches. This is a mechanics check, not an H3 result.

On the current CPU host, the fixture's 256 batch-1 GNN queries projected to 0.59 h for all registered GNN route calls. Representative input JSON parsing projected to 0.0058 h, prediction serialization to 0.0010 h, timing serialization to 0.0002 h, and disposable-file read/write extrapolation to 0.0012 h; doubling the combined estimate gives 1.20 h, below the preregistered 12 h limit. The prediction serialization and file-I/O estimates use the frozen Q mix and fixture row sizes; the temporary filesystem sample was 32 MiB and rates are host/cache dependent. The estimate excludes graph-generation/isomorphism-audit overhead and is not a measured experiment duration; 8 GiB peak RSS remains the hard runtime cap.

Code review found that the draft speed bootstrap did not include shared input/output I/O even though the registered request boundary did. Before any confirmation data were generated, the protocol and verifier were amended: sidecar parsing, full input-file read and output-file write are equally amortized across 1,000 per-theory units for the cluster bootstrap, and measured whole-worker request ratios are separately reported. Startup-inclusive time remains separate from steady-request time.

The marker route lazily avoids PyTorch and the GNN module entirely, so its RSS and startup measurements do not include the comparator framework. The GNN route imports PyTorch normally; that import is captured in startup-inclusive timing, while checkpoint load time and steady-request timing are also reported separately.

R86 uses no external model calls or compute resources. Environment details are recorded in `environment.json`. No R85 dev input is used for tuning or scored again.

## Frozen execution sequence

After the preregistration/code-lock commit is pushed and the working tree is clean, run from the repository root. The result parent may be an empty directory; the generator refuses a dirty checkout and any pre-existing data output. The audit must pass before the benchmark command is started.

```sh
timeout 12h bash -c '
set -euo pipefail
R86_ARCHIVE=results/r86_marker_gnn_h3_confirmation_20261207_r1
mkdir -p "$R86_ARCHIVE"
python experiments/r86_marker_gnn_h3/generate_confirm.py --out "$R86_ARCHIVE/data" --code-lock experiments/r86_marker_gnn_h3/code_lock.json
python experiments/r86_marker_gnn_h3/audit_confirm.py --archive "$R86_ARCHIVE/data" --code-lock experiments/r86_marker_gnn_h3/code_lock.json --report "$R86_ARCHIVE/data_audit.json"
python experiments/r86_marker_gnn_h3/mechanics_fixture.py
python experiments/r86_marker_gnn_h3/benchmark.py --archive "$R86_ARCHIVE/data" --data-audit "$R86_ARCHIVE/data_audit.json" --code-lock experiments/r86_marker_gnn_h3/code_lock.json --out "$R86_ARCHIVE/benchmark"
python experiments/r86_marker_gnn_h3/verify_h3.py --archive "$R86_ARCHIVE/data" --models results/r85_graph_equivariant_adequacy_20261207_r1/models --benchmark "$R86_ARCHIVE/benchmark" --code-lock experiments/r86_marker_gnn_h3/code_lock.json --data-audit "$R86_ARCHIVE/data_audit.json" --report "$R86_ARCHIVE/report.json"
'
```

Do not resume a directory containing a generation or benchmark partial marker. Preserve it and use a new attempt suffix after reviewing the failure.
