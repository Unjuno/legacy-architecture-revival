#!/usr/bin/env python3
"""R13 train/validation-only relation extraction and fixed-executor screen."""
from __future__ import annotations
import argparse
import hashlib
import json
import platform
import random
import re
import resource
import subprocess
import time
from collections import Counter, defaultdict, deque
from pathlib import Path

import numpy as np
import torch
from huggingface_hub import hf_hub_download
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from threadpoolctl import threadpool_limits
from transformers import AutoModel, AutoTokenizer

ROOT = Path(__file__).resolve().parents[2]
MODEL_ID = 'distilbert/distilbert-base-uncased'
MODEL_REVISION = '12040accade4e8a0f71eabdb258fecc2e7e948be'
FIT_SEEDS = (17, 23, 41)
SEED_SPLITS = {'train': 2026120402, 'validation': 2026120403}
RELATIONS = (
    ('object1_left_object2', (-1, 0)),
    ('object1_right_object2', (1, 0)),
    ('object1_over_object2', (0, 1)),
    ('object1_below_object2', (0, -1)),
    ('object1_lowerleft_object2', (-1, -1)),
    ('object1_upright_object2', (1, 1)),
    ('object1_lowerright_object2', (1, -1)),
    ('object1_upleft_object2', (-1, 1)),
)
LABEL_TO_ID = {name: i for i, (name, _) in enumerate(RELATIONS)}
VECTOR_TO_ID = {tuple(vector): i for i, (_, vector) in enumerate(RELATIONS)}
ID_TO_LABEL = [name for name, _ in RELATIONS]
ID_TO_VECTOR = [vector for _, vector in RELATIONS]
ANSWER_LABELS = ('upper-left','above','upper-right','left','overlap','right','lower-left','below','lower-right')
VERBS = re.compile(r'\b(?:is|are|sits|sitting|placed|positioned|located|presents|present|rests|lies)\b', re.I)
MARKER = re.compile(r'\b(TARGET|REFERENCE)\b', re.I)
WORD_CUES = (
    (re.compile(r'\bleft\b|\bwest\b', re.I), (-1, 0)),
    (re.compile(r'\bright\b|\beast\b', re.I), (1, 0)),
    (re.compile(r'\babove\b|\bover\b|\btop\b|\bupper\b|\bnorth\b|\bup\b', re.I), (0, 1)),
    (re.compile(r'\bbelow\b|\bunder\b|\bbottom\b|\blower\b|\bsouth\b|\bdown\b', re.I), (0, -1)),
)
CLOCK_VECTOR = {1:(1,1), 2:(1,1), 3:(1,0), 4:(1,-1), 5:(1,-1), 6:(0,-1),
                7:(-1,-1), 8:(-1,-1), 9:(-1,0), 10:(-1,1), 11:(-1,1), 12:(0,1)}
CLOCK = re.compile(r'\b(12|11|10|[1-9])\s*(?::\s*00|:\s*\d\d)?\s*(?:o[’\']clock|position\b|between\b)', re.I)
CLOCK_PAIR = re.compile(r'\bbetween\s+(10|11|[1-9])\s*(?:and|[-–])\s*(10|11|[1-9])\b', re.I)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def clean_revision() -> str:
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT, text=True).strip()
    if dirty:
        raise RuntimeError('tracked project files must be committed before the frozen validation run')
    return revision


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def make_inputs(stories, inventory, allowed_template_ids):
    templates = {r['template_id']: r for pool in inventory.values() for r in pool}
    rows = []
    lexical_texts = []
    transformer_texts = []
    for story in stories:
        for edge in story['edges']:
            if edge['template_id'] not in allowed_template_ids:
                raise ValueError('input example uses a template ID from another split')
            template = templates[edge['template_id']]
            lexical = template['template'].replace(template['object_1_placeholder'], ' TARGET ')
            lexical = lexical.replace(template['object_2_placeholder'], ' REFERENCE ')
            target_marker = f'[unused0] {edge["target"]}'
            reference_marker = f'[unused1] {edge["reference"]}'
            contextual = template['template'].replace(template['object_1_placeholder'], target_marker)
            contextual = contextual.replace(template['object_2_placeholder'], reference_marker)
            vector = tuple(edge['vector'])
            if vector not in VECTOR_TO_ID:
                raise ValueError(f'unknown relation vector {vector}')
            rows.append({
                'story_id': story['story_id'], 'edge_id': edge['edge_id'],
                'target': edge['target'], 'reference': edge['reference'],
                'template_id': edge['template_id'], 'gold_relation_id': VECTOR_TO_ID[vector],
            })
            lexical_texts.append(lexical)
            transformer_texts.append(contextual)
    return rows, lexical_texts, transformer_texts


