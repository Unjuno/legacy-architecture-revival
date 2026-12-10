# UP/Tatoeba provenance preflight attempt 002

Date: 2026-12-07. Status: **COMPLETE FOR LABEL-BLIND PROVENANCE LOOKUP; FULL-CORPUS RIGHTS GATE `UNCERTAIN_OR_FAIL`.** No role-label profiling, split construction, model fitting, or evaluation was performed during this provenance attempt. A later, unplanned review of public repository issues exposed 18 issue examples; 17 rights-verified corpus rows and components were quarantined. See the [deviation record](../../../research/R89_UP_ISSUE_EXPOSURE_CONTAINMENT.md) and [containment result](../r89_issue_example_containment_20261207_r1/README.md).

## Protocol and outcome

The pinned UP Git commit/blob, text normalization, Tatoeba language filter, allowed match modes, approval/license/owner criteria, and full-corpus decision gate are in [R89 amendment 001](../../../research/R89_UP_DATA_PROVENANCE_PREFLIGHT.md). The unmatched-only query diagnosis was frozen in [amendment 002](../../../research/R89_UP_DATA_PROVENANCE_AMENDMENT_002.md) before the nine single-query requests. Attempt 002 resumes the preserved 25/378 checkpoint from [attempt 001](../up_gold_sentence_provenance_preflight_20261207_attempt001/README.md); no earlier file was overwritten.

The batched API lookup found 369/378 sentence records. Amendment 002 queried the nine unmatched strings individually and recovered two additional records. Final adjudication covers **371/378** records; all 371 map one-to-one to unique Tatoeba IDs and each has Vietnamese language, an owner, current `CC BY 2.0 FR`, and `is_unapproved=false`. Match modes: 366 punctuation-normalized and five strict-normalized. **Seven sentence records remain unresolved**, so the frozen full-corpus provenance gate does not pass. The 371 mapped rows form only a rights-eligible subset candidate; annotation quality, source-at-annotation-time licensing, split independence, and task adequacy are unestablished. This result does not establish any historical reason that the UP authors lacked source IDs.

The raw sentence text and role columns are absent from result JSON. `provenance.json` retains the original batch outcome; `unmatched_diagnostic.json` retains the nine-query diagnostic; `adjudication.json` combines these without changing either source artifact and carries hashes, source IDs and attribution metadata. The unresolved rows are recorded only by sentence-text hashes. No corpus payload is included.

## Reproduction

The licensed UP source file must be obtained by the researcher and match the pinned blob recorded in the protocol. The bulk query outputs are archived, so the metadata adjudication can be reproduced offline:

```bash
python scripts/adjudicate_up_tatoeba_provenance.py \
  --provenance results/up_gold_sentence_provenance_preflight_20261207_attempt002/provenance.json \
  --diagnostic results/up_gold_sentence_provenance_preflight_20261207_attempt002/unmatched_diagnostic.json \
  --output /tmp/r89-adjudication.json
sha256sum -c results/up_gold_sentence_provenance_preflight_20261207_attempt002/SHA256SUMS
```

To rerun the requests, use the copied `profile_up_tatoeba_provenance.py` and `diagnose_up_tatoeba_unmatched.py` with the licensed input file and official Tatoeba API. Both runners retain hashes and metadata only, not sentence text. The batch runner's completed query artifact reports zero API errors and no saturated/truncated search results.

## Frozen decision / next step

The full 378-record source fails the completeness gate because seven rows remain unresolved. Do not score any model on the full file. Before any use of the 371-row subset, preregister a rights-based row filter, source-family grouping/split audit, label-blind schema/parser validation, task adequacy screen and baseline definitions. Source grouping may use official Tatoeba relation metadata only after a separate frozen protocol. H1/H2/H3 are all `NOT_RUN`.
