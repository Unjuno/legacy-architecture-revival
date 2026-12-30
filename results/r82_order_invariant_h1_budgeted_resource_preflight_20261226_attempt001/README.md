# R82 budgeted H1 resource preflight — attempt 001

Status: **PASS_RESOURCE_PREFLIGHT**. Exact frozen implementation profile ran from clean source commit `39aa6609eac398ece0b890a2dc568a0924a76fe2` against the pinned public model. It projects 23139.2 process CPU-s without margin and 26610.1 with the registered 15% margin, against the 32,000-s cap. No task data were generated or accessed.

Projection uses the worst-case 1,899 fit-row bound, two epochs, six A/B/seed runs, 1,024 development QEs per route, two training threads and one serving thread. Model weights were locally hash-verified; model files are outside the repository.

Reproduce from repository root after installing the pinned requirements and obtaining the registered public model revision:

```bash
python experiments/r82_typed_ir/profile_followup_resources.py --model-dir /PATH/TO/LOCAL/PINNED_MODEL --epochs 2 --fit-rows 1899
```

A PASS is a resource preflight only, not task evidence. A cap exceedance forbids task data generation under the registered design.