def lexical_predict(sentence: str):
    cues = []
    for pattern, vector in WORD_CUES:
        cues.extend((m.start(), m.end(), vector) for m in pattern.finditer(sentence))
    for m in CLOCK.finditer(sentence):
        cues.append((m.start(), m.end(), CLOCK_VECTOR[int(m.group(1))]))
    for m in CLOCK_PAIR.finditer(sentence):
        first, second = int(m.group(1)), int(m.group(2))
        if (first, second) in {(10,11),(11,10)}:
            vector = (-1,1)
        elif (first, second) in {(1,2),(2,1)}:
            vector = (1,1)
        elif (first, second) in {(7,8),(8,7)}:
            vector = (-1,-1)
        elif (first, second) in {(4,5),(5,4)}:
            vector = (1,-1)
        else:
            continue
        cues.append((m.start(), m.end(), vector))
    if not cues:
        return None
    marker_positions = [(m.start(), m.group(1).upper()) for m in MARKER.finditer(sentence)]
    x_values, y_values = [], []
    for start, end, vector in cues:
        prior_verbs = list(VERBS.finditer(sentence[:start]))
        subject_pos = None
        if prior_verbs:
            verb = prior_verbs[-1]
            preceding_markers = [x for x in marker_positions if x[0] < verb.start()]
            if preceding_markers:
                subject_pos = preceding_markers[-1][0]
            else:
                following = [x for x in marker_positions if verb.end() <= x[0] < start]
                if following:
                    subject_pos = following[0][0]
            # A new marked entity after a clause boundary becomes the subject.
            boundaries = [m.start() for m in re.finditer(r'[,;]|\band\b', sentence[verb.end():start], re.I)]
            for boundary in boundaries:
                absolute = verb.end() + boundary
                after = [x for x in marker_positions if absolute < x[0] < start]
                if after:
                    subject_pos = after[-1][0]
        else:
            prior = [x for x in marker_positions if x[0] < start]
            following = [x for x in marker_positions if x[0] >= end]
            if prior:
                subject_pos = prior[-1][0]
            elif following:
                subject_pos = following[0][0]
        if subject_pos is None:
            continue
        subject = next((role for pos, role in marker_positions if pos == subject_pos), None)
        if subject not in ('TARGET', 'REFERENCE'):
            continue
        sign = 1 if subject == 'TARGET' else -1
        x_values.append(sign * vector[0]) if vector[0] else None
        y_values.append(sign * vector[1]) if vector[1] else None
    for values in (x_values, y_values):
        if len(set(values)) > 1:
            return None
    dx = x_values[0] if x_values else 0
    dy = y_values[0] if y_values else 0
    return VECTOR_TO_ID.get((dx, dy))


def answer(dx, dy):
    if dy > 0:
        return 'upper-left' if dx < 0 else ('upper-right' if dx > 0 else 'above')
    if dy < 0:
        return 'lower-left' if dx < 0 else ('lower-right' if dx > 0 else 'below')
    return 'left' if dx < 0 else ('right' if dx > 0 else 'overlap')


def execute_story(story, edge_predictions):
    adjacency = defaultdict(list)
    for edge in story['edges']:
        relation = edge_predictions.get(edge['edge_id'])
        if relation is None:
            return None
        dx, dy = ID_TO_VECTOR[relation]
        adjacency[edge['reference']].append((edge['target'], (dx, dy)))
        adjacency[edge['target']].append((edge['reference'], (-dx, -dy)))
    start, end = story['query_reference'], story['query_target']
    todo = deque([(start, (0, 0))])
    seen = {start}
    while todo:
        node, vector = todo.popleft()
        if node == end:
            return answer(*vector)
        for neighbor, delta in adjacency[node]:
            if neighbor not in seen:
                seen.add(neighbor)
                todo.append((neighbor, (vector[0]+delta[0], vector[1]+delta[1])))
    return None


