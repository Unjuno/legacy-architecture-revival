# RAMS train role-vocabulary compatibility — 2026-12-08

Status: **PASS frozen role compatibility gate; train only, no model fit.** The ontology schema and train labels were read under preregistered Amendment 005. No dev/test annotation labels, text, role names, source URLs, or row identifiers are retained.

## H / T / D / C / U

- **H:** Every train gold event-role link is in the release ontology's role set for its gold event type, and the preregistered candidate-role tuple workload fits within the CPU budget.
- **T:** Parse the ontology role/count schema and stream train records; verify each gold role suffix belongs to the ontology role set keyed by the event type. Count candidate spans × type-compatible roles at width 16; retain no raw role string or record key.
- **D:** Pass if all train gold links are ontology-compatible, event types exist in the ontology, embedded split is train, and compatibility/schema errors are zero. H1/H2/H3 are not tested.
- **C:** The ontology supplies role vocabulary and optional decoding counts; it does not verify natural-language meaning. The tuple count does not determine runtime until the feature/encoder paths are profiled.
- **U:** Only train labels were checked. Dev/test schema compatibility remains unopened until their registered phases. The ontology itself is licensed as annotation/schema material and is not copied into the repository.

## Results

- Train records: **7,329**; gold role links: **17,026**.
- Ontology: **139** event types, **65** distinct role names; maximum **5** allowed roles for any one event type.
- Unknown event-type rows: **0**; malformed role encodings: **0**; incompatible train links: **0**; all **17,026/17,026** links compatible.
- Width-16 event-role candidate workload: **43,637,213** `(event, role, span)` tuples total; maximum **36,480** for one event row.
- Ontology file SHA-256: `c965172a996d764e6fa49740475c1936556783a842f5078a57dbcbc33f576ed7`.

This passes the schema gate but does not yet show that ten SGD epochs, three MiniLM seeds and audits fit within 21,600 CPU-seconds. Profile before fitting.

## Reproduction

- Data: official RAMS 1.0c archive, SHA-256 `cbcbec6759d520afe565d065c8086925120a42609bd0ad8ed7f49f0ccd68b54`.
- Script: [`scripts/audit_rams_train_role_vocabulary.py`](../../scripts/audit_rams_train_role_vocabulary.py), SHA-256 `c609bd811736a08a9a552735fa9a26316e0ff4cca687fa3277eb88c143828f18`.
- Command: `python scripts/audit_rams_train_role_vocabulary.py /path/to/RAMS_1.0c.tar.gz`.
- Synthetic schema fixture: `python scripts/audit_rams_train_role_vocabulary.py --self-test` → PASS.
