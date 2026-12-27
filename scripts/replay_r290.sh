#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/bench.so" "$p/direct.c" && rmdir "$p"' EXIT
python "$d/r290.py" > "$p/direct.c"
cc -I"$(python -c 'import sysconfig;print(sysconfig.get_path("include"))')" "$p/direct.c" -O3 -Wall -Wextra -ffp-contract=off -shared -fPIC "$d"/{r289,r248,r235,r187,dfa5}.c -o "$p/bench.so"
python scripts/test_r248.py "$p/bench.so"
python scripts/check_r289.py "$p/bench.so"
python scripts/check_r290.py "$p/bench.so"
for run in 0 1; do
    python "$d/measure290.py" "$out" "$p/bench.so" "$run"
done
for metric in wall cpu; do
    python scripts/r290_analysis.py "$out" "$metric" > "$out/$metric.json"
    python scripts/test_r290.py "$out" "$metric"
done
