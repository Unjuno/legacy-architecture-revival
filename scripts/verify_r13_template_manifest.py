#!/usr/bin/env python3
"""Independent checks for the frozen R13 template inventory and partition."""
from __future__ import annotations
import ast
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'research/r13_template_manifest'
SOURCE = ROOT / 'third_party/stepgame_5e6aff1/Code/template.py'
EXPECTED_SUBSTITUTIONS = {
    'object1_left_object2': ('AA', 'BB'),
    'object1_right_object2': ('BB', 'AA'),
    'object1_over_object2': ('AA', 'BB'),
    'object1_below_object2': ('BB', 'AA'),
    'object1_lowerleft_object2': ('AA', 'BB'),
    'object1_upright_object2': ('BB', 'AA'),
    'object1_lowerright_object2': ('AA', 'BB'),
    'object1_upleft_object2': ('BB', 'AA'),
}
EXCLUDED = {
    'object1_below_object2:012', 'object1_lowerleft_object2:013',
    'object1_lowerleft_object2:019', 'object1_lowerright_object2:015',
    'object1_upleft_object2:011', 'object1_upleft_object2:015',
    'object1_upleft_object2:026',
}


def get_original_pools():
    tree = ast.parse(SOURCE.read_text(encoding='utf-8'))
    result = {}
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        for node in ast.walk(fn):
            if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == 'template_candidates'
                for target in node.targets
            ):
                result[fn.name] = ast.literal_eval(node.value)
                break
        if fn.name in EXPECTED_SUBSTITUTIONS:
            expression = next(n for n in fn.body if isinstance(n, ast.Return)).value
            actual = {}
            while isinstance(expression, ast.Call) and isinstance(expression.func, ast.Attribute):
                if expression.func.attr != 'replace':
                    break
                placeholder, argument = expression.args
                actual[argument.id] = placeholder.value
                expression = expression.func.value
            assert (actual['object_1'], actual['object_2']) == EXPECTED_SUBSTITUTIONS[fn.name]
    return result


def audit():
    inventory = json.loads((BASE / 'inventory.json').read_text(encoding='utf-8'))
    manifest = json.loads((BASE / 'manifest.json').read_text(encoding='utf-8'))
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == manifest['source_sha256']
    assert manifest['source_commit'] == '5e6aff1563a6d7f46ee1f1aeff98b94e68c29005'
    originals = get_original_pools()
    assert set(inventory) == set(EXPECTED_SUBSTITUTIONS) == set(originals)
    assignment = {}
    all_eligible = set()
    text_splits = defaultdict(set)
    for helper, original in originals.items():
        rows = inventory[helper]
        assert len(rows) == len(original)
        placeholder1, placeholder2 = EXPECTED_SUBSTITUTIONS[helper]
        for i, (text, row) in enumerate(zip(original, rows)):
            tid = f'{helper}:{i:03d}'
            assert row['template_id'] == tid and row['source_index'] == i
            assert row['template'] == text
            assert row['object_1_placeholder'] == placeholder1
            assert row['object_2_placeholder'] == placeholder2
            assert row['eligible'] == (tid not in EXCLUDED)
            if tid in EXCLUDED:
                assert row['exclusion_reason']
            else:
                all_eligible.add(tid)
                tokenized = text.replace(placeholder1, 'TARGET').replace(placeholder2, 'REFERENCE')
                assert 'TARGET' in tokenized and 'REFERENCE' in tokenized
    for split, ids in manifest['split_template_ids'].items():
        for tid in ids:
            assert tid in all_eligible
            assert tid not in assignment
            assignment[tid] = split
    assert set(assignment) == all_eligible and len(all_eligible) == 207
    for helper, rows in inventory.items():
        for row in rows:
            if not row['eligible']:
                continue
            normalized = ' '.join(row['template'].casefold().split())
            text_splits[normalized].add(assignment[row['template_id']])
    assert all(len(splits) == 1 for splits in text_splits.values())
    counts = {helper: {s: sum(assignment.get(r['template_id']) == s for r in rows)
                       for s in manifest['split_template_ids']}
              for helper, rows in inventory.items()}
    assert all(min(counts[h].values()) >= 3 for h in counts)
    print(json.dumps({
        'status': 'PASS', 'source_sha256': manifest['source_sha256'],
        'source_template_ids': sum(map(len, inventory.values())),
        'eligible_template_ids': len(all_eligible), 'excluded': len(EXCLUDED),
        'unique_exact_texts': len(text_splits),
        'partition_counts': {k: len(v) for k, v in manifest['split_template_ids'].items()},
        'per_pool_counts': counts,
        'exact_text_cross_partition_groups': sum(len(x) > 1 for x in text_splits.values()),
    }, indent=2))

if __name__ == '__main__':
    audit()
