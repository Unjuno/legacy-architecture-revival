# R85 GNN mechanics and CPU budget fixture

**Status: MECHANICS_ONLY; NO R85 DATA OR ACCURACY RESULT.** This data-free fixture evaluates tensor shape handling, node-permutation invariance, and a rough CPU training-step projection for the proposed eight-round GNN. No R84 records were read. No fit/dev/confirmation corpus, model checkpoint, or study prediction was created.

## Result

The original 50-step fixture used a hand-built 16-node, 60-edge graph tensor repeated for 16 theories × 32 query rows per optimizer step (batch 512), with five warmup steps. It measured 0.07952 s/step, a linear 18,900-step projection of 0.4175 hours, and 370,480 KiB peak RSS. Its contemporaneous code hashes are in `code_hashes.json`.

The expanded 50-step fixture additionally cross-checked independent NumPy logit replay. It measured 0.08261 s/step, a linear 18,900-step projection of 0.4337 hours, and 364,828 KiB peak RSS. PyTorch/NumPy maximum absolute logit difference on four cases was `3.73e-9`; node-permutation maximum difference was zero. The contemporaneous code hashes are in `fixture_v2_code_hashes.json`.

The separate generator mechanics fixture used a seed outside R85 fit/dev ranges and produced only a one-graph test fixture (not study data). All five strata counts matched 4/4/4/4/16, BFS label/depth mismatches were zero, marker/BFS mismatches were zero, and query duplicates were zero. Its contemporaneous code hashes are in `generator_fixture_code_hashes.json`.

The v3 integrated fixture used a hand-augmented 60-edge graph. Its collator/tensor check passed, but that graph no longer satisfied the query generator's contract; its timing is retained as a mechanics record, not the best workload estimate. It measured 0.08927 s/step, 0.4687 hours projected for 18,900 steps, and 445,924 KiB peak RSS. Code hashes: `fixture_v3_code_hashes.json`.

The v4 fixture uses an unmodified graph from the frozen generator (35 edges) and rebuilds the actual collated batch inside every timed step before forward/backward/update. It measured 0.09043 s/step, 0.4747 hours projected for 18,900 steps, and 453,268 KiB peak RSS. Tensor shapes, finite loss/gradients, node-renaming invariance, and independent NumPy replay checks passed. This is the most relevant cost estimate for the registered generator, though still a small fixture, not training or study data. Contemporaneous code hashes are in `fixture_v4_code_hashes.json`.

The latest integrated fixture v4 used the CPU-only host with one Torch thread:

- Mean measured step time: 0.09043 s (4.5214 s / 50 timed steps).
- Linear projection for 18,900 optimizer steps: 0.4747 hours. This omits data generation, full JSON parsing, evaluation, checkpoint I/O, and host variability.
- Process peak RSS: 453,268 KiB.
- The GNN has 87,169 trainable parameters.
- On four hand-authored inputs, original and node-permuted logits matched exactly (maximum absolute difference 0), and independent NumPy replay differed by at most `3.73e-9`. This is a finite implementation check, not a formal proof of equivariance or task accuracy.
- Random untrained predictions did not match all expected reachability labels. No fitting or validation was attempted; there is no accuracy claim.

The valid v4 graph is a single fixture sample, not a representative corpus estimate. Data generation and full JSON parsing still need to be budgeted before fit/dev creation. The R85 fit/dev generator exposes no confirmation generation path.

## Reproduction

From repository root:

```bash
python experiments/r85_gnn_adequacy/mechanics_fixture.py \
  --steps 50 --warmup 5 \
  --output /tmp/r85-gnn-mechanics.json
```

The command requires a new output path. `fixture.json`, `fixture_v2.json`, and `fixture_v3.json` preserve model measurements; `generator_fixture.json` preserves the one-graph generation mechanics check. `SHA256SUMS` covers archive files. Each run has a contemporaneous code-hash file.

## Environment

Python 3.12.14; PyTorch 2.6.0+cpu; Linux 6.18.64; AMD EPYC 9V74, five visible CPUs; one Torch intra-op and inter-op thread; CUDA unavailable. Energy was not measured. This is a virtualized CPU environment, not a matched-backend architecture benchmark.
