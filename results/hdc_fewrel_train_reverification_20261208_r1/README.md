# FewRel HDC train-only re-verification, r1

Date: 2026-12-08. This is a fresh replay of existing R22–R25 **training split** artifacts using the exact FewRel upstream commit and pinned source hash. It is not a new data split, test/validation evaluation, model training, or confirmatory result.

## Results

- **R22 lexical HDC:** independent source/episode and lexical prediction audit passes. 30 episodes, 885 source instances, 40.533% train-only accuracy; the historical 50% continuation threshold remains unmet.
- **R23 positional/role HDC:** independent replay passes. 120 episodes / 6,000 queries; A 63.183%, B 29.983%, B−A −33.20 pp (10,000-draw 95% CI [−35.733,−30.50]); the registered H1 decision remains FAIL for this representation.
- **R24 MiniLM→HDC:** independent replay passes and matches R57 on all stable report fields. 120 episodes / 6,000 queries / 7,915 examples; A 62.017%, B 74.400%, C 75.983%; H1 +12.383 pp (95% CI [+9.467,+15.250]). Same-feature logistic C/B full-path ratio 1.051× (95% CI [1.046,1.055]); H3 remains FAIL_NARROW. No speed was freshly measured.
- **R25 sparse distillation:** online-path replay passes with the same preserved teacher batch-context divergence: 214/5,590 predictions differ between mixed-batch raw output and deployment batching. Distilled student 36.708% versus deployment teacher 49.911%; difference −13.202 pp (95% CI [−14.275,−12.129]); H2 remains FAIL for accuracy despite the archived 26.262× cold-path speed ratio. Peak RSS remains invalid and excluded.

All R22–R25 archived result-file hashes from R57's fingerprint inventory still match. Exact verifier JSON, commands, environment versions, source receipt and stable-field comparison are preserved here. The 14,298,985-byte licensed CC BY-SA train file was downloaded to `/tmp`, verified against upstream SHA-256 and Git blob ID before parsing, and was deleted after verification and was not copied into the repository. Validation and hidden-test files were not fetched or opened.

## Interpretation boundary

This strengthens reproducibility of the already opened train-only records; it does not create independent scientific replication. R23 is a representation-specific H1 failure; R24 shows an H1 representation gain but no H3 speed advantage; R25 is an H2 accuracy failure. These results do not establish why historical systems underperformed or an overall lightweight architecture win. R0's separate digits re-verification is archived at `hdc_digit_archive_reverification_20261208_r1/`.
