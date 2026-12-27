#!/bin/bash
# Run from repository root, using the archived R232 acquisition records.
set -eu
out=${1:?provide an unused output directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
cc -Wall -Wextra -O3 -ffp-contract=off -shared -fPIC "$d/r187.c" "$d/dfa5.c" -o "$p/bench.so"
cc -Wall -Wextra -O3 -ffp-contract=off -DMEASURE -DR234 "$d/r187.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r234_fit.py" "$out"
python "$d/r187_deploy.py" "$out" "$p/bench.so" "$p/peak" --r234
python scripts/check_r187.py "$out" --r234 > "$out/replay.json"
python scripts/r187_analysis.py "$out" --r234 > "$out/audit.json"
python scripts/r234_cost.py "$out"
