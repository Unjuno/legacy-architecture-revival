#!/usr/bin/env bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$3"
git rev-parse HEAD > "$3/commit.txt"
pids=()
for i in 0 1 2 3; do
  taskset -c "$i" python scripts/encode_r661.py "$1" "$2" "$3" "$i" &
  pids+=("$!")
done
rc=0
for p in "${pids[@]}"; do wait "$p" || rc=1; done
exit "$rc"
