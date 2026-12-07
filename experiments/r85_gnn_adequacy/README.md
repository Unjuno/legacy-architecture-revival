# R85 graph-equivariant comparator adequacy

**Status: implementation under preregistration review; no R85 fit/dev corpus or trained model exists.** The [plan](../../research/R85_GRAPH_EQUIVARIANT_ADEQUACY_PLAN.md) remains a draft until source review is complete and the complete `code_lock.json` is committed. No confirmation generator or H3 route is implemented. Once that clean preregistration commit is frozen, generating the fresh fit/dev split and passing its independent data audit are the authorized next research steps; confirmation generation is still absent by design.

The package contains:

- `generate_fit_dev.py`: fit/dev-only deterministic generator; requires the complete code lock, refuses overwrite, and requires a clean checkout at generation time. It writes `generation_partial.json` before generation and preserves checksummed unusable artifacts if interrupted or failed; partial outputs must never be resumed or trained on.
- `audit_data.py`: independent stdlib BFS labels/depths plus separate fixed-point marker parity, graph disjointness, checksums, and topology-only disjointness comparison against R84.
- `model.py`: eight-round, query-conditioned directed message-passing GNN.
- `train.py`: fit-only CLI; accepts `fit.jsonl` and an independent passing data-audit report, but has no dev or confirmation data input. It writes per-seed progress and preserves failed partial output without permitting overwrite/resume.
- `evaluate_dev.py`: one-shot dev scoring for the three frozen checkpoints; refuses output overwrite and preserves completed seed outputs with an explicit progress status if interrupted.
- `verify_dev.py`: independent BFS plus NumPy checkpoint replay and theory-cluster bootstrap.
- `mechanics_fixture.py`, `generator_fixture.py`: data-free/single-fixture mechanics and cost checks; neither creates study splits or trains a benchmark model.

## Planned execution order

After final source review, update and commit `code_lock.json` containing SHA-256 entries for the exact required source set in `common.py`. Commit all locked code and the final protocol before data generation. From a clean checkout, run:

```bash
python experiments/r85_gnn_adequacy/generate_fit_dev.py \
  --out results/r85_graph_equivariant_adequacy_20261207_r1 \
  --code-lock experiments/r85_gnn_adequacy/code_lock.json

mkdir -p results/r85_graph_equivariant_adequacy_20261207_r1/audits
python experiments/r85_gnn_adequacy/audit_data.py \
  --archive results/r85_graph_equivariant_adequacy_20261207_r1 \
  --r84-archive results/r84_fit_dev_20261207_r1 \
  --code-lock experiments/r85_gnn_adequacy/code_lock.json \
  --report results/r85_graph_equivariant_adequacy_20261207_r1/audits/data_audit.json

python experiments/r85_gnn_adequacy/train.py \
  --fit results/r85_graph_equivariant_adequacy_20261207_r1/fit.jsonl \
  --models-out results/r85_graph_equivariant_adequacy_20261207_r1/models \
  --code-lock experiments/r85_gnn_adequacy/code_lock.json \
  --data-audit results/r85_graph_equivariant_adequacy_20261207_r1/audits/data_audit.json

python experiments/r85_gnn_adequacy/evaluate_dev.py \
  --dev results/r85_graph_equivariant_adequacy_20261207_r1/dev.jsonl \
  --models results/r85_graph_equivariant_adequacy_20261207_r1/models \
  --out results/r85_graph_equivariant_adequacy_20261207_r1/dev_predictions \
  --code-lock experiments/r85_gnn_adequacy/code_lock.json \
  --data-audit results/r85_graph_equivariant_adequacy_20261207_r1/audits/data_audit.json

python experiments/r85_gnn_adequacy/verify_dev.py \
  --dev results/r85_graph_equivariant_adequacy_20261207_r1/dev.jsonl \
  --models results/r85_graph_equivariant_adequacy_20261207_r1/models \
  --predictions results/r85_graph_equivariant_adequacy_20261207_r1/dev_predictions \
  --code-lock experiments/r85_gnn_adequacy/code_lock.json \
  --data-audit results/r85_graph_equivariant_adequacy_20261207_r1/audits/data_audit.json \
  --report results/r85_graph_equivariant_adequacy_20261207_r1/audits/independent_dev_audit.json
```

Run this sequence only from the clean, committed preregistration/code-lock revision. The first two commands generate fresh fit/dev data and independently audit it; training is authorized only after that audit passes. The `r84-archive` argument is only read by the independent topology-disjointness audit; R84 labels and model predictions are not training or scoring inputs. The R85 generator exposes no confirmation mode. Any H3 confirmation requires a separate preregistration after the adequacy gate passes.

## Environment

Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, NetworkX 3.7; one CPU thread for model work. The detailed pre-data snapshot is [`environment.json`](environment.json). The mechanics-only CPU projection and limitations are archived in [`results/r85_gnn_mechanics_fixture_20261207_r1`](../../results/r85_gnn_mechanics_fixture_20261207_r1/README.md).
