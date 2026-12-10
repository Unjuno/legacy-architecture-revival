#!/usr/bin/env python3
"""Independent audit of R13 lexical and DistilBERT relation/path outputs."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict, deque
from pathlib import Path

import numpy as np
from huggingface_hub import hf_hub_download
from threadpoolctl import threadpool_limits
from transformers import AutoConfig, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
RELATIONS = (
    ('object1_left_object2', (-1, 0)), ('object1_right_object2', (1, 0)),
    ('object1_over_object2', (0, 1)), ('object1_below_object2', (0, -1)),
    ('object1_lowerleft_object2', (-1, -1)), ('object1_upright_object2', (1, 1)),
    ('object1_lowerright_object2', (1, -1)), ('object1_upleft_object2', (-1, 1)),
)
VEC_ID = {tuple(v): i for i, (_, v) in enumerate(RELATIONS)}
ID_VEC = [tuple(v) for _, v in RELATIONS]
VERB_RE = re.compile(r'\b(?:is|are|sits|sitting|placed|positioned|located|presents|present|rests|lies)\b', re.I)
ENTITY_RE = re.compile(r'\b(TARGET|REFERENCE)\b', re.I)
DIRECTION_RE = (
    (re.compile(r'\bleft\b|\bwest\b', re.I), (-1, 0)),
    (re.compile(r'\bright\b|\beast\b', re.I), (1, 0)),
    (re.compile(r'\babove\b|\bover\b|\btop\b|\bupper\b|\bnorth\b|\bup\b', re.I), (0, 1)),
    (re.compile(r'\bbelow\b|\bunder\b|\bbottom\b|\blower\b|\bsouth\b|\bdown\b', re.I), (0, -1)),
)
CLOCK = re.compile(r'\b(12|11|10|[1-9])\s*(?::\s*00|:\s*\d\d)?\s*(?:o[’\']clock|position\b|between\b)', re.I)
CLOCK_PAIR = re.compile(r'\bbetween\s+(10|11|[1-9])\s*(?:and|[-–])\s*(10|11|[1-9])\b', re.I)
CLOCK_VEC = {1:(1,1),2:(1,1),3:(1,0),4:(1,-1),5:(1,-1),6:(0,-1),
             7:(-1,-1),8:(-1,-1),9:(-1,0),10:(-1,1),11:(-1,1),12:(0,1)}
LABELS = ('upper-left','above','upper-right','left','overlap','right','lower-left','below','lower-right')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def qa_label(dx, dy):
    if dy > 0: return 'upper-left' if dx < 0 else ('upper-right' if dx > 0 else 'above')
    if dy < 0: return 'lower-left' if dx < 0 else ('lower-right' if dx > 0 else 'below')
    return 'left' if dx < 0 else ('right' if dx > 0 else 'overlap')


def independent_lexical_prediction(sentence):
    candidates = []
    for pattern, vector in DIRECTION_RE:
        candidates.extend((match.start(), match.end(), vector) for match in pattern.finditer(sentence))
    for match in CLOCK.finditer(sentence):
        candidates.append((match.start(), match.end(), CLOCK_VEC[int(match.group(1))]))
    for match in CLOCK_PAIR.finditer(sentence):
        a, b = int(match.group(1)), int(match.group(2))
        if {a, b} == {10, 11}: vector = (-1, 1)
        elif {a, b} == {1, 2}: vector = (1, 1)
        elif {a, b} == {7, 8}: vector = (-1, -1)
        elif {a, b} == {4, 5}: vector = (1, -1)
        else: continue
        candidates.append((match.start(), match.end(), vector))
    if not candidates: return None
    entities = [(m.start(), m.group(1).upper()) for m in ENTITY_RE.finditer(sentence)]
    horizontal, vertical = [], []
    for begin, finish, (x, y) in candidates:
        verbs = list(VERB_RE.finditer(sentence[:begin]))
        subject_pos = None
        if verbs:
            last_verb = verbs[-1]
            before = [entry for entry in entities if entry[0] < last_verb.start()]
            after = [entry for entry in entities if last_verb.end() <= entry[0] < begin]
            if before: subject_pos = before[-1][0]
            elif after: subject_pos = after[0][0]
            segment = sentence[last_verb.end():begin]
            for marker_boundary in [m.start() for m in re.finditer(r'[,;]|\band\b', segment, re.I)]:
                absolute = last_verb.end() + marker_boundary
                reset = [entry for entry in entities if absolute < entry[0] < begin]
                if reset: subject_pos = reset[-1][0]
        else:
            before = [entry for entry in entities if entry[0] < begin]
            after = [entry for entry in entities if entry[0] >= finish]
            if before: subject_pos = before[-1][0]
            elif after: subject_pos = after[0][0]
        subject = next((role for pos, role in entities if pos == subject_pos), None)
        if subject not in ('TARGET', 'REFERENCE'): continue
        polarity = 1 if subject == 'TARGET' else -1
        if x: horizontal.append(polarity * x)
        if y: vertical.append(polarity * y)
    if len(set(horizontal)) > 1 or len(set(vertical)) > 1: return None
    dx = horizontal[0] if horizontal else 0
    dy = vertical[0] if vertical else 0
    return VEC_ID.get((dx, dy))


def route_story(story, relation_by_edge):
    graph = defaultdict(list)
    for edge in story['edges']:
        relation = relation_by_edge.get(edge['edge_id'])
        if relation is None: return None
        dx, dy = ID_VEC[relation]
        graph[edge['reference']].append((edge['target'], (dx, dy)))
        graph[edge['target']].append((edge['reference'], (-dx, -dy)))
    start, finish = story['query_reference'], story['query_target']
    queue = deque([(start, (0, 0))])
    seen = {start}
    while queue:
        node, delta = queue.popleft()
        if node == finish: return qa_label(*delta)
        for neighbor, step in graph[node]:
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor, (delta[0]+step[0], delta[1]+step[1])))
    return None


def route_scores(stories, edge_rows, relation_predictions):
    indexed = defaultdict(dict)
    for row, pred in zip(edge_rows, relation_predictions):
        indexed[row['story_id']][row['edge_id']] = None if pred is None else int(pred)
    output, correct, abstain = [], 0, 0
    for story in stories:
        predicted = route_story(story, indexed[story['story_id']])
        gold = story['gold_answer']
        if predicted is None: abstain += 1
        exact = predicted == gold
        correct += int(exact)
        output.append({'story_id': story['story_id'], 'prediction': predicted, 'gold': gold, 'correct': exact})
    return correct / len(stories), abstain, output


def make_lexical_texts(stories, inventory, allowed_ids):
    by_id = {row['template_id']: row for pool in inventory.values() for row in pool}
    rows, texts = [], []
    for story in stories:
        for edge in story['edges']:
            assert edge['template_id'] in allowed_ids
            template = by_id[edge['template_id']]
            text = template['template'].replace(template['object_1_placeholder'], ' TARGET ')
            text = text.replace(template['object_2_placeholder'], ' REFERENCE ')
            rows.append({'story_id':story['story_id'], 'edge_id':edge['edge_id'],
                         'target':edge['target'], 'reference':edge['reference'],
                         'template_id':edge['template_id'],
                         'gold_relation_id':VEC_ID[tuple(edge['vector'])]})
            texts.append(text)
    return rows, texts


def audit(run: Path, train_dir: Path, validation_dir: Path):
    metadata = json.loads((run / 'metadata.json').read_text(encoding='utf-8'))
    assert metadata['status'] == 'VALIDATION_CANDIDATE_SCREEN'
    assert metadata['r13_test_generated'] is False and metadata['all_official_data_splits_accessed'] is False
    assert len(metadata['source_revision']) == 40
    assert metadata['runner_sha256'] == digest(ROOT / 'experiments/r13_stepgame_relation/run_feasibility.py')
    assert metadata['model_id'] == 'distilbert/distilbert-base-uncased'
    assert metadata['model_revision'] == '12040accade4e8a0f71eabdb258fecc2e7e948be'
    assert metadata['model_license'] == 'apache-2.0'
    tokenizer = AutoTokenizer.from_pretrained(metadata['model_id'], revision=metadata['model_revision'], use_fast=True)
    prior_size = len(tokenizer)
    tokenizer.add_special_tokens({'additional_special_tokens': ['[unused0]', '[unused1]']})
    config = AutoConfig.from_pretrained(metadata['model_id'], revision=metadata['model_revision'])
    assert len(tokenizer) == prior_size == metadata['tokenizer_size'] == config.vocab_size
    assert metadata['new_vocabulary_rows'] == 0
    assert metadata['tokenizer_markers_registered_as_special'] == ['[unused0]', '[unused1]']
    assert tokenizer.convert_tokens_to_ids('[unused0]') == metadata['target_marker_id']
    assert tokenizer.convert_tokens_to_ids('[unused1]') == metadata['reference_marker_id']
    model_files_checked = 0
    for record in metadata['model_file_inventory']:
        cached = Path(hf_hub_download(metadata['model_id'], record['filename'], revision=metadata['model_revision']))
        assert cached.stat().st_size == record['bytes'] and digest(cached) == record['sha256']
        model_files_checked += 1
    attempt_status = json.loads((run / 'attempt_status.json').read_text(encoding='utf-8'))
    assert attempt_status['status'] == 'COMPLETE' and attempt_status['metadata_sha256'] == digest(run / 'metadata.json')
    train_meta = json.loads((train_dir / 'metadata.json').read_text(encoding='utf-8'))
    val_meta = json.loads((validation_dir / 'metadata.json').read_text(encoding='utf-8'))
    assert metadata['train_stories_sha256'] == train_meta['stories_sha256']
    assert metadata['validation_stories_sha256'] == val_meta['stories_sha256']
    train_stories = jsonl(train_dir / 'stories.jsonl')
    val_stories = jsonl(validation_dir / 'stories.jsonl')
    inventory = json.loads((ROOT / 'research/r13_template_manifest/inventory.json').read_text(encoding='utf-8'))
    manifest_path = ROOT / 'research/r13_template_manifest/manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    inventory_path = ROOT / 'research/r13_template_manifest/inventory.json'
    assert metadata['template_manifest_sha256'] == digest(manifest_path)
    assert metadata['template_inventory_sha256'] == digest(inventory_path)
    train_rows, train_texts = make_lexical_texts(
        train_stories, inventory, set(manifest['split_template_ids']['train']))
    val_rows, val_texts = make_lexical_texts(
        val_stories, inventory, set(manifest['split_template_ids']['validation']))
    assert len(train_rows) == metadata['n_train_relation_rows']
    assert len(val_rows) == metadata['n_validation_relation_rows']
    train_feature_path, val_feature_path = run / 'features_train.npz', run / 'features_validation.npz'
    heads_path = run / 'heads.npz'
    for path in (train_feature_path, val_feature_path, heads_path):
        assert path.exists()
    assert digest(train_feature_path) == metadata['features_train_sha256']
    assert digest(val_feature_path) == metadata['features_validation_sha256']
    assert digest(heads_path) == metadata['heads_sha256']
    train_x = np.load(train_feature_path)['features'].astype(np.float32)
    val_x = np.load(val_feature_path)['features'].astype(np.float32)
    assert train_x.shape == (len(train_rows), 2304) and val_x.shape == (len(val_rows), 2304)
    assert np.isfinite(train_x).all() and np.isfinite(val_x).all()
    y_train = np.asarray([r['gold_relation_id'] for r in train_rows])
    y_val = np.asarray([r['gold_relation_id'] for r in val_rows])
    heads = np.load(heads_path)
    seeds = [str(x) for x in metadata['fit_seeds']]
    b_train_internal, b_val = {}, {}
    for seed in seeds:
        classes = heads[f'{seed}_classes']
        with threadpool_limits(limits=1):
            train_scores = train_x @ heads[f'{seed}_coef'].T + heads[f'{seed}_intercept']
            val_scores = val_x @ heads[f'{seed}_coef'].T + heads[f'{seed}_intercept']
        b_train_internal[seed] = np.asarray(classes)[np.argmax(train_scores, axis=1)]
        b_val[seed] = np.asarray(classes)[np.argmax(val_scores, axis=1)]
    edge_path = run / 'validation_edge_predictions.jsonl'
    story_path = run / 'validation_story_predictions.json'
    internal_path = run / 'internal_holdout_predictions.jsonl'
    assert digest(edge_path) == metadata['validation_edge_predictions_sha256']
    assert digest(story_path) == metadata['validation_story_predictions_sha256']
    assert digest(internal_path) == metadata['internal_holdout_predictions_sha256']
    edge_results = jsonl(edge_path)
    assert len(edge_results) == len(val_rows)
    a_val = [independent_lexical_prediction(text) for text in val_texts]
    a_train = [independent_lexical_prediction(text) for text in train_texts]
    for idx, (saved, expected) in enumerate(zip(edge_results, val_rows)):
        for key in ('story_id','edge_id','target','reference','template_id','gold_relation_id'):
            assert saved[key] == expected[key]
        assert saved['A_relation_prediction'] == a_val[idx]
        for seed in seeds:
            assert saved[f'B_{seed}_relation_prediction'] == int(b_val[seed][idx])
    saved_internal = jsonl(internal_path)
    train_row_index = {(row['story_id'],row['edge_id']):i for i,row in enumerate(train_rows)}
    saved_holdout = {(str(seed),story,edge):pred for seed,story,edge,pred in
                     ((x['seed'],x['story_id'],x['edge_id'],x['prediction']) for x in saved_internal)}
    assert len(saved_holdout) == len(saved_internal)
    for seed in seeds:
        split = metadata['head_internal_holdout'][seed]
        fit_ids, hold_ids = set(split['fit_story_ids']), set(split['holdout_story_ids'])
        all_ids = {x['story_id'] for x in train_stories}
        assert not fit_ids & hold_ids and fit_ids | hold_ids == all_ids
        idxs = [i for i,r in enumerate(train_rows) if r['story_id'] in hold_ids]
        gold = y_train[idxs]
        pred = b_train_internal[seed][idxs]
        assert abs(float(np.mean(pred == gold)) - split['holdout_relation_accuracy']) < 1e-10
        expected_rows = sum(story['hop_count'] for story in train_stories if story['story_id'] in hold_ids)
        assert len(idxs) == expected_rows
        for i in idxs:
            row = train_rows[i]
            assert saved_holdout[(seed,row['story_id'],row['edge_id'])] == int(b_train_internal[seed][i])
    a_acc, a_abstain, a_story = route_scores(val_stories,val_rows,a_val)
    b_story = {}
    b_acc = {}
    b_abstain = {}
    for seed in seeds:
        acc, abstain, details = route_scores(val_stories,val_rows,b_val[seed])
        b_acc[seed], b_abstain[seed], b_story[seed] = acc, abstain, details
    o_acc, _, o_story = route_scores(val_stories,val_rows,y_val)
    saved_stories = json.loads(story_path.read_text(encoding='utf-8'))
    assert saved_stories['A'] == a_story and saved_stories['O'] == o_story
    for seed in seeds: assert saved_stories[f'B_{seed}'] == b_story[seed]
    a_relation_acc = float(np.mean(np.asarray(a_val,dtype=object) == y_val))
    a_coverage = float(np.mean([x is not None for x in a_val]))
    a_train_acc = float(np.mean(np.asarray(a_train,dtype=object) == y_train))
    a_train_coverage = float(np.mean([x is not None for x in a_train]))
    b_rel = {seed:float(np.mean(b_val[seed] == y_val)) for seed in seeds}
    assert abs(metadata['validation_path_accuracy']['A'] - a_acc) < 1e-12
    assert abs(metadata['validation_path_accuracy']['O'] - o_acc) < 1e-12
    assert metadata['validation_path_accuracy']['B_by_seed'] == b_acc
    assert metadata['validation_path_accuracy']['A_abstained_stories'] == a_abstain
    assert metadata['validation_path_accuracy']['B_abstained_stories'] == b_abstain
    assert abs(metadata['validation_relation_screen']['A_accuracy_including_abstention'] - a_relation_acc) < 1e-12
    assert abs(metadata['validation_relation_screen']['A_coverage'] - a_coverage) < 1e-12
    assert abs(metadata['train_relation_screen']['A'] - a_train_acc) < 1e-12
    assert abs(metadata['train_relation_screen']['A_coverage'] - a_train_coverage) < 1e-12
    for seed in seeds:
        assert abs(metadata['validation_relation_screen'][f'B_{seed}_accuracy'] - b_rel[seed]) < 1e-12
    mean_b = float(np.mean(list(b_acc.values())))
    candidate = all(x >= .85 for x in b_acc.values()) and mean_b >= .85 and a_acc <= .90 and o_acc == 1.0
    assert metadata['candidate_gate']['all_seed_B_at_least_0_85'] == all(x >= .85 for x in b_acc.values())
    assert metadata['candidate_gate']['mean_B_at_least_0_85'] == (mean_b >= .85)
    assert metadata['candidate_gate']['A_at_most_0_90'] == (a_acc <= .90)
    assert metadata['candidate_gate']['O_equals_1'] == (o_acc == 1.0)
    assert metadata['candidate_gate']['passes_before_independent_audit'] == candidate
    assert metadata['candidate_gate']['independent_verifier_pending'] is True
    assert metadata['candidate_gate']['reserved_test_generated'] is False
    print(json.dumps({
        'status':'PASS', 'validation_stories':len(val_stories),
        'validation_edges':len(val_rows), 'feature_dimensions':int(val_x.shape[1]),
        'relation_output_mismatches':0, 'story_path_output_mismatches':0,
        'A_relation_accuracy':a_relation_acc, 'A_relation_coverage':a_coverage,
        'A_path_accuracy':a_acc, 'A_path_abstentions':a_abstain,
        'B_relation_accuracy':b_rel, 'B_path_accuracy':b_acc,
        'O_path_accuracy':o_acc, 'mean_B_path_accuracy':mean_b,
        'model_checkpoint_files_verified':model_files_checked,
        'candidate_gate_pass':candidate, 'reserved_test_generated':False,
        'validation_answer_counts':dict(Counter(x['gold_answer'] for x in val_stories)),
    },indent=2))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--train',type=Path,required=True)
    parser.add_argument('--validation',type=Path,required=True)
    args=parser.parse_args()
    audit(args.run.resolve(),args.train.resolve(),args.validation.resolve())

if __name__=='__main__':
    main()
