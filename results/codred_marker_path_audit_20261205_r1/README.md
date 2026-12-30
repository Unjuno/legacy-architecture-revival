# R33 CodRED train-only candidate audit

**Independent aggregate-profile replay PASS; candidate PARKED for this project's current marker-passing study.** This is a data/source feasibility result, not a model result.

## Registered train-only profile

The pinned author-repository train payload (9,430,185 bytes; Git blob `3c52322a31255ae4bb344032b9600cf30545aa9d`; SHA-256 `cfd34572d3b3ff771aaf6456a884aa6f61da44494d5502a6ea2ba7b6e9185853`) contains 129,548 rows, 19,401 entity-pair keys, 59,118 distinct document IDs, 8,623 positive-label rows, and 120,925 `n/a` rows. The aggregate profile finds 60 pair keys with multiple positive relation labels and 17,618 pair keys represented by multiple document-ID pairs. The original document text is not embedded in this file; rows point to `doc1` and `doc2` IDs. The authors' baseline source confirms the four-field shape `[entity-pair key, doc1, doc2, relation]`.

Two independent implementations verified the byte identity and matched all aggregate profile counts. Neither opened the official dev/test JSON, hidden labels, evidence splits, or any raw Wikipedia dump. No source text or document record is stored here. See `train_profile.json` and `independent_audit.json`.

## Why the candidate is parked

The authors' baseline retrieves actual documents from additional files not contained in `train_dataset.json`. The pinned README points to `wiki_ent_link.jsonl` (HTTP HEAD content-length 53,147,234,462 bytes), `popular_page_ent_link.jsonl` (10,572,781,706 bytes), and `distant_documents.jsonl` (5,125,671,573 bytes). The first two are read by the published document-store setup; the third supports distant-supervision examples. Together they are about 68.8 GB, above the 16 GB free local disk observed for this cycle. The repository also states that `evidence_train/dev/test.json` are not released. A stream-and-subset implementation might reduce stored bytes, but would still require a large raw-text scan and separate rights/provenance work.

More fundamentally, the released training rows are candidate document-ID pairs with relation labels, not sentence-level semantic evidence paths. CodRED's Wikidata predicates and cross-document document pairing do not map to Norvig's KODIAK link inventory or Table 2/3 inference classes. A model on these files would be a generic cross-document relation extractor/marker-passing adaptation, not FAUSTUS. The author's benchmark also includes retrieval over millions of Wikipedia documents, a system boundary that this train-only profile does not reproduce.

For these reasons no model was fitted and no H1/H2/H3 result is claimed. This is a candidate-specific data/mechanism limitation, not evidence against marker passing. Reconsider only with a rights-cleared, compute-bounded document subset and an explicit, source-justified graph compilation contract; otherwise prioritize a fresh task whose released evidence is already accessible and whose semantics match the historical mechanism.

## Reproduction and provenance

The source code and independent verifier were committed before the train JSON was parsed. Reproduce with the commands in [R33 plan](../../../research/R33_CODRED_MARKER_PATH_AUDIT_PLAN.md):

```bash
python scripts/audit_r33_codred_train.py --train /path/to/train_dataset.json \
  --out results/codred_marker_path_audit_20261205_r1/train_profile.json
python scripts/verify_r33_codred_train.py --train /path/to/train_dataset.json \
  --result results/codred_marker_path_audit_20261205_r1/train_profile.json \
  --out results/codred_marker_path_audit_20261205_r1/independent_audit.json
```

The exact source commit is `033c9e9d72a6fd97493aa87948e9509fd0f83e1a`. The repository's MIT license covers code; the paper's §9 describes the Wikipedia CC BY-SA 3.0/GFDL and Wikidata CC0 provenance. No dataset rights are inferred from the repository code license.
