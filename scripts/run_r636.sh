#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$3"
git rev-parse HEAD > "$3/commit.txt"
arms=(embedding student tfidf)
for i in 0 1 2; do
  for j in 0 1 2; do
    name=${arms[$(((i+j)%3))]}
    taskset -c 2 python scripts/r636.py "$1" "$2" "$name" "$((63601+i))" > "$3/$name-$i.json"
  done
done
