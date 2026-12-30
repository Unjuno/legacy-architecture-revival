#!/bin/bash
set -eu
mkdir "$1"
git rev-parse HEAD > "$1/commit.txt"
for width in 128 512; do
  d="$1/$width"
  mkdir "$d"
  for s in 68201 68202 68203; do
    taskset -c 2 python -S scripts/r682.py "$s" "$d" 17 "$width"
  done
  taskset -c 2 python -S scripts/check_r682.py "$d" "$width" 17
done
