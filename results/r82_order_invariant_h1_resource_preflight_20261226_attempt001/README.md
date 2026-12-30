# R82 fresh H1 resource preflight — attempt 001

Status: **NOT_RUN_RESOURCE_LIMIT**. The data-free profile ran from clean source commit `87493649d5fb3498a65463b1d1599fee4b51cd04` using the pinned public model snapshot. Its conservative three-seed/two-route estimate with the preregistered 15% margin is 56690.5 process CPU-seconds, above the frozen 32000 second cap. Therefore the H1 follow-up stops before task-data generation; no fit/development data, labels, or predictions were created or accessed.

Profile settings use two training threads, one serving thread, batch four, 3,105 fit steps per route, 1,024 development QEs per route and six paired route/seed runs. The projection is a data-free resource estimate, not task performance. The pinned model was fetched from its public Hugging Face revision and its safetensors digest was verified by the profile; model files are not redistributed here.

Reproduce after installing `experiments/r82_typed_ir/requirements-lock.txt` and downloading the registered model revision locally:

```bash
python experiments/r82_typed_ir/profile_followup_resources.py --model-dir /PATH/TO/LOCAL/PINNED_MODEL
```

The command is expected to exit 1 with `REGISTERED_RESOURCE_CAP_EXCEEDED` when the frozen budget fails. Exact output, environment and source hashes are included. No preregistered compute cap or quality threshold was changed. H1 is `NOT_RUN_RESOURCE_LIMIT`; H2/H3 and historical-cause claims remain untouched.
