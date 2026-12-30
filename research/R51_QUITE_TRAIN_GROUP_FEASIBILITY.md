# R51 QUITE train-only source-network feasibility

Status: **PREREGISTERED TRAIN-PAYLOAD FEASIBILITY AUDIT; CUSTOM TEST GROUPS REMAIN UNOPENED.** R50 found official cross-split source-network overlap. R51 uses only subnetwork payloads marked official `train`, and partitions those payloads by original `network_name` before inspection. It does not fetch official validation/test payloads or the custom heldout-test groups.

## Frozen group assignment

- **Fit/train groups:** ALARM, ASIA, CHILD, HAILFINDER, INSURANCE, MUNIN.
- **Feasibility/validation groups:** SACHS, WATER.
- **Future custom test groups:** DIABETES, HEPAR2. Their official-train subnetwork payloads will not be requested in R51. Any later custom-test access requires frozen models, code, evaluation protocol and a separate review.

All subnetwork payload files are selected only when both `split == train` in pinned metadata and their `network_name` appears in the frozen fit or validation group list. Whole source networks stay within one custom partition. Official `validation` and `test` rows, including subnetwork files from any overlapping source groups, are never fetched.

## H/T/D/C/U

- **H:** The official train subnetwork payloads assigned to the fit and validation source groups contain enough numeric-premise/ProbLog supervision and answerable QE queries for a future H1/H2 study, with consistent premise/evidence target alignment.
- **T:** At pinned QUITE commit `2d5197b867452da937ab9cd44091ec962da8a0b4`, fetch `Metadata.csv`, then only selected official-train JSON files, premise ProbLog files and evidence/query ProbLog files for fit/validation groups. Ignore WEP fields, additional silver QE data, official validation/test rows and DIABETES/HEPAR2 payloads. Save per-network-group aggregates and partition-level content digests; do not save example filenames/IDs, text, state/entity names, individual answers, or ProbLog text. Network names are retained only as the frozen source-group keys.
- **D:** Feasibility PASS only if fit groups provide ≥150 numeric premise targets and ≥100 QE questions, validation groups provide ≥30 numeric premise targets and ≥25 QE questions, premise and QE/ProbLog block counts align at ≥95% in each partition, and all retained numeric answer fields are finite in `[0,1]`. Otherwise preserve the screen and park QUITE for this design. Thresholds are fixed before payload access.
- **C:** Count/alignment feasibility does not validate parser quality, source-network generalization, answer accuracy, statistical power, or resource efficiency. The official split inconsistency remains; the custom holdout is sourced only from rows officially marked train.
- **U:** Group-level query counts, structure/label balance, target block edge cases, and whether heldout DIABETES/HEPAR2 later contain enough queries. Their payload remains unopened.

## Resource and license boundary

No paid model/API or external compute. Do not import the AGPL dataset reader; parse only the pinned CC BY 4.0 official train artifacts with this project's own read-only audit. Record the corpus-license-file inconsistency from R50. No model fitting, answers prediction, benchmark timing, H1/H2/H3 decision, official validation/test access, or custom-test payload access in this cycle.
