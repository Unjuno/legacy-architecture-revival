#!/bin/bash
set -eu
mkdir "$1"
git rev-parse HEAD > "$1/commit.txt"
arms=(0 10 14 16 dag)
for i in 0 1 2; do
  s=$((68201+i))
  cp "$2/20-19-$s.dag" "$1/$s.dag"
  for j in 0 1 2 3 4; do
    taskset -c 2 python -S scripts/r689.py "$1" "$s" "${arms[$(((i+j)%5))]}"
  done
done
