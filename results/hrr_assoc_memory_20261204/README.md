# HRR associative-memory validation gate

Status: **NOT_RUN** for confirmatory H3; the runner correctly stopped before test generation (2026-12-04).

The frozen run used the registered 12,000 train episodes and 6,000 validation episodes at 1, 2, 4, 8, 16, and 32 facts per episode. The exact dictionary reached 100% validation accuracy at 16 facts. The validation-selected MLP used 256 hidden units but reached only **46.83%** accuracy at the primary 16-fact condition (67.91% averaged over all fact counts). All three hidden-size candidates (`64/128/256`) hit the 80-iteration limit with scikit-learn convergence warnings. The 95% MLP adequacy gate failed, so the runner did **not** generate or score the registered 12,000-episode test split. No HRR-versus-MLP confirmatory comparison was made.

This is a failed comparator-adequacy run, not evidence that HRR passes or fails H3. Keep it as the original frozen attempt. Any next step may use only the archived train/validation data to improve the MLP before a new protocol commit; the test seed remains ungenerated and unopened.

The exact train/validation episodes, HRR codebooks and run summary are in [`working/`](working/). The checksum list passes from this directory:

```bash
sha256sum -c SHA256SUMS
```

The original command was:

```bash
python experiments/hrr_memory/hrr_assoc.py --run results/hrr_assoc_memory_20261204 d164b73758696693a1e3466db548e0ffe9873143
```
