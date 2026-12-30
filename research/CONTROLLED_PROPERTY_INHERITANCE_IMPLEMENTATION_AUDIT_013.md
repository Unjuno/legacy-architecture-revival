# Controlled Property Inheritance Implementation Audit 013

Date: 2026-12-08
Scope: H1 A/B route slice, one-seed project-generated mechanics fixture only.

## Implemented path

`scripts/run_controlled_property_h1.py` fits a B affine BIO head from train-only facts, using a frozen pinned MiniLM encoder. Its temporary ragged cache is deleted after each fit. A is a fixed exact-template parser over the two preregistered train surface forms per relation. Both emit factwise raw extraction; the same strict triple parser, graph representation, marker query and answer serialization are used after extraction. Component timings cover the full evaluation path. Offline B cache/fit time and cache hashes are kept separately in the runner report. Registered confirmation mode requires a development manifest and gate authorization, independently verifies them, checks the exact fit input/config, and loads the development head before opening evaluation worlds.

The model weights, tokenizer and config matched their frozen SHA-256/Git-blob hashes. CPU was PyTorch 2.6.0+cpu, float32, one torch thread. The final mechanics fixture produced 32 prediction rows, 48 extraction rows and 2 timing rows. Independent prediction, extraction-integrity and timing replays all returned `PASS`.

## Bugs caught before registered use

Two failed attempts are preserved under `results/controlled_property_h1_runner_mechanics_20261208_r1/failed_attempts/`. The first had a malformed parser regex due to indentation and produced no triples. The second did not expose the production runner's development-template limitation; the third was used for the final replay. The final runner correctly rejects held-out templates in A and represents no-answer as `""` so the prediction verifier can count it as an incorrect answer rather than malformed data.

## Observed exploratory quality

On the final single development world, both A and B yielded 0/24 exact gold triple extractions, 24 parse errors (empty raw fact outputs), and 0/16 correct answers. This is consistent with A's exact train-template condition and an underpowered B fit from one world; it is not a registered result and cannot distinguish representation limitations from training/sample insufficiency. No H1 decision or historical-cause claim follows.

## Readiness gaps

This is not a full claim-bearing bundle. It does not integrate the complete route set, exact registered inventory, manifest/statistics/gate artifacts, aggregate uncertainty, or full resource gates. The B fit recipe has not passed an adequacy screen. The next required action is a full temporary schema-v2 bundle smoke and real-workload CPU/RSS profile, then registered development only after both pass. H1/H2/H3 remain unadjudicated.
