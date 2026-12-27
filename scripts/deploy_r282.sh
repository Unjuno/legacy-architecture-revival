#!/bin/bash
set -eu
out=${1:?provide completed R282 fits}
test -s "$out/training.json"
test ! -e "$out/28201.jsonl"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'unlink "$p/peak" && unlink "$p/bench.so" && rmdir "$p"' EXIT
cc -Wall -Wextra -O3 -ffp-contract=off -shared -fPIC "$d/r187.c" "$d/dfa5.c" -o "$p/bench.so"
cc -Wall -Wextra -O3 -ffp-contract=off -DMEASURE -DR234 "$d/r187.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r187_deploy.py" "$out" "$p/bench.so" "$p/peak" --r282
python scripts/check_r187.py "$out" --r282 > "$out/replay.json"
python scripts/r187_analysis.py "$out" --r282 > "$out/audit.json"
python scripts/r234_cost.py "$out" --r282
