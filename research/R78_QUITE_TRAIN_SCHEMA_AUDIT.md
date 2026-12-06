# R78 QUITE numeric-premise train schema audit

Status: **REGISTERED TRAIN-ONLY SCHEMA FEASIBILITY AUDIT; NO MODEL FIT OR PREDICTION.** This follows R56's exploratory development-split feasibility screen. The source is the QUITE authors' pinned 2024 release at commit `2d5197b867452da937ab9cd44091ec962da8a0b4`; the audited corpus grant is stated as CC BY 4.0 in the official README, although its referenced corpus license file is absent from the pinned tree. Do not use the AGPL dataset reader.

## Scope and access boundary

The audit fetches only `numeric-premises` JSON files marked official `train` whose source Bayesian network is in the R56 fit allowlist: ALARM, ASIA, CHILD, INSURANCE, or MUNIN. It does not request WEP premises, evidence/query text, official validation/test, R56's HAILFINDER development group, or reserved DIABETES/HEPAR2. Only aggregate counts, hashes, software/source metadata, and structural histograms may be retained. No raw text, target strings, per-example IDs, variable names, answer values, model outputs, or derived example rows are written.

## H/T/D/C/U

- **H:** The five R56 fit networks provide enough aligned natural-language numeric premises and ProbLog targets, with a sufficiently bounded output grammar, to justify a later representation-transfer experiment over one fixed probabilistic executor.
- **T:** Fetch and checksum pinned official metadata and the allowlisted official-train numeric-premise JSON files. Verify each row has nonempty `input` and `target`; inventory target syntax families using a dependency-free conservative scanner; count exact target-string duplicates, normalized target skeletons after replacing numeric literals and quoted constants, target-token overlap with input, story/history completeness, target length and probability-literal cardinality. Emit aggregates only. This scanner is not a ProbLog parser and does not validate target semantics.
- **D:** Advance to a separate parser-protocol design only if source selection matches all five frozen groups, every row has input/target, at least 95% of targets match the scanner's supported conservative syntax inventory, and at least 100 numeric premise rows remain. Otherwise park this parser path or redesign its representation without touching validation/test. Passing is **schema feasibility only**, not H1/H2/H3.
- **C:** A syntactically regular target grammar may still require difficult semantic coreference, variable/state mapping, CPT grouping, polarity, and history resolution; a token-overlap score is not parsing accuracy. The output may also be network-specific and fail on held-out BN vocabulary.
- **U:** Five source networks and eight official-train subnetworks are a small training basis; target family coverage may be low; probability values may be rounded in text; the benchmark's historical train/test metadata discrepancy remains. This audit says nothing about held-out answer quality, exact inference complexity, runtime, or historical failure causes.

## Provenance and continuation

Primary source: Schrader et al. (2024), *QUITE: Quantifying Uncertainty in Natural Language Text in Bayesian Reasoning Scenarios*, EMNLP 2024, DOI `10.18653/v1/2024.emnlp-main.153`, arXiv `2410.10449`, especially §§3.1–3.5 and 4.2. It describes natural-language numeric CPT premises paired with ProbLog programs and evidence/query pairs, and reports that premise parsing was the main error source in its oracle experiment. The official README documents the dataset fields and CC BY 4.0 claim; R50 documents that the referenced separate corpus license file is absent. Existing source-group allocation and sentinel boundary are in [R56](R56_QUITE_SENTINEL_AWARE_GROUP_FEASIBILITY.md); R51's original `[0,1]` feasibility failure remains preserved.

If the audit passes, next freeze a separate H1/H2 parser and fixed ProbLog inference protocol before reading HAILFINDER examples for any model score. H1, H2, and H3 must be registered and adjudicated separately. No confirmation payload may be requested until a preregistered development gate passes and its scorer is committed.
