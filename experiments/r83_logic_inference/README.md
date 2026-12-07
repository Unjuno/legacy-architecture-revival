# R83 H1 pre-data mechanics

This directory contains only pre-data prototypes for the draft in [`research/R83_H1_PROTOCOL.md`](../../research/R83_H1_PROTOCOL.md). It defines bounded positive Horn mechanics, a marker-style fixed-point executor, a separately coded closure oracle, a unary-link cue manifest, deterministic symbolic parser A, and an unregistered deterministic generator draft. The cue manifest is a design artifact, not a corpus. No generated train/development/confirmation corpus, learned readout, model-quality result, or experiment registration is present. The generator CLI refuses to emit data without a `REGISTERED` protocol record; confirmation also requires a separate development PASS gate. `scripts/verify_r83_generated.py` is a separate-record verifier based on its own Floyd–Warshall oracle. The generator/verifier are code drafts and have not been run on a generated corpus. The separate BGE resource smoke is archived under `results/` and did not score quality.

Run the hand-authored fixture review with:

```bash
python -m experiments.r83_logic_inference.mechanics_fixture
python -m experiments.r83_logic_inference.lexical_design_fixture
```

The mechanics fixture is a consistency check only. The lexical fixture checks cue parsing and one hand-authored seen/held-out graph arrangement. Neither establishes learned-representation performance, corpus adequacy, efficiency, or an H1/H2/H3 result. The generator and verifier have only been syntax-checked; no generated split has been produced. Review, a generator mechanics fixture, environment lock and full registration are still required before corpus emission.
