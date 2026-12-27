#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cc -O3 -shared -fPIC "$d/r167.c" -o "$tmp/rank.so"
run_layout() {
    python "$d/r168.py" "$1" "$tmp/rank.so" "$tmp/cache" "$2" "${3:-0}"
}
run_layout "$1" prepare
run_layout "$1" paired
for seed in 16801 16802 16803; do
    for arm in B P; do run_layout "$1" "$arm" "$seed"; done
done
python scripts/check_r168.py "$1" > "$1/audit.json"
