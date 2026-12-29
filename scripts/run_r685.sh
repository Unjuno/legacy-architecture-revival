#!/bin/bash
set -eu
mkdir "$1" "$2"
git rev-parse HEAD > "$1/commit.txt"
for d in 12 14 16 18 20; do
  for s in 68201 68202 68203; do
    for extra in 0 1; do
      taskset -c 2 python -S scripts/r685.py "$1" "$2" "$d" "$extra" "$s"
    done
  done
done
