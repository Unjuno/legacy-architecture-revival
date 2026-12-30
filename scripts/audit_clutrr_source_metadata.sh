#!/usr/bin/env bash
set -euo pipefail
repo_dir="$(mktemp -d)"
trap 'rm -rf "$repo_dir"' EXIT
git clone --quiet --no-checkout https://github.com/facebookresearch/clutrr.git "$repo_dir"
git -C "$repo_dir" checkout --quiet d045fae289d3746503677ceed7631c999202501e
test "$(git -C "$repo_dir" rev-parse HEAD)" = "d045fae289d3746503677ceed7631c999202501e"
sha256sum "$repo_dir/LICENSE" "$repo_dir/README.md" "$repo_dir/clutrr/main.py" \
  "$repo_dir/clutrr/generator.py" "$repo_dir/clutrr/relations/builder.py" \
  "$repo_dir/clutrr/relations/puzzle.py" "$repo_dir/clutrr/relations/templator.py" \
  "$repo_dir/clutrr/store/rules_store.yaml"
printf '\nTemplate payload downloader response (metadata only):\n'
curl -sSIL --max-time 30 https://cs.mcgill.ca/~ksinha4/data/cleaned_placeholders.zip
