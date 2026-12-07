# R85 GNN mechanics and CPU budget fixture

**Status: MECHANICS_ONLY; NO R85 DATA OR ACCURACY RESULT.** This data-free fixture evaluates tensor shape handling, node-permutation invariance, and a rough CPU training-step projection for the proposed eight-round GNN. No R84 records were read. No fit/dev/confirmation corpus, model checkpoint, or study prediction was created.

## Result

The 50-step fixture used a hand-built 16-node, 60-edge graph tensor repeated for 16 theories × 32 query rows per optimizer step (batch 512), with five warmup steps. On the recorded CPU-only host with one Torch thread:

- Mean measured step time: 0.07952 s (3.9759 s / 50 timed steps).
- Linear projection for 18,900 optimizer steps: 0.4175 hours. This omits data generation, JSON parsing/tensor preparation, evaluation, checkpoint I/O, and host variability.
- Process peak RSS: 370,480 KiB.
- The GNN has 87,169 trainable parameters.
- On four hand-authored inputs, original and node-permuted logits matched exactly (maximum absolute difference 0). This is a finite implementation check, not a formal proof of equivariance or task accuracy.
- Random untrained predictions did not match all expected reachability labels. No fitting or validation was attempted; there is no accuracy claim.

The 60-edge fixture is a load-shaping approximation, not an R85 graph sample. If the frozen generator has denser graphs, resource estimates must be updated before any fit/dev generation. No confirmation generation path is present in the R85 fit/dev generator because implementation has not started.

## Reproduction

From repository root:

```bash
python experiments/r85_gnn_adequacy/mechanics_fixture.py \
  --steps 50 --warmup 5 \
  --output /tmp/r85-gnn-mechanics.json
```

The command requires a new output path. The saved `fixture.json` preserves raw measured values and environment. `SHA256SUMS` covers archive files. Code and configuration hashes are recorded in `fixture.json`'s sibling `code_hashes.json`.

## Environment

Python 3.12.14; PyTorch 2.6.0+cpu; Linux 6.18.64; AMD EPYC 9V74, five visible CPUs; one Torch intra-op and inter-op thread; CUDA unavailable. Energy was not measured. This is a virtualized CPU environment, not a matched-backend architecture benchmark.
