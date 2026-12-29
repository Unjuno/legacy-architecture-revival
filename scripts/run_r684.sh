#!/bin/bash
set -eu
mkdir "$1"
git rev-parse HEAD > "$1/commit.txt"
for seed in 68201 68202 68203; do
  arms="heap pool"
  if [ "$seed" = 68202 ]; then arms="pool heap"; fi
  for arm in convert $arms; do
    taskset -c 2 python -S scripts/r684.py "$1" "$seed" "$arm"
  done
done
