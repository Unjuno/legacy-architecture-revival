# R63 H3 graph-aware comparator development

Status: **DEVELOPMENT_ONLY_ADEQUACY_PASS; NO H3 RESULT.**

## Question and frozen candidate

After the one-hidden-layer MLP overfit train examples and failed its held-out adequacy gate, this separately preregistered train-only study assessed a small two-layer relation-aware GNN. It is an H3 comparator candidate, not the revived architecture being claimed as successful.

The model has two relation-specific message-passing layers of width 16, query source/target marker channels, a 32-unit readout, no attention and no pretrained parameters. It was fit for exactly 100 epochs using Adam (lr 0.005), batch 256, one CPU thread, seeds 11/23/37. Training used only 9,600 rows of the approved R63-v5 train corpus. The locked 2,400-row held-out partition was balanced at 50 rows in each of 48 schema × orientation cells. The 4,800 held-out queries were not used in fitting.

## Result

All three seeds achieved 100.000% query accuracy on the held-out train partition; cluster mean and minimum are also 100% for every seed. The registered adequacy gate (mean ≥95%, every seed ≥90%) passes. Fit time was 21.93 s, 21.56 s, and 21.57 s for seeds 11, 23, and 37, respectively, on a single CPU thread. Independent replay passes with zero errors.

This is candidate-development evidence on one generated training corpus only. It is not confirmation performance, an H3 comparison, or an efficiency result. Do not score the retired run-001 H3-v1 confirmation corpus. A fresh H3 preregistration and new confirmation seed are required before any marker-vs-RGCN scoring.

## Reproduction

Use the installed Python environment with Torch 2.10.0+cpu and NumPy 2.5.5:

    python experiments/r63_text_to_graph/develop_h3_graph_comparator_v1.py --train results/r63_train_feasibility_20261205_r5/train.jsonl --output-dir results/r63_h3_graph_comparator_development_20261205_r1/reproduction

    python scripts/verify_r63_h3_graph_comparator_development.py --train results/r63_train_feasibility_20261205_r5/train.jsonl --run-dir results/r63_h3_graph_comparator_development_20261205_r1/reproduction --report results/r63_h3_graph_comparator_development_20261205_r1/reproduction/independent_verification.json

CPU model unavailable. Raw held-out predictions, deterministic split membership, model state dictionaries, metrics, metadata and independent replay are preserved in run_001/. Checksums are in run_001/SHA256SUMS.txt.
