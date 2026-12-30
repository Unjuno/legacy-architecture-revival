#!/usr/bin/env python3
"""Extract StepGame literal template pools and make stable disjoint split IDs."""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'third_party/stepgame_5e6aff1/Code/template.py'
OUT = ROOT / 'research/r13_template_manifest'
SEED = 2026120401
EXCLUSIONS = {
    'object1_below_object2:012': 'Rendered direction reverses under upstream helper substitution.',
    'object1_lowerleft_object2:013': '10 o’clock phrase denotes upper-left, not lower-left.',
    'object1_lowerleft_object2:019': 'Rendered inverse direction denotes upper-right, not lower-left.',
    'object1_lowerright_object2:015': 'Phrase says above/right, not below/right.',
    'object1_upleft_object2:011': 'Self-referential phrase does not identify the other entity direction.',
    'object1_upleft_object2:015': 'Phrase says right/above, not upper-left.',
    'object1_upleft_object2:026': 'Clock-face phrase denotes lower-right, not upper-left.',
}
DIRECTION = {
    'object1_left_object2': [-1, 0],
    'object1_right_object2': [1, 0],
    'object1_over_object2': [0, 1],
    'object1_below_object2': [0, -1],
    'object1_lowerleft_object2': [-1, -1],
    'object1_upright_object2': [1, 1],
    'object1_lowerright_object2': [1, -1],
    'object1_upleft_object2': [-1, 1],
}


def _replacement_order(fn: ast.FunctionDef) -> dict[str, str]:
    ret = next((n for n in fn.body if isinstance(n, ast.Return)), None)
    if ret is None:
        raise ValueError(f'missing return for {fn.name}')
    node = ret.value
    calls = []
    while isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'replace':
        if len(node.args) != 2 or not isinstance(node.args[0], ast.Constant) or not isinstance(node.args[1], ast.Name):
            raise ValueError(f'unsupported replace expression in {fn.name}')
        calls.append((node.args[0].value, node.args[1].id))
        node = node.func.value
    calls.reverse()
    result = {}
    for placeholder, argument in calls:
        if argument not in {'object_1', 'object_2'}:
            raise ValueError(f'unexpected substitution argument {argument}')
        result[argument] = placeholder
    if set(result) != {'object_1', 'object_2'}:
        raise ValueError(f'incomplete replacement mapping in {fn.name}: {result}')
    return result


def pools_from_source(path: Path) -> dict[str, tuple[list[str], dict[str, str]]]:
    tree = ast.parse(path.read_text(encoding='utf-8'))
    pools = {}
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        values = None
        for node in ast.walk(fn):
            if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == 'template_candidates'
                for target in node.targets
            ):
                values = ast.literal_eval(node.value)
                break
        if values is not None:
            if not all(isinstance(x, str) for x in values):
                raise ValueError(f'non-string candidate in {fn.name}')
            pools[fn.name] = (values, _replacement_order(fn))
    if pools.keys() != DIRECTION.keys():
        raise ValueError(f'pool names differ: {sorted(pools)}')
    return pools


def build_manifest(pools: dict[str, tuple[list[str], dict[str, str]]]) -> tuple[dict, dict]:
    inventory = {}
    split_by_id = {}
    for helper, (strings, substitutions) in sorted(pools.items()):
        records = []
        for i, template in enumerate(strings):
            template_id = f'{helper}:{i:03d}'
            exclusion = EXCLUSIONS.get(template_id)
            record = {
                'template_id': template_id,
                'source_index': i,
                'template': template,
                'object_1_placeholder': substitutions['object_1'],
                'object_2_placeholder': substitutions['object_2'],
                'object_1_relative_vector': DIRECTION[helper],
                'eligible': exclusion is None,
                'exclusion_reason': exclusion,
            }
            records.append(record)
        inventory[helper] = records
        eligible = [r for r in records if r['eligible']]
        order = list(range(len(eligible)))
        random.Random(f'{SEED}:{helper}').shuffle(order)
        n_train = int(len(order) * .60)
        n_validation = int(len(order) * .20)
        for split_name, indices in (
            ('train', order[:n_train]),
            ('validation', order[n_train:n_train+n_validation]),
            ('reserved_test', order[n_train+n_validation:]),
        ):
            for index in indices:
                split_by_id[eligible[index]['template_id']] = split_name
    # Exact duplicate strings cannot cross partitions. Resolve any conflict to
    # the split holding the largest number of copies (train wins a tie).
    duplicate_groups = {}
    for rows in inventory.values():
        for row in rows:
            if row['eligible']:
                normalized = ' '.join(row['template'].casefold().split())
                duplicate_groups.setdefault(normalized, []).append(row['template_id'])
    for ids in duplicate_groups.values():
        counts = {name: sum(split_by_id[i] == name for i in ids) for name in ('train','validation','reserved_test')}
        winner = max(counts, key=lambda name: (counts[name], name == 'train', name == 'validation'))
        for template_id in ids:
            split_by_id[template_id] = winner
    splits = {name: sorted(i for i, assigned in split_by_id.items() if assigned == name)
              for name in ('train', 'validation', 'reserved_test')}
    manifest = {
        'schema': 'r13-template-partition-v2',
        'source_repo': 'https://github.com/ShiZhengyan/StepGame',
        'source_commit': '5e6aff1563a6d7f46ee1f1aeff98b94e68c29005',
        'source_path': 'Code/template.py',
        'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'seed': SEED,
        'allocation': 'per-pool deterministic seeded shuffle; floor(0.60*n) train, floor(0.20*n) validation, remainder reserved_test; exact normalized duplicates are tied to one partition (majority split; train wins ties)',
        'excluded_template_ids': EXCLUSIONS,
        'split_template_ids': {k: sorted(v) for k, v in splits.items()},
    }
    all_ids = [r['template_id'] for rows in inventory.values() for r in rows if r['eligible']]
    if len(all_ids) != 207 or len(set(all_ids)) != 207:
        raise ValueError(f'expected 207 eligible unique IDs; got {len(all_ids)}')
    splitsets = [set(splits[k]) for k in splits]
    if any(splitsets[i] & splitsets[j] for i in range(3) for j in range(i+1, 3)):
        raise ValueError('template ID leaks across splits')
    if set.union(*splitsets) != set(all_ids):
        raise ValueError('split manifest does not cover eligible template IDs')
    normalized_partition = {}
    for helper, rows in inventory.items():
        for row in rows:
            if not row['eligible']:
                continue
            normalized = ' '.join(row['template'].casefold().split())
            split = next(k for k, values in manifest['split_template_ids'].items() if row['template_id'] in values)
            prior = normalized_partition.setdefault(normalized, split)
            if prior != split:
                raise ValueError(f'exact template text crosses split boundary: {row["template_id"]}')
    return inventory, manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true', help='write frozen inventory and manifest; refuses overwrite')
    args = parser.parse_args()
    inventory, manifest = build_manifest(pools_from_source(SOURCE))
    if args.write:
        OUT.mkdir(parents=True, exist_ok=True)
        for name, value in [('inventory.json', inventory), ('manifest.json', manifest)]:
            path = OUT / name
            if path.exists():
                raise SystemExit(f'refusing to overwrite {path}')
            path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'wrote {sum(map(len, inventory.values()))} source template IDs; 207 eligible')
    else:
        print(json.dumps({k: sum(1 for x in v if x['eligible']) for k, v in inventory.items()}, indent=2))
        print(json.dumps({k: len(v) for k, v in manifest['split_template_ids'].items()}, indent=2))

if __name__ == '__main__':
    main()
