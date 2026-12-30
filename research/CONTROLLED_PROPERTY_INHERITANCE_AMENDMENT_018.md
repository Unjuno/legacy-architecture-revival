# Controlled property-inheritance Amendment 018: H1 A/B runner slice mechanics

Registered 2026-12-08 before any registered H1 data generation or outcome analysis. This amendment records implementation mechanics only. It does not change the H1 question, dataset counts, registered seeds, estimator, gate, or acceptance thresholds.

## H / T / D / C / U

- **H:** The frozen finite train-template parser (A) and frozen-encoder BIO head (B) can run from train-only fit worlds through raw fact extraction, the fixed marker executor, and answer output while producing independently replayable prediction, extraction, and full-path timing artifacts. Confirmation must require the exact development gate and load its heads before reading confirmation worlds.
- **T:** On one project-generated seed-11 train world and one development world at scale 16, fit B from train facts only, score A/B, and run all three independent replay tools. Pin and hash-check the public MiniLM revision. No registered dataset, external API, or confirmation content is used.
- **D:** The final mechanics fixture exits `PASS_MECHANICS_ONLY`; prediction replay reports `PASS` for 32 rows, extraction replay integrity reports `PASS` for 48 records, and timing replay reports `PASS` for 2 route records. Exploratory extraction quality is A=0/24 and B=0/24 gold triples; both routes return no correct answers on the 16 development queries. The 0 values are mechanics-fixture outcomes only and do not adjudicate H1.
- **C:** One seed, one world, and one scale cannot estimate registered performance, uncertainty, generalization, cost at scale, or H1. The development templates are deliberately held out from A's exact train-template grammar; B's small single-world fit also cannot support an interpretation of the held-out-template result.
- **U:** The registered A/B route slice still needs exact inventory, learned-artifact/config binding, independent five-seed statistics, resource budget evaluation, and full schema-v2 bundle integration. B's 3-epoch recipe has not been screened for adequate train/dev performance. H1 remains `NOT_RUN`.

## Implementation and replay findings

`scripts/run_controlled_property_h1.py` implements A and B. A uses only the exact two train templates per relation. B uses the pinned frozen `sentence-transformers/all-MiniLM-L6-v2` encoder and a 384→7 affine BIO head; ragged hidden-state/label caches are temporary and removed after fitting. The local weight, tokenizer, and config bytes were verified against their preregistered hashes. Offline cache and fit wall/CPU time plus cache digests are reported separately. The runtime timing records cover tokenization, encoder, BIO decode, graph compile, marker query, and answer output.

The initial smoke attempts are retained in the archive. They exposed two implementation issues before any registered run: malformed regex construction caused A to reject all text, and an unanswerable prediction was emitted as JSON `null`, which the independent prediction verifier correctly rejects. The parser bug was fixed; absent answers are now serialized as an empty string and count as incorrect outcomes. On the successful smoke, the parser's rejection of development-only templates is expected from the frozen A condition; B also extracted no edges in this tiny fit. These exploratory misses remain archived, not hidden.

## Next work

Integrate A/B with the schema-v2 manifest, strict five-seed/scale inventory, fit-artifact/source binding, statistical aggregation, and development gate. Before registered data, run a complete temporary bundle including all required routes and negative confirmation-authorization checks. Then resource-profile the actual registered fit workload and proceed only if it fits the frozen budget. Do not describe this mechanics smoke as an H1 performance result or as evidence about why historical systems failed.
