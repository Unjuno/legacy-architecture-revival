# R83 unregistered data/training guard smoke r1

Date: 2026-12-07. **`PASS_GUARD_ONLY`; no corpus or model was generated/trained.** With a temporary registration record whose status was `PRE-DATA`, both the generator and fit-only trainer rejected before reading inputs or creating output directories.

Guard input:

```json
{"status":"PRE-DATA"}
```

Commands and observed results:

| Command | Exit | Observed result |
|---|---:|---|
| `python -m experiments.r83_logic_inference.generator --split fit --output-dir /tmp/r83_guard_should_not_exist --registration-record /tmp/r83_unregistered_record.json --protocol research/R83_H1_PROTOCOL_AMENDMENT_002.md` | 1 | `refusing to generate before a REGISTERED protocol record exists` |
| `python -m experiments.r83_logic_inference.train_head --fit-inputs /tmp/r83_no_such_inputs.jsonl --fit-gold /tmp/r83_no_such_gold.jsonl --model-dir /tmp/r83_bge_small_en_v1_5 --output-dir /tmp/r83_head_guard_should_not_exist --registration-record /tmp/r83_unregistered_record.json --protocol research/R83_H1_PROTOCOL_AMENDMENT_002.md` | 1 | `refusing head training before the H1 protocol is REGISTERED` |

Both requested output directories were confirmed absent afterward. The commands used dummy/nonexistent input paths; no benchmark data or checkpoint weights were read. The second command imported dependencies but exited before loading the model.

## H / T / D / C / U

- **H:** the generator and head trainer block their main actions until a matching registered protocol record is present.
- **T:** invoke both CLIs with a non-registered record and confirm they exit before output creation.
- **D:** `PASS_GUARD_ONLY` for this unregistered state; output paths remained absent.
- **C:** this does not exercise a valid registered run, protocol-hash comparison, confirmation gate, data correctness, or model training.
- **U:** no corpus, model weights, readout, quality score, runtime result, or H1/H2/H3 evidence was produced.

Code hashes at this guard check:

| File | SHA-256 |
|---|---|
| `experiments/r83_logic_inference/generator.py` | `e67f1584a6413016ff8e35bb173f667e564e5242ab8e2b599bf1f32553b3a6ad` |
| `experiments/r83_logic_inference/train_head.py` | `28a262590683238791e1e365e78e04d204dc9c5113c86bc0bce0db796bcade71` |

Overall objective remains ACTIVE; R83 is still pre-data and unregistered.
