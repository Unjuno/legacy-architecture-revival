# R83 H1 pre-data mechanics

This directory contains only pre-data prototypes for the draft in [`research/R83_H1_PROTOCOL.md`](../../research/R83_H1_PROTOCOL.md). It defines a marker-style reachability executor, an independent closure oracle, a unary-link cue manifest, symbolic parser A, a BGE ordered-span feature extractor, deterministic generator, fit-only readout trainer, and guarded full-path evaluation runner. The cue manifest is a design artifact, not a corpus. No generated train/development/confirmation corpus, trained readout, model-quality result, or experiment registration is present. The generator and trainer refuse to emit outputs without a `REGISTERED` protocol record; confirmation also requires a separate development PASS gate. `scripts/verify_r83_generated.py` is a separate-record verifier based on its own Floyd–Warshall oracle and can archive input/gold hashes for each split. A data-free in-memory probe checked 30 deterministic theories per split without writing records; fit rows have six edges plus six no-edge controls, and development/confirmation rows have twelve edges plus six controls and the registered ten query strata. This probe found and corrected a fit-split component-count mismatch. The BGE CLS/span feature smoke passed shape/finite checks only and is archived under `results/`.

Run the hand-authored fixture review with:

```bash
python -m experiments.r83_logic_inference.mechanics_fixture
python -m experiments.r83_logic_inference.lexical_design_fixture
```

The mechanics fixture is a consistency check only. The lexical fixture checks cue parsing and one hand-authored seen/held-out graph arrangement. Neither establishes learned-representation performance, corpus adequacy, efficiency, or an H1/H2/H3 result. The generator has not been used to write a corpus and the evaluation runner has not been run on scored data. Remaining pre-registration work: independently audit semantic cue adequacy and generator/oracle separation; review score aggregation/bootstrap and full-path cost boundaries; freeze runtime dependencies, script hashes, model assets, split manifests, and gates. Overall objective remains ACTIVE.