def score_predictions(stories, rows, predictions):
    by_story = defaultdict(dict)
    for row, relation in zip(rows, predictions):
        by_story[row['story_id']][row['edge_id']] = relation
    correct, abstained = 0, 0
    details = []
    for story in stories:
        pred = execute_story(story, by_story[story['story_id']])
        if pred is None:
            abstained += 1
        exact = pred == story['gold_answer']
        correct += int(exact)
        details.append({'story_id': story['story_id'], 'prediction': pred,
                        'gold': story['gold_answer'], 'correct': exact})
    return correct / len(stories), abstained, details


def encode_features(texts, tokenizer, model, batch_size=32):
    marker_t = tokenizer.convert_tokens_to_ids('[unused0]')
    marker_r = tokenizer.convert_tokens_to_ids('[unused1]')
    features = []
    max_length = 0
    start = time.perf_counter()
    for offset in range(0, len(texts), batch_size):
        encoded = tokenizer(texts[offset:offset+batch_size], padding=True,
                            truncation=False, return_tensors='pt')
        if encoded['input_ids'].shape[1] > 128:
            raise ValueError('input exceeds frozen 128-token audit limit')
        max_length = max(max_length, encoded['input_ids'].shape[1])
        target_mask = encoded['input_ids'].eq(marker_t)
        reference_mask = encoded['input_ids'].eq(marker_r)
        if not torch.all(target_mask.sum(dim=1) > 0) or not torch.all(reference_mask.sum(dim=1) > 0):
            raise ValueError('missing target/reference marker token')
        with torch.inference_mode():
            hidden = model(input_ids=encoded['input_ids'],
                           attention_mask=encoded['attention_mask']).last_hidden_state
        cls = hidden[:, 0, :]
        target = (hidden * target_mask.unsqueeze(-1)).sum(dim=1) / target_mask.sum(dim=1, keepdim=True)
        reference = (hidden * reference_mask.unsqueeze(-1)).sum(dim=1) / reference_mask.sum(dim=1, keepdim=True)
        features.append(torch.cat((cls, target, reference), dim=1).cpu().numpy().astype(np.float16))
    return np.concatenate(features, axis=0), time.perf_counter() - start, max_length


