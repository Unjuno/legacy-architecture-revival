# R82 low-compute H1 resource preflight — attempt 001

Status: **NOT_RUN_RESOURCE_LIMIT**. The exact frozen two-epoch profile ran from clean source commit `73be1e644c29af8ae274f0d7ac235da620e28bb7` using the pinned public model snapshot. Its three-seed A/B projection with registered 15% margin is 32459.5 process CPU-seconds against the 32,000-s cap. No task data were created or accessed.

The projection charges six route/seed fits at two epochs, 1,024 greedy full-path queries per route, and fixed per-run overhead. The measured eight-step training profile uses batch four, a 192-token source and 36-token target. The model weight SHA-256 is verified in `profile.json`; model files remain outside the repository.

Reproduce from repository root after installing the pinned requirements and obtaining the registered public model revision locally:

```bash
python experiments/r82_typed_ir/profile_followup_resources.py --model-dir /PATH/TO/LOCAL/PINNED_MODEL --epochs 2
```

The output below the cap records a resource preflight only, not task quality. The profile cannot authorize data generation if its status is not `PASS_RESOURCE_PREFLIGHT`.
