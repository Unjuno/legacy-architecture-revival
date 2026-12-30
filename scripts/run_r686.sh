#!/bin/bash
set -eu
mkdir "$3"
git rev-parse HEAD > "$3/commit.txt"
for f in "$1"/[12]*.json; do
  taskset -c 3 python -S scripts/r686.py "$f" "$2" "$3"
done
