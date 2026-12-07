# R83 pre-data mechanics fixture r1

Date: 2026-12-07. **Pre-data mechanics fixture PASS; protocol remains a draft.** No corpus, model, benchmark split, or performance measurement was generated.

## Scope and outcome

The prototype implements positive Horn rules with one or two antecedents, a marker-style asynchronous forward-chaining executor, and a separately coded synchronous least-fixed-point oracle. Hand-authored cases cover a multi-hop positive chain, an unreachable target, conjunctive firing, missing conjunct, a self-loop with an additional derivation, and a disconnected cycle without seed facts. Renderer/parser round trips cover unary canonical and alternate forms, a binary form, fact and query forms. Three malformed rule strings are rejected.

Reproduction command:

```bash
python -m experiments.r83_logic_inference.mechanics_fixture
```

Observed output:

```text
PASS: 6 hand-authored logic fixtures; 3 rule roundtrips; 3 malformed inputs rejected
```

## Preserved implementation failure

The first query-parser fixture failed because the regular expression accidentally required a literal trailing space after `?`. The input `Can we conclude e?` was rejected. The pattern was corrected to anchor immediately after the question mark, and the same fixture then passed. This was a prototype parser bug, not an H1 result or a task-design finding.

## H / T / D / C / U

- **H:** The draft executor and independent closure oracle agree on hand-authored cases in the declared fragment. This is a mechanics claim only.
- **T:** Run the command above against the committed files; compare each implementation to the hand-enumerated expected answer and check renderer/parser round trips and malformed-input rejection.
- **D:** `PASS_PRE_DATA_MECHANICS_ONLY` for these fixtures. This result does not pass parser adequacy, corpus validity, model adequacy, or any H1/H2/H3 gate.
- **C:** Both implementations share the same typed `Rule` schema and can share a mistaken formalization; finite fixtures cannot establish completeness. The independent oracle uses synchronous rounds while the executor uses asynchronous propagation, but both consume the same rule objects.
- **U:** No generated corpus, split, pretrained model, trained readout, quality, runtime, memory, scale, OOD, or human semantic review was measured. The grammar is a small prototype and not a frozen benchmark grammar.

## Environment and source hashes

Environment: Python 3.12.14; local CPU environment reports 5 logical CPUs. No pretrained model weights were cached or loaded. No network or external API was used for this fixture.

SHA-256:

| File | SHA-256 |
|---|---|
| `experiments/r83_logic_inference/controlled_language.py` | `9313fc9e2a942bacbfc8bd4024cc45f79277810eb3f967a67a83be2e8f03d175` |
| `experiments/r83_logic_inference/executor.py` | `fb65eb954ec30f33928f92035802198a38828a304f0a842ae004318a0b8bfb48` |
| `experiments/r83_logic_inference/mechanics_fixture.py` | `84aba2c3a63576d569e1eccffe3da1f7a0f5b408598cbdf70a1670983169ac0a` |
| `experiments/r83_logic_inference/oracle.py` | `bd84f286b6dbbf18f0ef59e243a9d6b79736d42dd7815cab6117602e292b83b1` |
| `experiments/r83_logic_inference/semantics.py` | `7d26249d37a0a132524bdcfd15171dbf066c673fdffec7da2bf884a9c6e70e52` |

Next: independently review the fragment and frozen classical parser, then design a data-free adequacy challenge. Do not generate train/development data until protocol parameters, model route, exact gates, generator, and split plan are frozen. Overall objective remains ACTIVE.
