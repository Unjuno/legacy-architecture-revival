# RAMS 1.0c scorer and graph-contract audit — 2026-12-08

Status: **PASS for data-free schema/scorer mechanics; H1/H2/H3 NOT_RUN; no RAMS JSONL row read.** This is a pre-preregistration feasibility audit, not an experiment result or authorization to train/score.

## H / T / D / C / U

- **H:** The documented RAMS event-role fields can be represented by a minimal directed typed-edge store and queried exactly, and the current official scorer's triple counting and optional type-constrained decoding can be independently replayed without using any dataset examples.
- **T:** Implement inclusive token spans, event identity (trigger span + event type), role-labelled filler edges and a keyed query. Validate it on hand-authored cases; inspect only the official archive inventory, licensing metadata, and scorer source; replay the scorer on project-authored synthetic records.
- **D:** Pass if the graph contract preserves exact directed event-role triples, treats exact duplicates as one graph fact by explicit project convention, returns all matching fillers or empty, and the official scorer reproduces analytically calculated precision/recall/F1 both with and without type constraints on the fabricated fixture.
- **C:** A fixed dictionary lookup is an executor contract only; it does not test text representation acquisition, event inference, or marker passing. Fixture agreement does not establish that the official scorer is appropriate for every task metric or that the task is sufficiently informative for H1.
- **U:** No data JSONL opened; no train/dev/test content, split IDs, ontology rows, or sample record was inspected. Package integrity is hash-pinned locally for this audit, but no independent release signature exists. Source text is third-party copyrighted; the official authors disclaim ownership and provide takedown terms.

## Result

**`PASS_DATA_FREE_MECHANICS_ONLY`.** The schema verifier passes eight project-authored assertions covering inclusive-span rejection, exact event/role lookup, multiple roles and events, missing keys, deduplication and canonical triples. The current official RAMS 1.0c scorer passes a separate fabricated fixture: unconstrained P/R/F1 = 33.3333/50/40; constrained P/R/F1 = 50/50/50. The metric values match the duplicate-link and wrong-filler counts calculated from the fixture. Type constraints rank predictions by confidence and retain at most the role multiplicities in the ontology. No learned model or benchmark outcome was produced.

### What the official scorer actually does

- Exact event-span, argument-span and role triples are compared as multisets (`Counter`); duplicate predictions therefore add false positives.
- Prediction records use one event-prediction list with inclusive token offsets. Constrained decoding is off unless `--type_constrained_decoding` / `-cd` is supplied; when enabled, predictions are confidence-ranked and clipped by the event-type role-count table.
- The official reader asserts one trigger and one trigger type, consistent with the published RAMS per-instance setup. A future harness must explicitly verify input and prediction document-key bijection: this scorer loops over gold keys, treats missing predictions as empty, and does not reject extra prediction keys; duplicate JSONL `doc_key`s are collapsed by dictionary construction.
- The `--reuse_gold_format` input path creates no confidence field, whereas constrained decoding indexes prediction confidence. Use the documented confidence-bearing `predictions` format for constrained runs; do not assume these modes compose.
- The confusion matrix deliberately pairs every missed triple with every overpredicted triple at the same event/argument coordinates, so it can double-count ambiguities. It is supplementary only; exact-set F1 remains the relevant scorer output.
- Official code's distance breakdown uses tokenized sentence boundaries and assumes every span lies wholly within one sentence. Future input validation must enforce this precondition.

## Access and artifact record

- Current official page: [RAMS project and data page](https://nlp.jhu.edu/rams/), live scrape on 2026-12-08 (HTTP 200). It identifies `RAMS_1.0c.tar.gz` as current (March 2023, 4.5 MB), states the 1.0c correction fixed precision/recall in the scorer without changing data, and reports the 0.9 cross-split-overlap correction.
- Official terms: archive `LICENSE` and `LICENSE_info` state CC BY-SA 4.0 for annotations of text; authors state they do not own or claim copyright in source articles, describe examples as for research in algorithmic design, and provide a takedown process. This does not clear redistribution of all source text. No source paragraph or example is retained in this repository.
- Download URL: `https://nlp.jhu.edu/rams/RAMS_1.0c.tar.gz`.
- Archive SHA-256: `cbcbec6759d520afe565d065c8086925120a42609bd0ad8ed79f49f0ccd68b54` (4,689,798 bytes). Download copy stayed outside the repository at `/tmp/RAMS_1.0c.tar.gz`.
- Archive inventory only (no JSONL entries read): `LICENSE`, `LICENSE_info`, `README.md`, `data/{train,dev,test}.jsonlines`, and `scorer/{event_role_multiplicities.txt,scoring_utils.py,constraints.py,scorer.py}`.
- Extracted only `LICENSE`, `LICENSE_info`, `README.md`, and scorer Python source to `/tmp/rams1c_audit/`. No `data/*.jsonlines` or `event_role_multiplicities.txt` contents were opened. SHA-256: LICENSE `9348ddfd44da5a127c59141981954746a860ec8e03e0412cf3af7134af0f97e2`; LICENSE_info `9bfd4349ee2b7a37086ac5d0288f9c0a2e4e520264fb8ab959694b9aa21f7625`; README `7addb26596d4317e34769438a3bd2c979ad20eea2b9ed8cb23210de0ce67f551`; scorer.py `fe074a31ab03c069a98ddc62a9842483bb6f30ff72cb734adadcf2b9583d41cb`; constraints.py `ccb0469b1e634bc56d5841c2df79fbddb0479515117dcb9e76cf56c968c72747`; scoring_utils.py `da32713b1fdb5b4c9df3431d925c86d74681aecaf77b9d1e14b8e3f120d59ac3`.
- Model repository source inspected earlier: `pitrack/arglinking`, Apache-2.0, pinned commit `ebc84d15e9a46cd0a65a42ee391e9f249dfeda72`; this is separate from the data archive's annotation license.
- Runtime: Python 3.12.14. Commands: `python scripts/verify_rams_h1_schema.py`; `python scripts/verify_rams_official_scorer_fixture.py /tmp/rams1c_audit/scorer`.

## Decision / next step

This clears only the dataset-independent schema and scorer-mechanics gate. RAMS remains a possible narrow H1 on text-to-event-role graph construction, not a FAUSTUS inference test; its keyed executor is trivial and cannot support H3. Before touching any JSONL data, the H1 plan still needs a frozen task/baseline-adequacy protocol, an explicit source-text handling and non-republication policy, document/source cluster strategy, fit-only width-1–5 link-recoverability gate, and official scorer-wrapper checks for key coverage, duplicate document keys, offsets, and separately reported constrained/unconstrained modes. If those choices cannot make RAMS informative to the program, park it before data use.
