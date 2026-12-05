# R37 CLUTRR candidate audit

**Decision: PARKED_SOURCE_ASSET_AND_LICENSE_CONSTRAINT.** No CLUTRR AMT template payload, pre-generated data archive, train/dev/test example, or generated story was retrieved or inspected.

## Why it was audited

CLUTRR appears scientifically relevant: Sinha et al. define semi-synthetic kinship stories where a system must extract relations and compose them to infer an unstated relation. The paper explicitly studies held-out paraphrases, rule combinations, longer proof chains, and noise. The paired graph/text construction makes it a plausible input-representation candidate for a fixed relational path executor.

Primary paper: Sinha et al. (2019), *CLUTRR: A Diagnostic Benchmark for Inductive Reasoning from Text*, EMNLP-IJCNLP 2019, DOI [10.18653/v1/D19-1458](https://doi.org/10.18653/v1/D19-1458), arXiv [1908.06177](https://arxiv.org/abs/1908.06177), §§3.1–3.5, pp. 3–6. The paper reports that text NLU systems struggled with linguistic variation while a graph-attention model given symbolic story graphs generalized better (§§1, 4, pp. 1–2, 8–10). It does not test FAUSTUS/Marker Passing or explain a historical AI failure.

## Source and access checks

- Official repository: [`facebookresearch/clutrr`](https://github.com/facebookresearch/clutrr), pinned main commit `d045fae289d3746503677ceed7631c999202501e`.
- The pinned README says “CLUTRR is CC-BY-NC 4.0” and the repository LICENSE is Creative Commons Attribution-NonCommercial 4.0. This conflicts with the project's current publication constraints: the main README states that license terms for this research repository have not been selected and that public visibility does not imply an open-source license; it already lists CLUTRR as not adopted because of NC licensing and unresolved linked-data provenance. We therefore cannot archive third-party CLUTRR-derived examples in the public experiment artifacts under the project's current rights policy.
- The official generator's `setup()` downloads `cleaned_placeholders.zip` from `https://cs.mcgill.ca/~ksinha4/data/cleaned_placeholders.zip` and verifies SHA-256 `ed2264836bb17fe094dc21fe6bb7492b000df520eb86f8e60b8441121f8ff924`. Metadata-only HEAD on 2026-12-05 followed a redirect to `https://koustuvsinha.com//data/cleaned_placeholders.zip`, which returned HTTP 404. The default in-repository synthetic templates remain available in source, but they do not supply the crowd-sourced paraphrase diversity that motivates the representation-transfer hypothesis.
- The official README also links a pre-generated Google Drive archive containing paper datasets. It was not opened because its archive combines train/test scenarios and the data-rights grant for the external file is not independently documented by that link. The third-party Hugging Face card for `CLUTRR/v1` declares `license: unknown`.

The exact pinned source file SHA-256 values, external URL status, and reproduced commands are in [`source_metadata.json`](source_metadata.json); a metadata-only checker is `scripts/audit_clutrr_source_metadata.sh`.

## H/T/D/C/U result

- **H:** Candidate requires rights-clear, reproducible text templates and story/graph/query/target alignment. **Not met** under the project's current publication policy; required AMT asset is also unavailable at the pinned downloader URL.
- **T:** Verify official source/rights, hash the pinned code, inspect the downloader URL with HEAD only. **Completed.** No payload or example accessed.
- **D:** Independent row-level mechanics gate was not run because candidate source/rights gate failed before data access. Result: `PARKED_SOURCE_ASSET_AND_LICENSE_CONSTRAINT`, not a model failure.
- **C:** A separate official pre-generated archive may be recoverable and licensable; its current link does not isolate train-only content or independently state data terms. The repository's built-in synthetic templates might support a different project-authored controlled task but would not validate the paper's paraphrase challenge.
- **U:** No quality metric, representation intervention, execution benchmark, H1/H2/H3, or historical-cause claim was tested.

## Next step

Do not use CLUTRR data or its AMT paraphrases in this public research tree unless the project's license policy and the external data terms are resolved. Continue with a source that has an explicit shareable data license and train annotations suitable for a train-only structural-coverage audit. The overall Legacy Architecture Revival goal remains active.
