"""Train-only 64-record CPU budget screen for preregistered RAMS H1 routes.

Prints aggregate timing/resource metrics only. No input text, IDs, predictions,
or profile weights are written. Dev/test archive members are never opened.
"""
import argparse
import json
import random
import resource
import tarfile
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.feature_extraction import FeatureHasher
from sklearn.linear_model import SGDClassifier
from transformers import AutoModel, AutoTokenizer

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.rams_h1.pipeline import (ClassicalContext, classical_context,
                                          classical_features, enumerate_spans)
from experiments.rams_h1.schema import Event, EventRoleGraph, RoleEdge, Span
from scripts.audit_rams_train_role_vocabulary import parse_ontology
from scripts.audit_rams_wordpiece_windows import CONTENT_CAPACITY, OVERLAP_PIECES

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
TRAIN_MEMBER = "RAMS_1.0c/data/train.jsonlines"
ONTOLOGY_MEMBER = "RAMS_1.0c/scorer/event_role_multiplicities.txt"
TRAIN_ROWS = 7329
TRAIN_LINKS = 17026
REPRESENTABLE_LINKS = 16998
PAIR_TOTAL = 43637213
SAMPLE_N = 64
SAMPLE_SEED = 4508
WIDTH_CAP = 16
CHUNK = 8192


def sample_raw_records(archive_path):
    rng = random.Random(SAMPLE_SEED)
    sample = []
    with tarfile.open(archive_path, "r:gz") as archive:
        ontf = archive.extractfile(ONTOLOGY_MEMBER)
        trainf = archive.extractfile(TRAIN_MEMBER)
        if ontf is None or trainf is None:
            raise ValueError("required train or ontology member missing")
        ontology = parse_ontology(ontf.read().decode("utf-8"))
        count = 0
        for raw in trainf:
            count += 1
            if len(sample) < SAMPLE_N:
                sample.append(raw)
            else:
                replacement = rng.randrange(count)
                if replacement < SAMPLE_N:
                    sample[replacement] = raw
        if count != TRAIN_ROWS:
            raise ValueError("train record count differs from preregistered archive audit")
    return sample, ontology


def unpack_row(raw, ontology):
    row = json.loads(raw)
    if row.get("split") != "train":
        raise ValueError("sampled record is not in train split")
    trigger = row["evt_triggers"]
    if len(trigger) != 1 or len(trigger[0][2]) != 1:
        raise ValueError("unexpected trigger structure")
    event = Event(Span(*trigger[0][:2]), trigger[0][2][0][0])
    roles = tuple(sorted(ontology[event.event_type]))
    graph = EventRoleGraph.from_edges(
        RoleEdge(event, edge[2][11:], Span(*edge[1]))
        for edge in row["gold_evt_links"]
        if edge[1][1] - edge[1][0] + 1 <= WIDTH_CAP
    )
    return row["sentences"], event, roles, graph


def make_sample(raw_records, ontology):
    return [unpack_row(raw, ontology) for raw in raw_records]


def profile_a(records):
    hasher = FeatureHasher(n_features=2**20, input_type="dict",
                           alternate_sign=False, dtype=np.float32)
    n_pos = REPRESENTABLE_LINKS
    n_neg = PAIR_TOTAL - n_pos
    clf = SGDClassifier(loss="log_loss", penalty="l2", alpha=1e-5,
                        class_weight={0: 1.0, 1: n_neg / n_pos},
                        random_state=0)
    xs, ys = [], []
    pairs = 0
    t0 = time.perf_counter()
    c0 = time.process_time()
    for sentences, event, roles, graph in records:
        context = classical_context(sentences, event)
        gold = set(graph.edges)
        for span in enumerate_spans(sentences, WIDTH_CAP):
            for role in roles:
                pair = RoleEdge(event, role, span)
                xs.append(classical_features(context, type("Pair", (),
                                         {"role": role, "span": span})()))
                ys.append(int(pair in gold))
                pairs += 1
                if len(xs) == CHUNK:
                    x = hasher.transform(xs)
                    clf.partial_fit(x, np.asarray(ys, dtype=np.int8), classes=np.array([0, 1]))
                    xs, ys = [], []
    if xs:
        x = hasher.transform(xs)
        clf.partial_fit(x, np.asarray(ys, dtype=np.int8), classes=np.array([0, 1]))
    return time.perf_counter() - t0, time.process_time() - c0, pairs


