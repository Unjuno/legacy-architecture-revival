# R19 FAUSTUS MiniLM H1 validation outcome

## Status

**`FAIL_R19_VALIDATION_ADEQUACY`; confirmatory H1 `NOT_RUN`; test data were not generated.** The independent audit passed with zero mismatches, reproducing all embeddings, refitting all B/F heads, and independently checking every relation prediction, graph edge, and target answer. The fixed validation gate failed, so the registered protocol forbade opening a test split. This is a candidate/task validation result, not a confirmatory H1 test or evidence of a general MiniLM/FAUSTUS limitation.

## Registered question and task

R19 asked whether frozen MiniLM sentence vectors plus a linear head (B) can improve a fixed partial FAUSTUS Figure-8/Table-3 mechanism over broad source-informed lexical rules (A), on project-authored held-out primitive-link paraphrases. F is a word/character TF-IDF logistic control; O passes gold typed links through the same mechanism. The full plan, pre-data amendments, sentence manifest, semantic review, implementation, and run instructions are linked from [`experiments/faustus_r19/README.md`](../../experiments/faustus_r19/README.md) and [`R19 plan`](../../research/R19_FAUSTUS_MINILM_H1_PLAN.md).

Only the 1,600 training sentences, 800 family-6 validation relation sentences, and 405 validation graph queries were generated. The graph queries cover 3 graph seeds, 3 query classes, and all 9 prefix/suffix depth cells. Eight primitive relations are evaluated in the separate 800-item relation set. No family-7 test statements or test graph queries exist in this archive.

## Fixed validation criteria and result

The preregistered validation gate required every B seed to reach edge micro-F1 ≥0.90, macro-F1 ≥0.85, target accuracy ≥0.85, convergence, O target accuracy 1.0, and a clean independent audit.

| Group | Relation accuracy | Relation micro-F1 | Relation macro-F1 | Graph target accuracy | Positive target accuracy |
|---|---:|---:|---:|---:|---:|
| A broad lexical rules | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| B MiniLM, each of 3 seeds | 0.6863 | 0.6863 | 0.6126 | 0.6741 | 0.0222 |
| F sparse TF-IDF, each of 3 seeds | 0.8750 | 0.8750 | 0.8333 | 0.8741 | 0.6222 |
| O gold typed graph | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |

All three B heads converge, but fail the absolute accuracy/F1 gate. All three F heads also fall short of the gate. A reaches ceiling on this controlled authored task, so the planned B-over-A claim is not supported here. Since validation failed, there is no H1 PASS/FAIL test statistic or test confidence interval; confirmatory H1 is **NOT_RUN**.

The relation confusion audit shows the main B errors are systematic: all 100 F (“filler”) validation items are labeled C, all 100 identity (`=`) items are labeled `#`; I is distributed across I/D/C/#, while S, C and # are recovered perfectly. The F control also maps all F items to C, but otherwise performs substantially better. On graph queries, B is perfect on both negative classes and almost entirely misses positive cases. That localizes the observed failure to extraction of several edge labels needed to construct positive paths; O's 100% indicates no detected failure of the fixed executor on these validation inputs.

## Resource observations and limits

The run used the pinned quantized ONNX MiniLM CPU asset and one thread. On this 5-logical-CPU x86_64 Linux host, R19 train, validation, and graph-evaluation feature extraction took 40.17 s, 20.08 s, and 118.84 s respectively; all feature extraction took 179.24 s. Peak runner RSS was 464,536 KiB. The separate executor timing covers graph compilation and fixed mechanism calls after labels are available; it excludes encoding and should not be used as an end-to-end speed claim. This cycle was gated on quality, and no matched teacher or deployable lightweight path comparison was made.

The task uses project-authored short templates, nonce-like abstract entities, and supplied directed argument spans. A's perfect score therefore demonstrates that these validation forms expose cues covered by the frozen rule bank; it says nothing about natural language or historical FAUSTUS performance. The run does not test H2, H3, OOD transfer, argument extraction, full FAUSTUS/KODIAK, energy, or historical causation.

## H / T / D / C / U record

| Item | R19 record |
|---|---|
| H | MiniLM plus a linear head improves held-out primitive-link extraction and fixed FAUSTUS target answers over preregistered broad rules. |
| T | 1,600 train statements, 800 validation relation statements, 405 validation graph queries; three model seeds; independent replay/refit; family-7 test gated. |
| D | `FAIL_R19_VALIDATION_ADEQUACY`: B fails required validation F1/target floors; test remains ungenerated; confirmatory H1 `NOT_RUN`. |
| C | Broad pretrained MiniLM may not align to this eight-way ontology; label meanings overlap (C/F; identity/distinctness); F/A exploit transparent lexical cues; graph targets amplify extraction errors. These are plausible explanations, not causally isolated. |
| U | Only one generated task and one paraphrase validation family; no human data, OOD confirmation, full text understanding, end-to-end quality/cost comparison, or historical-cause evidence. |

## Reproduction and preserved files

Run the exact locked environment in `environment/` with the committed code and inputs in this directory. The model weights remain external and must match `experiments/r18_minilm_h1/model_manifest_v1.json` (every asset hash was verified before this run). Instructions are in [`experiment README`](../../experiments/faustus_r19/README.md). Verify archive files with `sha256sum -c results/faustus_r19_minilm_h1_20261205_r1/sha256sums.txt` from the repository root.

The overall research program remains active. Next, avoid tuning these viewed inputs. Pursue a materially distinct relation representation or a rights-cleared natural-text task with adequate annotation/teacher controls, then independently preregister H1, H2, and H3 as separate questions.
