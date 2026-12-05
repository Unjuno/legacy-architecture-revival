# R64 role-conditioned representation H1

## Result

**H1: FAIL; independent replay: PASS (0 errors, 4,800 clusters).** This is one preregistered synthetic development result, not evidence that historical methods failed for representation reasons and not an H2 transfer or H3 architecture comparison.

The ideal-structure control O reached 100%, so the frozen graph/rule/query executor and generated labels were adequate. The candidate role-conditioned MiniLM system C reached 50.563% exact answer accuracy and 0.112 8-way edge macro-F1, missing the registered 90% and 0.85 gates by a wide margin. The cue baseline A reached 68.906%; pooled MiniLM B reached 61.865%; sparse lexical F reached 72.188%.

| System | Exact query accuracy | Edge exact accuracy | 8-way edge macro-F1 | p50 ms/cluster | p95 ms/cluster |
|---|---:|---:|---:|---:|---:|
| A — cue parser | 68.906% | 62.589% | 0.371 | 0.070 | 0.091 |
| B — pooled MiniLM + linear heads | 61.865% | 50.133% | 0.380 | 82.881–86.019 | 100.437–125.888 |
| C — role-conditioned MiniLM + NONE contrast | 50.563% | 12.414% | 0.112 | 167.486–213.402 | 206.715–253.915 |
| F — sparse word/character TF-IDF + linear heads | 72.188% | 68.956% | 0.571 | 4.818–5.337 | 6.869–10.792 |
| O — gold facts diagnostic | 100.000% | — | — | 0.010 | 0.014 |

C−A exact-answer difference is −18.344 percentage points (paired cluster-bootstrap 95% percentile CI [−19.042, −17.635]); C−B is −11.302 pp [−11.927, −10.667]; C−F is −21.625 pp [−22.333, −20.906]. The quality result rejects this frozen role-marker/NONE construction on this task. It does not reject all possible learned representations or classical mechanisms.

Timing is descriptive and single-process, batch 1, on one host; each route includes its full registered text preprocessing/encoder (where applicable), classifier, graph construction, rule/query parsing, execution and output. CPU model/governor was unavailable. This measurement is not a backend-neutral architecture claim. C is slower than A and F because it invokes the MiniLM encoder twice per fact. Shared process peak RSS was 2,416,488 KiB and is not attributable to a serving route; route-specific memory and energy were not measured. Offline encoding and head-fit times are recorded in `metrics.json`. The three fixed seeds yield identical predictions and scores, so seed variability is not evidence of independent data replication.

## Registered hypothesis ledger

- **H:** frozen candidate-role-conditioned MiniLM improves exact relation/direction answers over A on new held-out template lineages with the same fixed executor.
- **T:** 4,800 generated clusters, 9,600 queries, templates 16–19; three fixed seeds; compare A/B/C/F/O; 10,000 paired-cluster bootstrap resamples.
- **D:** O=100%, C≥90% answer accuracy, C−A≥3 pp with 95% lower bound >0, and C edge macro-F1≥0.85. **Decision: FAIL** (O gate passes; all C quality/effect gates fail).
- **C:** role markers may not be reliably interpreted; NONE contrast may over-abstain; lexical cues may encode the formal task better than frozen semantic features. The observed F>A>C ordering is consistent with this alternative.
- **U:** one generated task and one encoder; four held-out template IDs; one primary template reviewer and no independent human agreement; no real-world input, broad OOD, confirmation set, energy measurement, or evidence about historical causes. Repeated runs share the same generated corpus and must not be treated as independent replication.

## Reproduction and provenance

Repository root: `https://github.com/Unjuno/legacy-architecture-revival`, branch `codex/legacy-architecture-revival-r1`. The protocol was registered before generating/scoring the R64 data in [the plan](../../../research/R64_ROLE_CONDITIONED_REPRESENTATION_H1_PLAN.md). Dataset audit: [verification.json](../verification.json). Development corpus SHA-256: `ddb1fe67d724d0b51b4b86510eb7cf1b3a150a7c6472ddc5806065f8902b4c20`; train SHA-256: `056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777`.

Pinned encoder: `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, ONNX SHA-256 `b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21`; tokenizer SHA-256 `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037`. Apache-2.0 model. Environment: Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, ONNX Runtime 1.32.0, tokenizers 0.23.3; Linux x86_64, five reported CPUs, CPU model unavailable. No paid API or external compute used.

With the registered dependencies and the pinned ONNX/tokenizer files available locally, run from the repository root:

```bash
python scripts/verify_r64_development_v1.py \
  --train results/r63_train_feasibility_20261205_r5/train.jsonl \
  --r63-dev results/r63_development_h1_20261205_r1/development.jsonl \
  --r63-confirmation results/r63_h3_marker_rgcn_20261205_r1/confirmation.jsonl \
  --development results/r64_role_conditioned_h1_20261205_r1/development.jsonl \
  --report /tmp/r64-data-audit.json

python experiments/r63_text_to_graph/run_r64_h1_v1.py \
  --train results/r63_train_feasibility_20261205_r5/train.jsonl \
  --development results/r64_role_conditioned_h1_20261205_r1/development.jsonl \
  --model-dir /path/to/pinned-minilm-onnx \
  --output-dir /tmp/r64-run

python scripts/verify_r64_h1_v1.py \
  --train results/r63_train_feasibility_20261205_r5/train.jsonl \
  --development results/r64_role_conditioned_h1_20261205_r1/development.jsonl \
  --run /tmp/r64-run --report /tmp/r64-replay.json \
  --model-dir /path/to/pinned-minilm-onnx
```

The experiment output contains all per-cluster predictions (including O), fitted heads/vectorizers, aggregate metrics, environment metadata, all 10,000 paired-cluster bootstrap draws for C−A/C−B/C−F, and independent replay. `SHA256SUMS.txt` records archived run artifacts; `DATA_SHA256SUMS.txt` records the data and source inputs; `ATTEMPT_SHA256SUMS.txt` records the preserved failed/incomplete attempts. `protocol_provenance.json` pins the exact pre-score protocol commit and its hash separately from later append-only correction notes. Runs 001–005 and the workspace-loss/correction history are preserved as attempt records; only run 006 is the authoritative complete result. The original local model cache is not redistributed; fetch the exact pinned public files and verify the hashes above. Bootstrap arrays can be regenerated with `python scripts/export_r64_bootstrap_draws.py --metrics results/r64_role_conditioned_h1_20261205_r1/run_006/metrics.json --output /tmp/r64-bootstrap-draws.json`.

## Interpretation and next work

R64 answers a narrow H1 question negatively: this role-conditioned frozen MiniLM representation does not rescue direction extraction for the current marker-passing executor. The implementation cost also shows no efficiency advantage when a large encoder remains on the runtime path. Next, continue the program with a separately preregistered H2 structured-transfer test that removes the encoder from serving, and retain a simple sparse/linear comparator; do not tune against this opened R64 development corpus. Overall research goal remains **ACTIVE**.
