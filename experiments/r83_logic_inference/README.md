# R83 H1 pre-data mechanics

This directory contains only pre-data prototypes for the draft in [`research/R83_H1_PROTOCOL.md`](../../research/R83_H1_PROTOCOL.md). It defines bounded positive Horn mechanics, a marker-style fixed-point executor, a separately coded closure oracle, and (for the narrowed H1 candidate) a unary-link cue manifest plus deterministic symbolic parser A. The cue manifest is a design artifact, not a corpus. No generated train/development/confirmation corpus, learned readout, model-quality result, or experiment registration is present. The separate BGE resource smoke is archived under `results/` and did not score quality.

Run the hand-authored fixture review with:

```bash
python -m experiments.r83_logic_inference.mechanics_fixture
python -m experiments.r83_logic_inference.lexical_design_fixture
```

The mechanics fixture is a consistency check only. The lexical fixture checks cue parsing and one hand-authored seen/held-out graph arrangement. Neither establishes learned-representation performance, corpus adequacy, efficiency, or an H1/H2/H3 result. The production generator, independent data oracle, and full protocol still need review and freeze before any corpus is generated.
