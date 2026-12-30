# R83 feature-pooling smoke attempt 001

Date: 2026-12-07. **`FAIL_SCRIPT_IMPORT`; no model was loaded.** The command created an empty redirected stdout file, preserved as [`stdout.json`](stdout.json) (0 bytes).

Command:

```bash
python scripts/r83_feature_pooling_smoke.py --model-dir /tmp/r83_bge_small_en_v1_5 > results/r83_model_resource_smoke_20261207_r2/run.json
```

Observed stderr:

```text
Traceback (most recent call last):
  File "scripts/r83_feature_pooling_smoke.py", line 11, in <module>
    from experiments.r83_logic_inference.feature_extractor import BGEOrderedSpanEncoder
ModuleNotFoundError: No module named 'experiments'
```

The runner did not place the repository root on `sys.path` when invoked as a file. This attempt made no inference, did not use any labels, and provides no resource or quality evidence. The import-path correction is in the later runner revision; any retry is archived separately.
