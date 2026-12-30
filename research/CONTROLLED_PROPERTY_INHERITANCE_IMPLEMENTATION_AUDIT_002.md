# Controlled property-inheritance implementation audit 002

Date: 2026-12-08. Scope: independent replay of H1 factwise and H2 whole-graph extraction records, before registered-data generation.

## Frozen record boundary

The serving runner must preserve raw extraction text in a JSONL record rather than ask the verifier to trust pre-parsed relation fields. `scripts/verify_controlled_property_extractions.py` independently parses the frozen `relation|subject|object` line grammar and supports two output modes:

- `factwise`: one raw output string per input fact (`world_id`, `route`, `mode`, `item_index`, `raw_output`). An empty or malformed output is a prediction error; an omitted fact record is an integrity error.
- `graph`: one complete raw output string per world (`world_id`, `route`, `mode`, `item_index: 0`, `raw_output`). Each line is independently parsed. Missing/extra valid lines affect recall/precision, while malformed lines count as parse errors and false negatives.

The verifier computes micro triple precision/recall/F1 using multisets, parse-error counts, and exact graph match per world. It checks unique world/item identity, expected factwise coverage or graph-record coverage, consistent route mode, and input hashes. It does not import the generator, H1/H2 runtime, model wrappers, or metric aggregation code. Saved raw strings and row ordering are required for a reproducible audit.

## Mechanics evidence

Attempt004 passes exact factwise and whole-graph outputs, a valid but wrong edge, a malformed line, a missing graph line, and a missing factwise input record. The report is archived at [`results/controlled_property_extraction_replay_mechanics_20261208_attempt004/`](../results/controlled_property_extraction_replay_mechanics_20261208_attempt004/README.md). Attempts001–003 and their diagnostics remain append-only; the older structured-field PASS draft in attempt003 is explicitly excluded because it did not independently parse raw output.

## Limits and remaining gate

This verifies scoring mechanics only. It does not validate a teacher's generation, the H1 token-tagger, source text/label integrity, calibration, confidence intervals, full-path time, memory, or any architecture claim. The task runner must produce raw records for every expected route and preserve component costs; an independent hierarchical-bootstrap/gate adjudicator and source audit are still required. Registered data remain gated.
