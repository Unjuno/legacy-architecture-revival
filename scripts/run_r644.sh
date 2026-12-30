#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$3"
git rev-parse HEAD > "$3/commit.txt"
taskset -c 2 python scripts/r644.py pack "$1" "$2" > "$3/build.json"
for i in 0 1 2; do
  taskset -c 2 python scripts/r644.py "$2" "$((64001+i))" > "$3/dual-$i.json"
done
python scripts/r644.py audit "$4" "$5" "$3"
