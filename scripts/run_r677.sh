#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir "$1"
git rev-parse HEAD > "$1/commit.txt"
arms=(scan packed lazy factored)
for d in 10 12 14 16; do
  for r in 0 1 2; do
    for j in 0 1 2 3; do
      taskset -c 2 python scripts/r677.py "$1" "$d" "${arms[$(((j+r)%4))]}" "$((67701+r))"
    done
  done
done
