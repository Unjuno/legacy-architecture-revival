# R83 pre-data cue-family design audit r1

Date: 2026-12-07. **`PASS_DESIGN_FIXTURE_ONLY`; protocol still not registered.** This record checks the pre-data parser/cue allocation against one hand-authored graph fixture. It is not a generated dataset or benchmark score.

## Finding

The first design amendment put every evaluation cue family outside training and required the classical parser to score at least 55% on balanced query labels. A parser that correctly leaves all unknown edge forms `UNPARSED` would be near 50% under that setup, so the design was internally inconsistent. Amendment 002 corrects this by retaining known-form control edges in development/confirmation theories and separately measuring queries that require held-out cue families.

The executable fixture verifies that A maps all eight fit forms to the semantic roles `x→y`, classifies them correctly under both candidate-pair orderings, does not guess any of the eight held-out development/confirmation cue forms, and parses the shared no-edge control. On one hand-authored graph containing two disconnected six-edge chains (six known-form edges and six held-out-form edges), three positive queries use only known-form edges, two positives require held-out edges, and five queries are negative. The classical parser obtains 8/10; the gold graph obtains 10/10. This confirms that the proposed 55%–99.5% baseline gate is feasible for the intended strata on this fixture.

## H / T / D / C / U

- **H:** the cue manifest and frozen A implementation can exercise a seen/held-out lexical-transfer contrast without silently mapping unknown text to a negative edge.
- **T:** run `python -m experiments.r83_logic_inference.lexical_design_fixture` against the manifest; evaluate the hand-authored query set through A's extracted graph and the gold graph.
- **D:** `PASS_DESIGN_FIXTURE_ONLY`. Fit-form parsing, held-out `UNPARSED` behavior, no-edge control, and the intended A/O fixture split all match the design. The fixture is not an H1 evaluation and supplies no model comparison.
- **C:** a single two-chain example is trivial and authored to the plan; held-out phrases may be ambiguous in ordinary English; the future full generator and independent oracle remain unimplemented.
- **U:** no generated corpus, statistical estimate, pretrained model quality score, H1/H2/H3 evidence, runtime comparison, or historical cause was measured.

## Reproduction and hashes

```bash
python -m experiments.r83_logic_inference.lexical_design_fixture
```

Observed output:

```text
PASS: 8/8 fit cue forms; 8/8 held-out cues stay UNPARSED; no-edge control parsed; fixture A=8/10, O=10/10
```

| File | SHA-256 |
|---|---|
| `experiments/r83_logic_inference/baseline_a.py` | `6c5676e853c6e3492a5aa5c1cdad1cc3292425c9e47c92ab7e2d3f0ba2e99195` |
| `experiments/r83_logic_inference/cue_families.json` | `20843065eb96f9a18dc426bb177cb7df2ab7219ed64cb77734b48a4023cd45c7` |
| `experiments/r83_logic_inference/lexical_design_fixture.py` | `0713fefb4d464ceba56b817c7e3e8eaab3d5813c68617dafee4328c36b73d8c3` |

Next: independently review the authored cue semantics and generator/oracle separation; keep this as a design check only. Overall research objective remains ACTIVE.
