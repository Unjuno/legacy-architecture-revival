# R87 symbolic-cue task design gate (A-v1)

Status: **REJECT THIS H1 TASK BEFORE DATA GENERATION. H1/H2/H3 NOT_RUN.** The A-v1 rule baseline reached 72/72 exact directed edges on the complete 72-template manifest (100% relation, direction, and exact-edge accuracy). It only uses the authored relation-cue and reverse-construction lexicons in `baseline_a.py`; it does not inspect the template manifest at inference or use labels.

Every proposed benchmark statement is rendered by replacing `{a}` and `{b}` in one of these 72 exact templates. The substitutions change entity IDs but do not change A's cue text or argument-order cues. Therefore, for every row the current generator could produce, A's predicted edge equals the gold edge. With a fixed graph reasoner and shared sidecar, its final answer would match the ideal-graph O route on every generated query, so the registered development requirement `A < 99.5%` is structurally impossible. No training/development/confirmation rows were generated, no model inference was run, and no H1 result is claimed.

This is a task-design ceiling finding, not evidence that modern representations cannot improve FAUSTUS or that the historical architecture failed. The R87 controlled grammar is rejected as an H1 benchmark because it makes the classical relation extractor perfect by construction. A future FAUSTUS H1 task needs independently sourced natural language and gold semantic links/decisions with reuse rights, or a preregistered formal construction where the cue baseline cannot simply decode the fixed grammar.

Reproduce:

```bash
python scripts/audit_r87_cue_baseline.py
```

The full 72-template row-level diagnostic is `template_audit.json`; `source_hashes.json` binds the cue rules, templates, and audit script. The earlier A-v0 iteration remains in the separate r1 archive and is not overwritten.
