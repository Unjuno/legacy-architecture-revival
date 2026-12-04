#!/usr/bin/env python3
"""Generate only the frozen R13 train or validation StepGame-style worlds."""
from __future__ import annotations
import argparse
import hashlib
import json
import platform
import random
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'research/r13_template_manifest/manifest.json'
INVENTORY = ROOT / 'research/r13_template_manifest/inventory.json'
SEEDS = {'train': 2026120402, 'validation': 2026120403}
SIZES = {'train': 5000, 'validation': 1000}
HOPS = (1, 2, 3, 4, 5)
VECTORS = {
    'object1_left_object2': (-1, 0),
    'object1_right_object2': (1, 0),
    'object1_over_object2': (0, 1),
    'object1_below_object2': (0, -1),
    'object1_lowerleft_object2': (-1, -1),
    'object1_upright_object2': (1, 1),
    'object1_lowerright_object2': (1, -1),
    'object1_upleft_object2': (-1, 1),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_revision() -> str:
    rev = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    if subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT, text=True).strip():
        raise RuntimeError('refusing to generate with modified tracked source files')
    return rev


def answer(dx: int, dy: int) -> str:
    if dy > 0:
        return 'upper-left' if dx < 0 else ('upper-right' if dx > 0 else 'above')
    if dy < 0:
        return 'lower-left' if dx < 0 else ('lower-right' if dx > 0 else 'below')
    return 'left' if dx < 0 else ('right' if dx > 0 else 'overlap')


def generate(split: str, output: Path) -> None:
    revision = clean_revision()
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    inventory = json.loads(INVENTORY.read_text(encoding='utf-8'))
    allowed = set(manifest['split_template_ids'][split])
    by_helper = {
        helper: [r for r in rows if r['template_id'] in allowed and r['eligible']]
        for helper, rows in inventory.items()
    }
    if any(not rows for rows in by_helper.values()):
        raise ValueError('a helper has no templates in this partition')
    if output.exists():
        raise FileExistsError(f'refusing to overwrite {output}')
    rng = random.Random(SEEDS[split])
    stories = []
    for story_index in range(SIZES[split]):
        hop = HOPS[story_index % len(HOPS)]
        names = rng.sample(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), hop + 1)
        coordinates = {names[0]: [0, 0]}
        edges = []
        sentence_records = []
        for edge_index in range(hop):
            target, reference = names[edge_index + 1], names[edge_index]
            helper = rng.choice(list(VECTORS))
            dx, dy = VECTORS[helper]
            x, y = coordinates[reference]
            coordinates[target] = [x + dx, y + dy]
            template = rng.choice(by_helper[helper])
            text = template['template'].replace(template['object_1_placeholder'], target)
            text = text.replace(template['object_2_placeholder'], reference)
            edge = {
                'edge_id': edge_index,
                'target': target,
                'reference': reference,
                'direction_helper': helper,
                'vector': [dx, dy],
                'template_id': template['template_id'],
                'text': text,
            }
            edges.append(edge)
            sentence_records.append(edge.copy())
        rng.shuffle(sentence_records)
        target, reference = rng.sample(names, 2)
        dx = coordinates[target][0] - coordinates[reference][0]
        dy = coordinates[target][1] - coordinates[reference][1]
        stories.append({
            'story_id': f'{split}-{story_index:05d}',
            'split': split,
            'hop_count': hop,
            'entities': names,
            'coordinates': coordinates,
            'edges': edges,
            'sentence_order': [e['edge_id'] for e in sentence_records],
            'sentences': [e['text'] for e in sentence_records],
            'query_target': target,
            'query_reference': reference,
            'question': f'What is the relation of the agent {target} to the agent {reference}?',
            'gold_answer': answer(dx, dy),
        })
    output.mkdir(parents=True)
    payload = ''.join(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n' for row in stories)
    data_path = output / 'stories.jsonl'
    data_path.write_text(payload, encoding='utf-8')
    metadata = {
        'study': 'R13 StepGame-style fresh-world H1 feasibility',
        'split': split,
        'status': 'GENERATED_MECHANICS_ONLY_MODEL_NOT_RUN',
        'seed': SEEDS[split],
        'n_stories': len(stories),
        'hop_counts': {str(k): sum(row['hop_count'] == k for row in stories) for k in HOPS},
        'source_commit': manifest['source_commit'],
        'worktree_commit': revision,
        'python': platform.python_version(),
        'platform': platform.platform(),
        'generator_sha256': sha(Path(__file__)),
        'manifest_sha256': sha(MANIFEST),
        'inventory_sha256': sha(INVENTORY),
        'stories_sha256': hashlib.sha256(payload.encode('utf-8')).hexdigest(),
        'stories_file': 'stories.jsonl',
    }
    (output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(metadata, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--split', choices=('train', 'validation'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    generate(args.split, args.output.resolve())

if __name__ == '__main__':
    main()
