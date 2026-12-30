# R18 MiniLM relation representation H1 result

## Status

**H1_PASS on the preregistered project-generated synthetic task.** The test predictions were independently reproduced with zero mismatches, including replay of all embeddings, refitting of all three classifier heads, and recomputation of the fixed path executor answers. This result is limited to representation quality for a fixed typed-edge executor. H2, H3, complete-path efficiency, real-text generalization, and historical failure causes were not tested.

## Question and protocol

The registered question was whether modern pretrained sentence embeddings plus a small linear relation head can improve a fixed classical typed-path execution mechanism when relation templates are held out. R18 compares:

* **A:** a frozen exact-cue pattern parser;
* **B:** frozen quantized MiniLM embeddings plus a fitted multinomial logistic head (three training seeds: 17, 23, 41);
* **O:** gold relation labels, a diagnostic ceiling only;
* the same fixed labeled-edge, typed path-existence executor for all groups.

The data are project-generated, with nonce entity identifiers, four relation types, 4–8 facts per story, held-out relation templates, and two fixed queries per story (one positive and one disconnected negative). There are 4,000 train stories, 200 validation stories, and 1,000 test stories in 10 independently seeded clusters. The full preregistration, implementation amendment, semantic review, source audit, and frozen manifests are linked from [the experiment README](../../experiments/r18_minilm_h1/README.md) and [the plan](../../research/R18_MINILM_RELATION_REPRESENTATION_PLAN.md).

The validation adequacy criteria were met and an independent validation audit passed before the test was opened. Test scoring used the hash-bound gate at `validation_attempt_001/test_gate.json`. The test was scored once. Its input hash is `9d324d1d59e0b029d9b3c26563681bec0ec6e9c8c2d555510836944c7a80ee24`; train hash is `ee160870d252597e21bc2a3358beed33e0a4855379956dc80276f208330ea035`.

## Confirmatory test result

| Measure | A exact parser | B seed 17 | B seed 23 | B seed 41 | O gold labels |
|---|---:|---:|---:|---:|---:|
| Relation macro F1 | 0.6649 | 0.9965 | 0.9970 | 0.9970 | 1.0000 |
| Exact graph accuracy | 0.019 | 0.979 | 0.982 | 0.982 | 1.000 |
| Two-query story answer accuracy | 0.5660 | 0.9945 | 0.9950 | 0.9955 | 1.000 |

Across the 2,000 fixed test queries, the mean B answer accuracy was 0.9950, versus 0.5660 for A. The paired B-minus-A accuracy difference was **0.4290**; a 10,000-resample bootstrap over the 10 test seed clusters gave a percentile 95% CI of **[0.4178, 0.4390]** (bootstrap seed 20261209). The gold-label executor scored 1.000. All heads converged. The independent audit reports `H1_PASS`, zero prediction mismatches, and embedding replay within rtol 1e-5 / atol 1e-6.

Validation metrics and the independent audit are preserved in `validation_attempt_001/`. Test metrics, per-story predictions, fitted parameters/features, and the independent test audit are preserved in `test_attempt_001/`. The raw generated splits and their manifest are under `data/`; test JSONL is retained unchanged.

## Cost observed in this run

The complete online feature-building plus graph/executor path was **not benchmarked against a teacher model**; B's sentence embeddings were precomputed offline before graph execution. This experiment therefore supports no 2x end-to-end speed claim.

On the recorded 5-logical-CPU x86_64 Linux host, the single-threaded quantized ONNX feature builder took 599.07 s to embed 23,908 train facts and 149.09 s to embed 5,996 test facts. Test tokenization took 0.293 s; all three linear-head fits together took 1.595 s. Test graph/path execution took 0.00369–0.00392 s per seed over 2,000 queries; that is executor-only time and excludes sentence encoding, parsing, and graph construction. Peak runner RSS was 565,780 KiB. The quantized ONNX artifact is 23,046,789 bytes (LFS SHA-256 `b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21`); the three linear heads and runtime dependencies were not compared against a same-task teacher or modern lightweight neural baseline. Offline extraction cost, online full-path latency, storage, and amortization must be evaluated together in a future H2/H3 study.

Environment and exact package versions are in `environment/`. Dependencies are hash-locked in [`experiments/r18_minilm_h1/requirements-lock.txt`](../../experiments/r18_minilm_h1/requirements-lock.txt). Reproduction commands and the immutable model revision are in the experiment README. Model weights are not duplicated in this archive; they must match the pinned manifest and artifact hashes.

## Interpretation and limitations

This is positive evidence for **H1 on a narrow generated relation task**: changing the relation representation while retaining the same path executor substantially improves held-out-template graph and query accuracy. It does not prove that historical architecture failures were caused by representation limitations. The task is synthetic, project-authored, short (four templates per relation, with two held-out forms), and uses a fixed source-target ordering; the MiniLM checkpoint has broad prior exposure to relation-like language. Nonce entities prevent exact example overlap but do not eliminate semantic familiarity or generator regularities. No real corpus, ambiguity, adversarial syntax, long document, or out-of-generator distribution was evaluated.

The task does not test a realistic high-performance teacher model in the inference path. A is an intentionally limited cue-pattern baseline that covers only two of four evaluation templates; its low score is not evidence that neural models are generally needed. The O group is an oracle diagnostic, not deployable performance. B's offline encoder is a Transformer and its cost is substantial on this CPU; the classical path executor by itself is fast, but the full text-to-answer system has not been shown to beat a teacher or lightweight neural baseline in latency, memory, or energy. Therefore H2 and H3 remain NOT_TESTED and the overall research goal remains active.

## Hypothesis register

| Item | Record |
|---|---|
| H | With the fixed typed-edge executor and fixed queries, modern offline representations improve held-out-template exact path answers over the frozen parser while meeting the preregistered B accuracy floor. |
| T | 4,000 train, 200 validation, 1,000 blind generated test stories; three classifier seeds; independent feature replay/refit; paired seed-cluster bootstrap. |
| D | PASS if B >= 0.95 accuracy, B−A >= 0.05 with 95% cluster-bootstrap lower bound > 0, O=1.0, candidate gate passed before test, and independent audit passes. Observed: PASS. |
| C | Template/generator regularity, broad semantic familiarity in pretrained MiniLM, narrow parser coverage, and synthetic-only distribution could explain the observed advantage. |
| U | No real-text confirmation; only ten test seed clusters; no matched teacher/lightweight baseline or end-to-end timing; no historical causal evidence. |

## Checksums and reproduction

All files in this archive except `sha256sums.txt` are listed with SHA-256 in `sha256sums.txt`. Verify with `sha256sum -c results/r18_minilm_h1_20261204_r1/sha256sums.txt` from the repository root. See [the experiment README](../../experiments/r18_minilm_h1/README.md) for the locked environment, gate, runner, and independent verifier commands.