def run(args, output: Path):
    revision_sha = clean_revision()
    train_dir, val_dir = args.train.resolve(), args.validation.resolve()
    train_meta = json.loads((train_dir / 'metadata.json').read_text(encoding='utf-8'))
    val_meta = json.loads((val_dir / 'metadata.json').read_text(encoding='utf-8'))
    if train_meta['split'] != 'train' or val_meta['split'] != 'validation':
        raise ValueError('this runner accepts train and validation inputs only')
    train_stories, val_stories = read_jsonl(train_dir / 'stories.jsonl'), read_jsonl(val_dir / 'stories.jsonl')
    inventory_path = ROOT / 'research/r13_template_manifest/inventory.json'
    inventory = json.loads(inventory_path.read_text(encoding='utf-8'))
    manifest = json.loads((ROOT / 'research/r13_template_manifest/manifest.json').read_text(encoding='utf-8'))
    manifest_path = ROOT / 'research/r13_template_manifest/manifest.json'
    train_rows, train_lex, train_text = make_inputs(
        train_stories, inventory, set(manifest['split_template_ids']['train']))
    val_rows, val_lex, val_text = make_inputs(
        val_stories, inventory, set(manifest['split_template_ids']['validation']))
    start_wall, start_cpu = time.perf_counter(), time.process_time()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    model_load_start = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, revision=MODEL_REVISION, use_fast=True)
    original_tokenizer_size = len(tokenizer)
    tokenizer.add_special_tokens({'additional_special_tokens': ['[unused0]', '[unused1]']})
    if len(tokenizer) != original_tokenizer_size:
        raise ValueError('marker registration unexpectedly added new vocabulary rows')
    if tokenizer.convert_tokens_to_ids('[unused0]') in (None, tokenizer.unk_token_id):
        raise ValueError('target marker missing from pinned tokenizer vocabulary')
    if tokenizer.convert_tokens_to_ids('[unused1]') in (None, tokenizer.unk_token_id):
        raise ValueError('reference marker missing from pinned tokenizer vocabulary')
    model = AutoModel.from_pretrained(MODEL_ID, revision=MODEL_REVISION, use_safetensors=True)
    model.eval()
    model.cpu()
    if model.get_input_embeddings().num_embeddings != len(tokenizer):
        raise ValueError('registered marker IDs do not match the pretrained embedding table')
    model_load_wall = time.perf_counter() - model_load_start
    train_features, train_encode_s, train_max_len = encode_features(train_text, tokenizer, model, args.batch_size)
    val_features, val_encode_s, val_max_len = encode_features(val_text, tokenizer, model, args.batch_size)
    np.savez_compressed(output / 'features_train.npz', features=train_features)
    np.savez_compressed(output / 'features_validation.npz', features=val_features)
    x_train = train_features.astype(np.float32)
    x_val = val_features.astype(np.float32)
    y_train = np.asarray([r['gold_relation_id'] for r in train_rows], dtype=np.int64)
    y_val = np.asarray([r['gold_relation_id'] for r in val_rows], dtype=np.int64)
    groups = np.asarray([r['story_id'] for r in train_rows])
    all_heads = {}
    internal = {}
    validation_predictions = {}
    model_fit_times = {}
    model_predict_times = {}
    head_iterations = {}
    internal_holdout_rows = []
    for seed in FIT_SEEDS:
        splitter = GroupShuffleSplit(n_splits=1, test_size=.10, random_state=seed)
        fit_idx, hold_idx = next(splitter.split(x_train, y_train, groups))
        fit_start = time.perf_counter()
        head = LogisticRegression(C=1.0, solver='lbfgs', max_iter=500, random_state=seed)
        with threadpool_limits(limits=1):
            head.fit(x_train[fit_idx], y_train[fit_idx])
        model_fit_times[str(seed)] = time.perf_counter() - fit_start
        head_iterations[str(seed)] = head.n_iter_.astype(int).tolist()
        with threadpool_limits(limits=1):
            holdout_predictions = head.predict(x_train[hold_idx]).astype(int)
        internal[str(seed)] = {
            'fit_story_count': len(set(groups[fit_idx])),
            'holdout_story_count': len(set(groups[hold_idx])),
            'fit_story_ids': sorted(set(groups[fit_idx].tolist())),
            'holdout_story_ids': sorted(set(groups[hold_idx].tolist())),
            'holdout_relation_accuracy': float(np.mean(holdout_predictions == y_train[hold_idx])),
        }
        for local_index, row_index in enumerate(hold_idx):
            internal_holdout_rows.append({
                'seed': seed, 'story_id': train_rows[row_index]['story_id'],
                'edge_id': train_rows[row_index]['edge_id'],
                'gold_relation_id': int(y_train[row_index]),
                'prediction': int(holdout_predictions[local_index]),
            })
        pred_start = time.perf_counter()
        with threadpool_limits(limits=1):
            validation_predictions[str(seed)] = head.predict(x_val).astype(int).tolist()
        model_predict_times[str(seed)] = time.perf_counter() - pred_start
        all_heads[str(seed)] = {'coef': head.coef_.astype(np.float32), 'intercept': head.intercept_.astype(np.float32),
                                'classes': head.classes_.astype(np.int64)}
    np.savez_compressed(output / 'heads.npz', **{
        f'{seed}_{field}': value for seed, values in all_heads.items() for field, value in values.items()
    })
    internal_path = output / 'internal_holdout_predictions.jsonl'
    internal_path.write_text(''.join(json.dumps(x, sort_keys=True) + '\n' for x in internal_holdout_rows), encoding='utf-8')
    a_train = [lexical_predict(text) for text in train_lex]
    a_val = [lexical_predict(text) for text in val_lex]
    b_scores, b_abstentions, b_story_details = {}, {}, {}
    for seed, preds in validation_predictions.items():
        accuracy, abstained, details = score_predictions(val_stories, val_rows, preds)
        b_scores[seed] = accuracy
        b_abstentions[seed] = abstained
        b_story_details[seed] = details
    a_accuracy, a_abstain, a_details = score_predictions(val_stories, val_rows, a_val)
    o_accuracy, _, o_details = score_predictions(
        val_stories, val_rows, [r['gold_relation_id'] for r in val_rows])
    train_relation = {'A': float(np.mean(np.asarray(a_train, dtype=object) == y_train)),
                      'A_coverage': float(np.mean([x is not None for x in a_train]))}
    validation_relation = {
        'A_accuracy_including_abstention': float(np.mean(np.asarray(a_val, dtype=object) == y_val)),
        'A_coverage': float(np.mean([x is not None for x in a_val])),
        **{f'B_{seed}_accuracy': float(np.mean(np.asarray(preds) == y_val))
           for seed, preds in validation_predictions.items()},
    }
    mean_b_path_accuracy = float(np.mean(list(b_scores.values())))
    candidate_gate = {
        'all_seed_B_at_least_0_85': all(x >= .85 for x in b_scores.values()),
        'mean_B_at_least_0_85': mean_b_path_accuracy >= .85,
        'A_at_most_0_90': a_accuracy <= .90,
        'O_equals_1': o_accuracy == 1.0,
        'independent_verifier_pending': True,
        'passes_before_independent_audit': all(x >= .85 for x in b_scores.values())
            and mean_b_path_accuracy >= .85 and a_accuracy <= .90 and o_accuracy == 1.0,
        'reserved_test_generated': False,
    }
    result_lines = []
    for idx, row in enumerate(val_rows):
        result_lines.append({
            **row, 'A_relation_prediction': a_val[idx],
            **{f'B_{seed}_relation_prediction': predictions[idx]
               for seed, predictions in validation_predictions.items()},
        })
    predictions_path = output / 'validation_edge_predictions.jsonl'
    predictions_path.write_text(''.join(json.dumps(x, sort_keys=True) + '\n' for x in result_lines), encoding='utf-8')
    story_path = output / 'validation_story_predictions.json'
    story_path.write_text(json.dumps({
        'A': a_details, 'O': o_details,
        **{f'B_{seed}': details for seed, details in b_story_details.items()},
    }, indent=2) + '\n', encoding='utf-8')
    model_files = []
    for name in ('config.json','model.safetensors','tokenizer_config.json','vocab.txt','special_tokens_map.json'):
        try:
            file_path = Path(hf_hub_download(MODEL_ID, name, revision=MODEL_REVISION))
            model_files.append({'filename': name, 'bytes': file_path.stat().st_size, 'sha256': digest(file_path)})
        except Exception:
            if name in ('config.json','model.safetensors','vocab.txt'):
                raise
    metadata = {
        'study': 'R13 StepGame-style relation extraction feasibility',
        'status': 'VALIDATION_CANDIDATE_SCREEN',
        'source_revision': revision_sha,
        'runner_sha256': digest(Path(__file__)),
        'model_id': MODEL_ID,
        'model_revision': MODEL_REVISION,
        'model_license': 'apache-2.0',
        'model_file_inventory': model_files,
        'tokenizer_size': len(tokenizer),
        'tokenizer_markers_registered_as_special': ['[unused0]', '[unused1]'],
        'new_vocabulary_rows': 0,
        'target_marker_id': tokenizer.convert_tokens_to_ids('[unused0]'),
        'reference_marker_id': tokenizer.convert_tokens_to_ids('[unused1]'),
        'transformer_features': ['CLS', 'mean_target_marker', 'mean_reference_marker'],
        'feature_storage_dtype': 'float16; heads fit on these saved features converted to float32',
        'features_train_sha256': digest(output / 'features_train.npz'),
        'features_validation_sha256': digest(output / 'features_validation.npz'),
        'heads_sha256': digest(output / 'heads.npz'),
        'validation_edge_predictions_sha256': digest(predictions_path),
        'validation_story_predictions_sha256': digest(story_path),
        'internal_holdout_predictions_sha256': digest(internal_path),
        'train_stories_sha256': train_meta['stories_sha256'],
        'validation_stories_sha256': val_meta['stories_sha256'],
        'train_generation_seed': train_meta['seed'],
        'validation_generation_seed': val_meta['seed'],
        'template_manifest_sha256': digest(manifest_path),
        'template_inventory_sha256': digest(inventory_path),
        'n_train_relation_rows': len(train_rows),
        'n_validation_relation_rows': len(val_rows),
        'fit_seeds': list(FIT_SEEDS),
        'head_internal_holdout': internal,
        'candidate_gate': candidate_gate,
        'head_fit_wall_seconds': model_fit_times,
        'head_iterations': head_iterations,
        'head_predict_wall_seconds': model_predict_times,
        'model_and_tokenizer_load_wall_seconds': model_load_wall,
        'feature_extraction_train_wall_seconds': train_encode_s,
        'feature_extraction_validation_wall_seconds': val_encode_s,
        'max_tokenized_length_train': train_max_len,
        'max_tokenized_length_validation': val_max_len,
        'batch_size': args.batch_size,
        'torch_threads': torch.get_num_threads(),
        'device': 'cpu',
        'dtype': 'float32 encoder / float16 saved features',
        'train_relation_screen': train_relation,
        'validation_relation_screen': validation_relation,
        'validation_path_accuracy': {'A': a_accuracy, 'A_abstained_stories': a_abstain,
                                     'B_by_seed': b_scores, 'B_abstained_stories': b_abstentions,
                                     'O': o_accuracy},
        'candidate_gate': candidate_gate,
        'n_validation_stories': len(val_stories),
        'all_official_data_splits_accessed': False,
        'r13_test_generated': False,
        'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'process_wall_seconds': time.perf_counter() - start_wall,
        'process_cpu_seconds': time.process_time() - start_cpu,
        'python': platform.python_version(),
        'platform': platform.platform(),
        'torch': torch.__version__,
        'transformers': __import__('transformers').__version__,
        'numpy': np.__version__,
        'scikit_learn': __import__('sklearn').__version__,
    }
    (output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
    (output / 'attempt_status.json').write_text(json.dumps({
        'status': 'COMPLETE', 'metadata_sha256': digest(output / 'metadata.json')
    }, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(metadata, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train', type=Path, required=True)
    parser.add_argument('--validation', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--batch-size', type=int, default=32)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f'refusing to overwrite {output}')
    revision = clean_revision()
    train_dir, val_dir = args.train.resolve(), args.validation.resolve()
    train_meta = json.loads((train_dir / 'metadata.json').read_text(encoding='utf-8'))
    val_meta = json.loads((val_dir / 'metadata.json').read_text(encoding='utf-8'))
    if train_meta['split'] != 'train' or val_meta['split'] != 'validation':
        raise ValueError('this runner accepts train and validation inputs only')
    output.mkdir(parents=True)
    attempt = {
        'status': 'RUNNING', 'source_revision': revision,
        'train_stories_sha256': train_meta['stories_sha256'],
        'validation_stories_sha256': val_meta['stories_sha256'],
        'model_id': MODEL_ID, 'model_revision': MODEL_REVISION,
        'fit_seeds': list(FIT_SEEDS), 'batch_size': args.batch_size,
    }
    (output / 'attempt.json').write_text(json.dumps(attempt, indent=2) + '\n', encoding='utf-8')
    try:
        run(args, output)
    except Exception as exc:
        safe_message = re.sub(r'https?://\S+', '[url-redacted]', str(exc))[:1000]
        attempt.update({'status': 'FAILED', 'exception_type': type(exc).__name__, 'exception': safe_message})
        (output / 'attempt_status.json').write_text(json.dumps(attempt, indent=2) + '\n', encoding='utf-8')
        raise


if __name__ == '__main__':
    main()
