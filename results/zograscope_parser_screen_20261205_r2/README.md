# R27 train-only lexical parser screen r2

Status: **PASS_INDEPENDENT_FOLD_AND_OUTPUT_AUDIT; feasibility screen only**. This is not a confirmatory or blind evaluation. Only the pinned official `zograscope_train_v1.csv` was read. No official validation, IID/compositional/length test, or Pole graph dump was accessed.

## Scope and protocol deviation

The screen predicts a value-stripped, schema-preserving Cypher AST skeleton from raw `nl`. It does not recover entity values or execute queries. The lexical linear model is a one-state-per-label weighted-acceptor-compatible proxy, not a general semantic WFST. H1 and H2 were not run; H3 was not run because no MLP comparator was fit in this attempt.

The registered plan requested fold membership hashes. The runner also archived source row IDs for fold reconstruction. These are public train-row identifiers and no raw NL/Cypher text was archived, but this is a protocol deviation. It is recorded rather than silently removed. Future runs should use an independently auditable, privacy-minimizing membership representation.

## Results

| Seed | Train rows | Validation rows | Eligible classes | Macro exact | Micro exact |
|---:|---:|---:|---:|---:|---:|
| 17 | 1,946 | 959 | 400 | 72.06% | 72.37% |
| 23 | 1,950 | 955 | 400 | 73.23% | 72.98% |
| 29 | 1,941 | 964 | 400 | 72.67% | 73.13% |

The runner uses a 65,536-dimensional word unigram/bigram hashing vectorizer and scikit-learn SGD multinomial logistic loss. This accuracy is only a baseline feasibility result. No confidence interval is claimed here; per-query-group bootstrap and a stronger comparator are required for H3 decisions.

## Audit

The independent audit reports PASS for all seeds: zero exact raw-query group overlap, zero repeated-NL overlap, zero validation labels without training support, and zero predicted-skeleton hash mismatches. Validation covers 400 classes per seed. Predictions are stored as row IDs, class IDs and skeleton SHA-256 hashes, without raw input text.

The train CSV SHA-256 is `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`; Git blob `f126b8ad663ca81c37547650efad99247a4288ce`. Runner commit: `444938b4ef4b0c1c6d5ecd9e433a5b0247881179`. Environment: Python 3.12; PyTorch 2.6 CPU environment, scikit-learn 1.6.1, NumPy 2.5.5, SciPy CSR, one CPU thread. Host and raw outputs are in `run_manifest.json`; file checksums are listed below.

## H/T/D/C/U disposition

- **H:** A simple lexical label scorer can predict many value-stripped skeletons on within-label held-out query groups. The observed screen is 72–73% exact; this neither supports nor refutes H1/H2/H3.
- **T:** Frozen runner on three deterministic query-group folds; independent parser-based label and prediction audit.
- **D:** The screen is operationally usable (all three independent audits pass), but it does not meet the preregistered H3 comparator test because the MLP was not run. No hypothesis is marked PASS.
- **C:** Leakage-free interpolation within already seen output skeletons can yield high accuracy without learning compositional semantics. The value-stripped target is simpler than complete query prediction.
- **U:** Train-only, previously inspected source; no held-out official split, entity-value recovery, graph execution, energy, fresh-process memory, or full path latency. CPU timings in the manifest cover matrix-only model calls and must not be treated as deployment speed.

## Files

- `folds.json`: exact train/validation source row ID membership (protocol deviation noted above), hashes and counts.
- `predictions.jsonl`: per-validation row, gold/predicted class IDs and target hashes; no text.
- `run_manifest.json`: metrics, runner/config hashes, environment and access boundary.
- `independent_audit.json`: independent fold/prediction replay.
- `SHA256SUMS`: integrity hashes.
