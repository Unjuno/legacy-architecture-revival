#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'unlink "$p/bench.so" && rmdir "$p"' EXIT
cc -O3 -Wall -Wextra -ffp-contract=off -shared -fPIC "$d"/{r289,r248,r235,r187,dfa5}.c -o "$p/bench.so"
python scripts/test_r248.py "$p/bench.so"
python scripts/check_r289.py "$p/bench.so"
for run in 0 1; do
    python "$d/r289.py" "$out" "$p/bench.so" "$run"
done
python scripts/r289_analysis.py "$out" > "$out/summary.json"
python scripts/test_r289.py "$out"
