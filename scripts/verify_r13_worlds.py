#!/usr/bin/env python3
"""Independent geometry, rendering, and fixed-executor audit for R13 worlds."""
from __future__ import annotations
import argparse
import hashlib
import json
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / 'research/r13_template_manifest/inventory.json'
MANIFEST = ROOT / 'research/r13_template_manifest/manifest.json'
VECTORS = {
    'object1_left_object2': (-1, 0), 'object1_right_object2': (1, 0),
    'object1_over_object2': (0, 1), 'object1_below_object2': (0, -1),
    'object1_lowerleft_object2': (-1, -1), 'object1_upright_object2': (1, 1),
    'object1_lowerright_object2': (1, -1), 'object1_upleft_object2': (-1, 1),
}
SEEDS = {'train': 2026120402, 'validation': 2026120403}
SIZES = {'train': 5000, 'validation': 1000}
LABELS = {'upper-left','above','upper-right','left','overlap','right','lower-left','below','lower-right'}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def label(vector):
    x, y = vector
    if y > 0:
        return 'upper-left' if x < 0 else ('upper-right' if x > 0 else 'above')
    if y < 0:
        return 'lower-left' if x < 0 else ('lower-right' if x > 0 else 'below')
    return 'left' if x < 0 else ('right' if x > 0 else 'overlap')


def route(adjacency, start, end):
    todo = deque([(start, (0, 0))])
    visited = {start}
    while todo:
        node, displacement = todo.popleft()
        if node == end:
            return displacement
        for neighbor, delta in adjacency[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                todo.append((neighbor, (displacement[0] + delta[0], displacement[1] + delta[1])))
    raise AssertionError(f'no graph path {start}->{end}')


def audit(directory: Path):
    metadata = json.loads((directory / 'metadata.json').read_text(encoding='utf-8'))
    split = metadata['split']
    assert split in SEEDS and metadata['status'] == 'GENERATED_MECHANICS_ONLY_MODEL_NOT_RUN'
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    inventory = json.loads(INVENTORY.read_text(encoding='utf-8'))
    assert metadata['source_commit'] == manifest['source_commit']
    assert len(metadata['worktree_commit']) == 40
    assert metadata['generator_sha256'] == digest(ROOT / 'scripts/generate_r13_worlds.py')
    assert metadata['manifest_sha256'] == digest(MANIFEST)
    assert metadata['inventory_sha256'] == digest(INVENTORY)
    data_path = directory / 'stories.jsonl'
    assert metadata['stories_sha256'] == digest(data_path)
    rows = [json.loads(line) for line in data_path.read_text(encoding='utf-8').splitlines()]
    assert len(rows) == SIZES[split] == metadata['n_stories']
    assert metadata['seed'] == SEEDS[split]
    assert metadata['hop_counts'] == {str(k): SIZES[split] // 5 for k in range(1, 6)}
    templates = {r['template_id']: r for pool in inventory.values() for r in pool}
    allowed = set(manifest['split_template_ids'][split])
    total_edges = 0
    question_labels = Counter()
    route_pairs = 0
    for index, row in enumerate(rows):
        assert row['story_id'] == f'{split}-{index:05d}' and row['split'] == split
        assert row['hop_count'] == index % 5 + 1
        names = row['entities']
        assert len(names) == row['hop_count'] + 1 == len(set(names))
        assert set(row['coordinates']) == set(names)
        assert row['coordinates'][names[0]] == [0, 0]
        assert len(row['edges']) == row['hop_count']
        assert sorted(row['sentence_order']) == list(range(row['hop_count']))
        assert len(row['sentences']) == row['hop_count']
        adjacency = {name: [] for name in names}
        coords = {names[0]: (0, 0)}
        for edge_id, edge in enumerate(row['edges']):
            assert edge['edge_id'] == edge_id
            assert edge['reference'] == names[edge_id] and edge['target'] == names[edge_id + 1]
            helper = edge['direction_helper']
            vector = VECTORS[helper]
            assert tuple(edge['vector']) == vector
            template = templates[edge['template_id']]
            assert template['eligible'] and edge['template_id'] in allowed
            text = template['template'].replace(template['object_1_placeholder'], edge['target'])
            text = text.replace(template['object_2_placeholder'], edge['reference'])
            assert edge['text'] == text
            assert template['object_1_relative_vector'] == list(vector)
            px, py = coords[edge['reference']]
            coords[edge['target']] = (px + vector[0], py + vector[1])
            adjacency[edge['reference']].append((edge['target'], vector))
            adjacency[edge['target']].append((edge['reference'], (-vector[0], -vector[1])))
        assert row['sentences'] == [row['edges'][i]['text'] for i in row['sentence_order']]
        assert {k: list(v) for k, v in coords.items()} == row['coordinates']
        target, reference = row['query_target'], row['query_reference']
        assert target in names and reference in names and target != reference
        assert row['question'] == f'What is the relation of the agent {target} to the agent {reference}?'
        gold_xy = (coords[target][0] - coords[reference][0], coords[target][1] - coords[reference][1])
        gold = label(gold_xy)
        assert gold in LABELS and row['gold_answer'] == gold
        # Exhaustively check the fixed graph executor for every ordered entity pair.
        for source in names:
            for destination in names:
                predicted = route(adjacency, source, destination)
                expected = (coords[destination][0] - coords[source][0],
                            coords[destination][1] - coords[source][1])
                assert predicted == expected
                route_pairs += 1
        question_labels[gold] += 1
        total_edges += len(row['edges'])
    print(json.dumps({
        'status': 'PASS', 'split': split, 'stories': len(rows), 'edges': total_edges,
        'all_pair_executor_checks': route_pairs, 'O_question_accuracy': 1.0,
        'question_answer_counts': dict(sorted(question_labels.items())),
        'source_templates_used': len({e['template_id'] for r in rows for e in r['edges']}),
        'stories_sha256': metadata['stories_sha256'],
    }, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    args = parser.parse_args()
    audit(args.input.resolve())

if __name__ == '__main__':
    main()
