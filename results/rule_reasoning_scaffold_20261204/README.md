# R3 synthetic scaffold mechanics run

Status: **PASS_MECHANICS_ONLY** (2026-12-04). This is not an H1, H2, or H3 experiment.

The deterministic positive-Horn closure engine and an independently written fixed-point evaluator agreed on five hand-built fixtures and every generated theory in a 72-theory scaffold (40 train / 12 validation / 20 test). Deterministic parser A recovered the exact gold facts, rule schemas and queries in all 72. Theory IDs were disjoint across splits, and the split-specific paraphrase-family check passed. The verifier writes the exact project-generated text, facts, rules, query and label into [`sample_manifest.json`](sample_manifest.json), with its digest and runtime metadata in [`mechanics_summary.json`](mechanics_summary.json).

Reproduce from repository root:

```bash
python scripts/verify_rule_reasoning.py
```

The generator, engine, verifier and generated corpus are project-authored and synthetic. The paraphrase families are highly restricted, and this run does not measure a learned parser, a modern teacher, a student, natural-language inference, reasoning quality beyond the mechanics contract, runtime performance, or historical causation. In particular, **do not treat the split-specific template check as evidence of held-out paraphrase generalization**; it only confirms that separate strings are emitted and that the hand-coded parser covers them. A proper family-held-out learning evaluation and H1/H2 baselines remain NOT_RUN.
