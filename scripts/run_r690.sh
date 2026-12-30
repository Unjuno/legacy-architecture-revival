#!/bin/bash
set -eu
mkdir "$1"
git rev-parse HEAD > "$1/commit.txt"
arms=(0 10 14 16 lazy dag)
for i in 0 1 2; do
  for j in 0 1 2 3 4 5; do
    taskset -c 2 python -S scripts/r690.py "$1" "$((69001+i))" "${arms[$(((j+i*2)%6))]}"
  done
done
