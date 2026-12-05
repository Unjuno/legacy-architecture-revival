# R61 pre-data feasibility and implementation record

**Status: `PRE_DATA_FROZEN`; no generated examples or model outputs exist yet.** The objective is to follow the R18 FAUSTUS-style typed path task with new relation wording, while independently testing H1, H2 and H3. R18 and R19 outcomes were not reopened for model selection; only their frozen template manifests were used by the exact-overlap audit.

## Template audit

- 48 project-authored templates: 12 per directed relation label.
- Split IDs are fixed: train 0–5, development 6–7, confirmation 8–11.
- Normalized exact overlap with R18 and R19 template manifests: 0.
- All new entity names use the `qv` prefix, absent from the R18 generator's name scheme; the independent data verifier will enforce no entity overlap across R61 partitions.
- Confirmation examples have not been generated or accessed.

The machine-readable aggregate is `template_audit.json`; its SHA-256 is in `SHA256SUMS`. It contains hashes and counts only.

## Registered comparisons

- **H1:** MiniLM relation features versus the fixed exact-cue parser, sharing the typed-path executor.
- **H2:** Full MiniLM text-to-answer route versus an attention-free, sparse teacher-probability student; direct sparse supervision is an additional control.
- **H3:** Exact typed-path execution versus a compact four-layer R-GCN on identical gold typed graph/query inputs. A pre-data amendment changed the comparator from raw text to gold graphs so that H3 isolates execution rather than conflating extraction with execution.

The exact development and confirmation gates, metrics, thresholds, input limits, and cost boundaries are in [the registered protocol](../../research/R61_FAUSTUS_R18_LIGHTWEIGHT_TRANSFER_PLAN.md).

## Frozen artifacts and next step

The template manifest, exact-overlap audit code, staged generator, and independent data verifier are committed. The separate development runners, model artifact integrity checks, and independent output replay verifiers are being frozen before any data are generated. Next: commit this runner/verifier set; create train/development data only; independently verify the data; then run the two adequacy screens. Confirmation data are generated only if a complete independent development gate passes.

No H1, H2, H3, accuracy, speed, memory, or efficiency result is claimed by this pre-data record.

## Development data audit (2026-12-05)

The registered generator created 6,000 training stories and 600 development stories only (36,011 and 3,608 fact statements; 12,000 and 1,200 paired queries). An independently implemented structural verifier reports `PASS_R61_DATA_AUDIT`: all outputs match their frozen relation templates, the semantic path labels agree with direct typed reachability, fact/query counts and split template IDs match, all entity names are disjoint, and each relation's fact share is within 3 pp of 25%. No confirmation file was created or opened. No model has been fit yet. See `data_audit_dev.json` and the checksum inventory.
