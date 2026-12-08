# H2 FLAN-T5 C/D mechanics run

Status: `PASS_MECHANICS_ONLY`; registered H2: `NOT_RUN`.

This archive preserves three attempts. Attempt001 failed in the fixture launcher before world generation or model load. Attempt002 completed the actual runner and all independent replays, but the mechanics harness incorrectly expected 525 prediction rows instead of the exact 210 (`5 worlds × (1+4+16 queries) × 2 routes`); its outputs are retained. Attempt003 corrects only that harness count and passes the full replay set. Neither failure changed model, prompt, data, sample, or decision threshold.

## Attempt003 setup and route behavior

- One deterministic 100-world seed-11 development group at 16 entities was generated and archived. The frozen sampler selected world indices 6, 42, 51, 61, and 76. The H2 runner read full story/query inputs; labels were used only by independent replay after model execution.
- FLAN-T5-small revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`; weight SHA-256 `495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749`, 307,867,048 bytes.
- C generated one full-story extraction per selected KB and reused its compiled graph for Q={1,4,16}; D made a separate greedy call for each Q and preserved raw generated text alongside predictions.
- CPU execution used PyTorch 2.6.0+cpu, float32, one thread. The runner report records Linux platform and peak RSS 771,172 KiB. Its initial environment record omitted CPU model and contemporaneous clock/frequency; therefore these timings are not suitable for cross-machine architecture comparisons. Post-run host inspection identifies an AMD EPYC 9V74 80-Core Processor with five assigned vCPUs, but per-run clock was not sampled.

## Independent replay and exploratory outputs

- Prediction replay: `PASS`, 210 rows; C=0/105 and D=0/105 correct.
- Strict D raw-output replay: all 15 Q-cell outputs are malformed under the frozen exact-value-per-line rule; the runner records empty answers, and the verifier confirms that output/answer correspondence. There are zero valid raw answer groups.
- C extraction replay: `PASS` integrity on exactly five selected worlds; 0/120 parsed gold triples, all five graph outputs fail strict triple parsing.
- Timing replay: `PASS`, 30 route/world/Q-cell groups with exact component sums.
- Confirmation probe: rejected before opening the deliberately nonexistent confirmation worlds file because no development manifest/authorization was supplied.

Descriptive full-path time aggregated over these five worlds was C 27.87 s for each Q condition (the same single C extraction cost is allocated to each separate Q comparison), and D 1.48 s / 4.54 s / 16.60 s for Q=1/4/16. These values are one tiny CPU mechanics fixture, not a C/D comparison result. Both routes failed quality here, so no efficiency conclusion follows. There are no multi-seed confidence intervals and no registered data were scored.

## Reproduction

From the repository root, choose a new archive directory to preserve the existing attempts:

```bash
python scripts/mechanics_controlled_property_h2_runner.py \
  --archive-dir /tmp/controlled_property_h2_mechanics_reproduction
```

The helper generates the deterministic fixture, runs the pinned local/public FLAN model, saves raw outputs and timing records, and independently replays all outputs. No paid API, GPU, or external compute was used.

See [Amendment 020](../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_020.md), [Audit 015](../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_015.md), [H2 scope Amendment 019](../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_019.md), and the [runner](../../scripts/run_controlled_property_h2.py).
