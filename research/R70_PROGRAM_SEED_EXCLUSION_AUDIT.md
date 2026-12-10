# R70 program-seed exclusion audit

Date: 2026-12-06. Scope: confirm that program seeds 6803, 6827 and 6841 do not collide with R65–R69 source/protocol history or existing R65–R69 result manifests before any R70 dataset generation.

## Result

No collision was found. A JSON scan of `*manifest*.json` under current R65–R69 result directories found zero occurrences of all three seeds. A Git history search across R65–R69 source directories, the research protocol tree, and R65/R67/R68/R69 result archives returned only `f76f562`, the commit that introduced the R70 preregistration itself. No R70 dataset has been generated at the time of this audit.

## Reproduction scope and limits

The current-result scan parsed JSON manifests and searched their serialized fields for the three exact integer tokens; it did not scan arbitrary numeric measurements or prediction rows, where these numbers may occur as incidental values. The history search scans committed textual diffs in the listed research scope. The seeds are program-table sampler seeds, not arbitrary row indices.

Commands used:

```bash
python - <<'PY'
from pathlib import Path
import json, re
roots=[Path('results')/n for n in Path('results').iterdir() if re.match(r'r6[5-9]|r65|r66|r67|r68|r69',n.name)]
hits=[]
for root in roots:
    if not root.is_dir(): continue
    for p in root.rglob('*manifest*.json'):
        try: obj=json.loads(p.read_text())
        except Exception: continue
        text=json.dumps(obj)
        for seed in ('6803','6827','6841'):
            if re.search(r'(?<!\d)'+seed+r'(?!\d)',text): hits.append((str(p),seed))
print(hits)
PY
git log --all --format='%h %s' -G'(^|[^0-9])(6803|6827|6841)([^0-9]|$)' -- experiments/r65_neural_to_rule experiments/r67_multi_program experiments/r68_classical_mlp experiments/r69_query_density research results/r65_neural_to_rule_h2 results/r67_multi_program_h2 results/r68_classical_mlp_h3 results/r69_query_density_20261206_r1
```

The numeric scan was deliberately restricted to manifest and source/protocol fields; incidental matches such as example indices are not treated as a program-seed collision.
