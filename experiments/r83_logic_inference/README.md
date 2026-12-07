# R83 H1 pre-data mechanics

This directory contains only a data-free prototype for the draft in [`research/R83_H1_PROTOCOL.md`](../../research/R83_H1_PROTOCOL.md). It defines a bounded positive Horn fragment, controlled-language examples, a marker-style fixed-point executor, and a separately implemented closure oracle. It is not an experiment registration or corpus generator. No generated train/development/confirmation corpus, pretrained model, or performance result is present.

Run the hand-authored fixture review with:

```bash
python -m experiments.r83_logic_inference.mechanics_fixture
```

The fixture is a mechanical consistency check only. Passing does not establish parser adequacy, learned-representation performance, efficiency, or any H1/H2/H3 claim. The production renderer/parser and data generator remain to be specified and independently reviewed before any corpus is generated.