def token_windows(sentences, tokenizer):
    groups, sources, source_id = [], [], 0
    for si, sentence in enumerate(sentences):
        if si:
            groups.append([tokenizer.sep_token_id]); sources.append(None)
        encoded = tokenizer(sentence, is_split_into_words=True,
                            add_special_tokens=False, truncation=False, verbose=False)
        by_token = [[] for _ in sentence]
        for piece, wi in zip(encoded.input_ids, encoded.word_ids()):
            if wi is None or wi >= len(by_token):
                raise ValueError("unaligned tokenizer output")
            by_token[wi].append(piece)
        for pieces in by_token:
            groups.append(pieces or [tokenizer.unk_token_id]); sources.append(source_id)
            source_id += 1
    lens = [len(g) for g in groups]
    windows, start = [], 0
    while start < len(groups):
        end, used = start, 0
        while end < len(groups) and used + lens[end] <= CONTENT_CAPACITY:
            used += lens[end]; end += 1
        if end == start:
            raise ValueError("single source token exceeds window")
        windows.append((start, end))
        if end == len(groups): break
        nxt, overlap = start, 0
        while nxt < end and overlap + lens[nxt] <= OVERLAP_PIECES:
            overlap += lens[nxt]; nxt += 1
        if nxt <= start: raise ValueError("window overlap made no progress")
        start = nxt
    return groups, sources, windows, source_id


class PairHead(torch.nn.Module):
    def __init__(self, n_events, n_roles):
        super().__init__()
        self.event_emb = torch.nn.Embedding(n_events, 32)
        self.role_emb = torch.nn.Embedding(n_roles, 32)
        self.lin1 = torch.nn.Linear(1600, 256)
        self.lin2 = torch.nn.Linear(256, 1)

    def forward(self, x, event_ids, role_ids):
        x = torch.cat((x, self.event_emb(event_ids), self.role_emb(role_ids)), dim=1)
        return self.lin2(torch.relu(self.lin1(x))).squeeze(-1)


def encode_source_tokens(sentences, tokenizer, encoder, device):
    groups, sources, windows, n_tokens = token_windows(sentences, tokenizer)
    accum = None
    counts = torch.zeros(n_tokens, dtype=torch.float32, device=device)
    for start, end in windows:
        ids = [piece for group in groups[start:end] for piece in group]
        tensor = torch.tensor([tokenizer.cls_token_id, *ids, tokenizer.sep_token_id],
                              dtype=torch.long, device=device).unsqueeze(0)
        states = encoder(input_ids=tensor).last_hidden_state[0, 1:-1]
        cursor = 0
        if accum is None:
            accum = torch.zeros((n_tokens, states.shape[-1]), dtype=states.dtype, device=device)
        for gi in range(start, end):
            src = sources[gi]
            length = len(groups[gi])
            if src is not None:
                accum[src] += states[cursor:cursor + length].mean(dim=0)
                counts[src] += 1
            cursor += length
    if n_tokens and torch.any(counts == 0):
        raise ValueError("source token lacks contextual state")
    return accum / counts.clamp_min(1).unsqueeze(1)


