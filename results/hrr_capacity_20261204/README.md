# HRR dimension and superposition capacity

Status: **CAPACITY_DIAGNOSTIC**. This study is a synthetic mechanism characterization. It is not a confirmatory H3 comparison, does not test H1/H2, and carries no historical-causation claim.

The registered sweep covers dimensions 128, 256, 512, 1,024 and 2,048; 1, 2, 4, 8, 16 and 32 facts per episodic memory; and codebook seeds 17, 23 and 29. Each cell has 300 independent project-generated episodes; up to four stored-key queries are evaluated per episode. The complete HRR memory construction and query retrieval path is timed with one CPU thread. Each cell's interval is a percentile bootstrap over the 300 episode accuracies.

## Accuracy

Means below average the three seed-specific cell accuracies; all individual seed/cell estimates and episode-bootstrap intervals are in `summary.json`.

| Facts | D=128 | D=256 | D=512 | D=1,024 | D=2,048 |
|---:|---:|---:|---:|---:|---:|
| 1 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| 2 | 99.5% | 99.7% | 99.6% | 99.6% | 99.4% |
| 4 | 97.1% | 97.9% | 98.3% | 98.2% | 98.2% |
| 8 | 83.9% | 93.7% | 94.8% | 94.8% | 95.2% |
| 16 | 64.1% | 81.9% | 88.5% | 90.7% | 90.8% |
| 32 | 42.3% | 60.8% | 73.7% | 81.4% | 83.2% |

All three codebook seeds satisfy both registered directional checks: mean 16/32-fact accuracy is nondecreasing over dimensions, and accuracy at D=1,024 is nonincreasing over fact counts. At the R4 primary load of 16 facts, even D=2,048 averages 90.8%, below the separate H3 protocol's 95% absolute quality target. At D=1,024, the three seed accuracies are 90.25%, 91.00% and 90.92%, each with episode-bootstrap intervals archived in `summary.json`. These results characterize capacity/noise tradeoffs; they do not compare against a contemporary model or dictionary runtime.

Persistent entity/relation codebook bytes rise from 20,480 at D=128 to 327,680 at D=2,048; one episodic memory vector rises from 512 to 8,192 bytes. Timing is Python/NumPy FFT software on one AMD EPYC 9V74 CPU thread and is environment-specific. It cannot support a hardware-independent speed claim.

## Reproduction and archive

The plan and runner were frozen at commit `d1725601c8b3950b00b4444f14d24913907f152d` before data generation. From the repository root:

```bash
python experiments/hrr_memory/hrr_capacity.py \
  --run results/hrr_capacity_20261204 \
  d1725601c8b3950b00b4444f14d24913907f152d
```

The archive includes all 1,800 episodes, 85,500 per-query predictions, all 90 cell metrics, seed-wise confidence intervals, environment/commit hashes and `SHA256SUMS`. Peak RSS was omitted from this initial run. A separate [resource-audit replication](../hrr_capacity_resource_audit_20261204/README.md) records whole-pipeline peak RSS at 168,348 KiB and reproduces the exact episode/prediction hashes. Check integrity by running `sha256sum -c SHA256SUMS` from this directory.
