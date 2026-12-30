# R6 RETE/TREAT matcher diagnostic

The module is a bounded positive-conjunctive matcher prototype. It intentionally omits negation, production actions, firing, and conflict resolution; use “RETE-style” and “TREAT-style”, not claims of complete OPS5 implementations.

## Reproduction

```bash
python experiments/rete_treat/run_update_benchmark.py --out results/rete_treat_update_20261204_r3_reproduction --seeds 11 23 37 41 59
python scripts/verify_rete_treat_update.py results/rete_treat_update_20261204_r3_reproduction
python scripts/analyze_rete_treat_update.py results/rete_treat_update_20261204_r3_reproduction
```

`run_update_benchmark.py` generates and saves the workload files before timing. Each timed invocation reloads JSON, constructs the matcher, returns initial activations, processes 60 updates, retrieves all current activations, and canonicalizes output. It discards one warm-up per method, uses three timed repetitions per seed, and rotates method order. The all-facts oracle runs outside timers. `measure_state.py` is a separate one-seed/one-method process used to record peak RSS and maximum canonical serialized state bytes; the archive's memory replay commands can be run with:

```bash
python - <<'PY'
import json, subprocess, sys
from pathlib import Path
root=Path('results/rete_treat_update_20261204_r3_reproduction')
out=[]
for seed in (11,23,37,41,59):
    for method in ('rete_style','treat_style','indexed_recompute'):
        p=subprocess.run([sys.executable,'experiments/rete_treat/measure_state.py',str(seed),method,str(root/f'workload_seed_{seed}.json')],check=True,text=True,capture_output=True)
        out.append(json.loads(p.stdout))
(root/'memory_metrics.json').write_text(json.dumps(out,indent=2)+'\n')
PY
```

The direct matcher has no third-party dependencies. Python version, host and measurement details are saved per run. Keep every run in a fresh output directory.


## R6b follow-up

The follow-up [preregistration](../../research/R6_RETE_TREAT_SWEEP_PLAN.md) adds an adaptive argument-indexed join-order recompute baseline and four update-locality regimes across two scales. `update_match_v2.py` and `run_update_scale_sweep.py` are the registered implementation. The plan, runner, verifier and analysis were committed in `f5e1401` before generation; the resulting r1 archive is independently audited in `results/rete_treat_update_sweep_20261204_r1/README.md`.

R6b reproduction, after its frozen implementation commit:

```bash
python experiments/rete_treat/run_update_scale_sweep.py --out results/rete_treat_update_sweep_RUN_ID
python - <<'PYCODE'
import json, subprocess, sys
from pathlib import Path
root=Path('results/rete_treat_update_sweep_RUN_ID')
cfg=json.loads((root/'config.json').read_text()); out=[]
for scale,spec in cfg['scales'].items():
    for regime in cfg['regimes']:
        for seed in cfg['seeds']:
            workload=root/f'workload_{scale}_{regime}_seed{seed}.json'
            for method in ('rete_style','treat_style','adaptive_join_recompute'):
                p=subprocess.run([sys.executable,'experiments/rete_treat/measure_state_v2.py',scale,regime,str(seed),method,str(workload)],check=True,text=True,capture_output=True)
                out.append(json.loads(p.stdout))
(root/'memory_metrics.json').write_text(json.dumps(out,indent=2)+'\\n')
PYCODE
python scripts/verify_rete_treat_sweep.py results/rete_treat_update_sweep_RUN_ID
python scripts/analyze_rete_treat_sweep.py results/rete_treat_update_sweep_RUN_ID
```
