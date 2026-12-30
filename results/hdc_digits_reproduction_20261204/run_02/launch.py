import json, os, resource, subprocess, sys, time
from pathlib import Path
out = Path(__file__).resolve().parent
repo = Path(__file__).resolve().parents[3]
env = os.environ.copy()
env['PYTHONPATH'] = '/tmp/lar-torch'
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    env[key] = '1'
cmd = [sys.executable, str(repo/'experiments/hdc_digits/hdc_revival.py'), '--out', str(out), '--seeds', '11', '22', '33']
start = time.perf_counter()
p = subprocess.run(cmd, cwd=repo, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
elapsed = time.perf_counter()-start
(out/'run.log').write_text(p.stdout)
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
(out/'measurement.json').write_text(json.dumps({
    'command': cmd, 'exit_code': p.returncode, 'wall_seconds': elapsed,
    'child_peak_rss_kib': usage.ru_maxrss, 'platform': sys.platform,
    'ru_maxrss_units': 'KiB on Linux',
}, indent=2)+'\n')
print(p.stdout, end='')
print(f'WALL_SECONDS={elapsed:.3f} CHILD_PEAK_RSS_KIB={usage.ru_maxrss} EXIT={p.returncode}')
sys.exit(p.returncode)
