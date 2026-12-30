#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cc -O3 -shared -fPIC "$d/r167.c" "$d/r169.c" -o "$tmp/rank.so"
run_layout() {
    python "$d/r169.py" "$1" "$tmp/rank.so" "$tmp/cache" "$2" "${3:-0}"
}
python scripts/test_r169.py "$tmp/rank.so"
run_layout "$1" prepare
run_layout "$1" paired
for seed in 16901 16902 16903; do
    for arm in B F; do run_layout "$1" "$arm" "$seed"; done
done
python scripts/check_r169.py "$1" > "$1/audit.json"
