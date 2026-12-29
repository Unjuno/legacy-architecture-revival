#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$3"
git rev-parse HEAD > "$3/commit.txt"
taskset -c 2 python scripts/r659.py pack "$4" "$1" > "$3/fit.json"
arms=(fusion sparse)
for i in 0 1 2; do
  for j in 0 1; do
    name=${arms[$(((i+j)%2))]}
    taskset -c 2 python scripts/r659.py "$1" "$2" "$name" "$((65901+i))" > "$3/$name-$i.json"
  done
done