def profile_b(records, ontology):
    torch.manual_seed(SAMPLE_SEED)
    torch.set_num_threads(5)
    try: torch.set_num_interop_threads(5)
    except RuntimeError: pass
    device = torch.device("cpu")
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, use_fast=True)
    encoder = AutoModel.from_pretrained(MODEL, revision=REVISION).to(device)
    events = sorted(ontology)
    roles = sorted(set().union(*ontology.values()))
    event_ids = {v: i for i, v in enumerate(events)}
    role_ids = {v: i for i, v in enumerate(roles)}
    head = PairHead(len(events), len(roles)).to(device)
    optimizer = torch.optim.AdamW([
        {"params": encoder.parameters(), "lr": 2e-5},
        {"params": head.parameters(), "lr": 1e-3},
    ], weight_decay=0.01)
    encoder.train(); head.train()
    n_pos = REPRESENTABLE_LINKS
    n_neg = PAIR_TOTAL - n_pos
    pos_weight = torch.tensor(n_neg / n_pos, dtype=torch.float32)
    pair_count = 0
    t0 = time.perf_counter()
    c0 = time.process_time()
    for batch_start in range(0, len(records), 8):
        batch = records[batch_start:batch_start + 8]
        optimizer.zero_grad(set_to_none=True)
        batch_pairs = sum(sum(max(0, len(s) - width + 1)
                              for s in sentences for width in range(1, WIDTH_CAP + 1)) * len(r)
                          for sentences, _e, r, _g in batch)
        for sentences, event, allowed_roles, graph in batch:
            token_states = encode_source_tokens(sentences, tokenizer, encoder, device)
            # Prefix sums give O(1) mean-span pooling for each candidate.
            prefix = torch.cat((torch.zeros_like(token_states[:1]), token_states.cumsum(0)), dim=0)
            triggers = token_states[event.trigger.start:event.trigger.end + 1].mean(0)
            gold = set(graph.edges)
            starts, ends, rids, labels = [], [], [], []
            for span in enumerate_spans(sentences, WIDTH_CAP):
                for role in allowed_roles:
                    starts.append(span.start); ends.append(span.end); rids.append(role_ids[role])
                    labels.append(int(RoleEdge(event, role, span) in gold))
            pair_count += len(labels)
            for offset in range(0, len(labels), CHUNK):
                sl = slice(offset, min(offset + CHUNK, len(labels)))
                st = torch.tensor(starts[sl], dtype=torch.long, device=device)
                en = torch.tensor(ends[sl], dtype=torch.long, device=device)
                rid = torch.tensor(rids[sl], dtype=torch.long, device=device)
                span_states = torch.cat((token_states[st], token_states[en],
                                         (prefix[en + 1] - prefix[st]) /
                                         (en - st + 1).unsqueeze(1),
                                         triggers.expand(len(st), -1)), dim=1)
                logits = head(span_states, torch.full_like(rid, event_ids[event.event_type]), rid)
                target = torch.tensor(labels[sl], dtype=torch.float32, device=device)
                loss_sum = torch.nn.functional.binary_cross_entropy_with_logits(
                    logits, target, pos_weight=pos_weight, reduction="sum")
                # Each record's encoder graph is shared by its candidate chunks;
                # retain it until that record's final chunk, then release it.
                retain = offset + CHUNK < len(labels)
                (loss_sum / max(1, batch_pairs)).backward(retain_graph=retain)
        optimizer.step()
    return time.perf_counter() - t0, time.process_time() - c0, pair_count


def peak_rss_bytes():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if value > 10**10 else value * 1024)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive")
    args = parser.parse_args()
    raw, ontology = sample_raw_records(args.archive)
    records = make_sample(raw, ontology)
    del raw
    a_wall, a_cpu, a_pairs = profile_a(records)
    b_wall, b_cpu, b_pairs = profile_b(records, ontology)
    projected_cpu = 1.5 * (a_cpu / SAMPLE_N * TRAIN_ROWS * 10 * 3 +
                           b_cpu / SAMPLE_N * TRAIN_ROWS * 5 * 3) + 1200
    projected_wall = 1.5 * (a_wall / SAMPLE_N * TRAIN_ROWS * 10 * 3 +
                            b_wall / SAMPLE_N * TRAIN_ROWS * 5 * 3) + 1200
    print(json.dumps({
        "stage": "train_only_compute_budget_profile",
        "sample_size": len(records), "reservoir_seed": SAMPLE_SEED,
        "sample_a_pairs": a_pairs, "sample_b_pairs": b_pairs,
        "train_candidate_pairs_registered": PAIR_TOTAL,
        "a_one_pass_wall_seconds": round(a_wall, 3),
        "a_one_pass_process_cpu_seconds": round(a_cpu, 3),
        "b_one_micro_epoch_wall_seconds": round(b_wall, 3),
        "b_one_micro_epoch_process_cpu_seconds": round(b_cpu, 3),
        "a_wall_seconds_per_record": round(a_wall / len(records), 6),
        "a_cpu_seconds_per_record": round(a_cpu / len(records), 6),
        "b_wall_seconds_per_record": round(b_wall / len(records), 6),
        "b_cpu_seconds_per_record": round(b_cpu / len(records), 6),
        "projected_full_cpu_seconds": round(projected_cpu, 2),
        "projected_full_wall_seconds": round(projected_wall, 2),
        "cpu_seconds_cap": 21600,
        "peak_rss_bytes": peak_rss_bytes(),
        "peak_rss_gate_bytes": 12 * 1024**3,
        "decision": "PASS_PROFILE_GATE" if projected_cpu <= 21600 and peak_rss_bytes() <= 12 * 1024**3 else "NOT_RUN_BUDGET_EXCEEDED",
        "accounting_protocol": "Amendment 007; CPU gate uses process_time, wall reported separately",
        "model_revision": REVISION,
        "dev_test_opened": False,
        "quality_metrics_computed": False,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
