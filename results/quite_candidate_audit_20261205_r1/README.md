# QUITE candidate audit R50

**CONDITIONAL CANDIDATE; official network-level split claim is not reproduced by the pinned release metadata.** This was a literature and metadata-only review. No example text, ProbLog payload, query, label, answer, checkpoint, validation example or test example was fetched or inspected.

## Candidate fit

QUITE is relevant to lightweight probabilistic graphical models: natural-language categorical-probability premises have corresponding ProbLog programs, and evidence/query pairs have numerical posterior targets. The primary paper studies causal, evidential and explaining-away inference. The structure naturally separates representation extraction from fixed probabilistic execution (H1), offline transfer into an attention-free parser/runtime (H2), and the classical executor from an adequate lightweight neural baseline (H3).

The paper reports 30 subnetworks from 14 original networks, 1,192 numeric and 1,192 WEP premise statements, and 577 evidence/query questions. Its reported table groups 20 network instances as train and 10 as test. Source: Schrader et al. (2024), *QUITE*, EMNLP, pp. 2634–2652, DOI `10.18653/v1/2024.emnlp-main.153`; relevant §§3.2–3.4 and §4.2.

## R50 metadata result

The pinned official release metadata at repository commit `2d5197b867452da937ab9cd44091ec962da8a0b4` has 30 rows: 16 train, 4 validation and 10 test subnetworks; it names 14 original networks. Seven original-network names occur in multiple partitions: six in two splits and one in three. Five names occur in both train and test (ALARM, CHILD, HAILFINDER, HEPAR2 and SACHS). The other cross-split groups include train/validation and validation/test overlaps.

This conflicts with the primary paper's claim that subnetworks derived from the same original BN are assigned to only train or test. It may reflect a release revision or a data/protocol inconsistency. The preregistered criterion therefore **FAILS for using the published split as source-network-disjoint evaluation**. Do not access or tune on official test as a remedy.

## Rights and provenance

- The official repository README and author-maintained Hugging Face card state that the corpus is **CC BY 4.0**; code is AGPL-3.0. The README points to a `LICENSE_CORPUS` file that is absent from the pinned repository tree. Its dataset reader also labels its own code AGPL-3.0. Use neither the repository reader nor its code unless its terms are handled separately; rely on the explicit corpus card/README grant and record the missing referenced file.
- The paper acknowledges permission from bnlearn author Marco Scutari. QUITE's BNMA Phytophthora source is marked CC-BY on the BNMA repository. Primary/official provenance is cited in the research audit.
- This is enough for a conditional train-only feasibility audit, but the released split must not be treated as a clean original-network holdout.

## H/T/D/C/U

- **H:** FAIL — official metadata does not assign each original BN to one partition.
- **T:** Fetch only pinned `Metadata.csv`, verify the Git blob SHA and compute grouped split counts.
- **D:** Fail if any original network spans partitions; 7/14 do.
- **C:** Metadata may reflect a post-paper revision or grouping policy that differs from the paper's description.
- **U:** Whether a useful group-disjoint split can be constructed from the licensed official training subnetwork rows alone; exact supervised target/query counts by group remain unexamined.

## Next step and limits

A new protocol may inspect only official train examples to test whether source-network-grouped train/holdout partitions have enough ProbLog targets and queries for a meaningful experiment. It must ignore official validation/test payloads and keep all rows for any source BN in one side. If the train-only data are too small or incompatible, park QUITE and continue candidate search. R50 itself is not H1/H2/H3 evidence and makes no historical-cause or efficiency claim.

Runner: `scripts/audit_quite_metadata.py`; protocol/review: [`R50`](../../research/R50_QUITE_CANDIDATE_AUDIT.md). Exact source digest, split aggregates and command are in [`profile.json`](profile.json).

```bash
.venv-r40/bin/python scripts/audit_quite_metadata.py --output results/quite_candidate_audit_20261205_r1/profile.json
(cd results/quite_candidate_audit_20261205_r1 && sha256sum -c SHA256SUMS)
```
