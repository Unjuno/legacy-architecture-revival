#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cc -O3 -shared -fPIC "$d/r167.c" "$d/r169.c" -o "$tmp/rank.so"
run_layout() {
    python "$d/r170.py" "$1" "$tmp/rank.so" "$tmp/cache" "$2" "${3:-0}"
}
python scripts/test_r169.py "$tmp/rank.so"
run_layout "$1" prepare
run_layout "$1" paired
python scripts/check_r170.py "$1" > "$1/audit.json"
