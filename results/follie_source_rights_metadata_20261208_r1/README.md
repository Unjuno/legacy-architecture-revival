# FOLLIE upstream rights metadata screen

**Outcome: RIGHTS SCOPE UNRESOLVED; DO NOT ACCESS PAYLOAD.** On 2026-12-08, the Hugging Face dataset API's uploader-provided card metadata was inspected at pinned revisions for the four identified HF source mirrors and the composite FOLLIE release. No dataset rows, files, or examples were requested.

| Component | Pinned HF revision | Card license metadata | What this establishes |
|---|---|---|---|
| DACCORD contradictions | `d1f8bf436c0ed19e72ffd7cba37ac8945e176660` | BSD-2-Clause | Metadata only; unclear whether uploader intended this for source sentences, labels, or code. |
| GQNLI-FR | `5172626f7684781fd57f4902035f83ff3e9a46d8` | CC BY 4.0 | Uploader metadata; upstream rights chain still requires confirmation. |
| RTE3-FR | `435d7a223f1cf06786cbd679af6dd486394666c4` | CC BY 4.0 | Uploader metadata; upstream rights chain still requires confirmation. |
| SICK-FR | `bd3072e2a527be0663500c81e02d5572806eac52` | CC BY-NC-SA 4.0 | Uploader metadata consistent with the stated FOLLIE composite license; still not an independent chain-of-title review. |
| FOLLIE composite | `7fdca9873c0e988b08a4f426c70209cc9aef018b` | CC BY-NC-SA 4.0 | Uploader metadata for the composite release; does not settle each upstream corpus. |

FraCaS-FR's source paper states CC BY-NC-SA for its French resource. XNLI-FR's official page points to the XNLI paper for details; the paper/resource license specifically covering French translated dev/test rows was not resolved in this screen. The 2024 French NLI paper's proceedings copyright is not treated as a dataset license. The GitHub root BSD-2-Clause labels for FOLLIE/GQNLI/RTE3 likewise are not assumed to license corpus content.

Because FOLLIE pools source corpora with different or unresolved license metadata and includes derived sentence text, a public card field or arithmetic split match is insufficient to authorize this research's intended use. No payload access, training, or evaluation is authorized by this audit. Candidate remains parked before data access. To reconsider, obtain authoritative, exact-file rights statements from upstream maintainers/source terms, especially DACCORD and XNLI-FR, and verify that the permitted use covers derived formulas, analysis, and publication of required reproducibility artifacts.

## Reproduction

```sh
python scripts/audit_follie_rights_metadata.py \
  --output /tmp/follie_source_rights.json
```

This checker reads only Hugging Face API card metadata and refuses overwrite. Because the observation timestamp changes on each run, compare dataset IDs, pinned revisions, card license fields, visibility, and limitations rather than expecting a byte-identical JSON file. The stored output is [`upstream_card_metadata.json`](upstream_card_metadata.json); SHA-256 values are in [`SHA256SUMS`](SHA256SUMS). See the broader [FOLLIE candidate audit](../../research/FOLLIE_FRENCH_NL_FOL_CANDIDATE_AUDIT_20261208.md).
