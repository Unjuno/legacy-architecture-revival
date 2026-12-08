#!/usr/bin/env python3
"""Run the H1 finite-parser/learned-BIO extraction slice (A/B only).

Train labels and token states are used only for B fitting. Ragged hidden-state
caches live in temporary directories and are deleted after each seed. Evaluation
preserves raw factwise extractions and emits paired full-path timings. This is a
route slice, not the complete study runner or a hypothesis adjudicator.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_file, save_file
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.controlled_property_inheritance import runtime
from scripts.generate_controlled_property_inheritance import build_world

SPEC = json.loads((ROOT / "experiments/controlled_property_inheritance/study_spec_001.json").read_text())
MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL_SHA256 = "53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db"
TOKENIZER_GIT_BLOB = "cb202bfe2e3c98645018a6d12f182a434c9d3e02"
CONFIG_GIT_BLOB = "72b987fd805cfa2b58c4c8c952b274a11bfd5a00"
SEEDS = (11, 22, 33, 44, 55)
COUNTS = {"train": 2000, "development": 200, "confirmation": 500}
LABEL_TO_ID = {"O": 0, "B-ENTITY": 1, "I-ENTITY": 2, "B-CATEGORY": 3, "I-CATEGORY": 4, "B-VALUE": 5, "I-VALUE": 6}
ID_TO_LABEL = {value: key for key, value in LABEL_TO_ID.items()}
FIT_CONFIGURATION = {
    "architecture": {"type": "affine_token_classifier", "in_features": 384, "out_features": 7},
    "encoder_frozen": True, "cache_dtype": "float16", "epochs": 3, "batch_size": 256,
    "optimizer": "AdamW", "learning_rate": 0.001, "weight_decay": 0.01, "threads": 1,
    "training_precision": "float32", "seed_policy": "registered_seed_per_head",
}


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected JSON object")
            rows.append(row)
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def git_blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def train_template_parser():
    patterns = []
    for relation in ("instance_of", "has_property"):
        for template in SPEC["surface_templates"][relation]["train"]:
            expression = re.escape(template)
            slots = {}
            for slot, token in (("ENTITY", r"entity_\d{2}"), ("CATEGORY", r"category_\d{2}"), ("VALUE", r"value_\d{2}")):
                needle = re.escape("{" + slot + "}")
                if needle in expression:
                    expression = expression.replace(needle, f"(?P<{slot}>{token})")
                    slots[slot] = token
            patterns.append((relation, re.compile("^" + expression + "$"), slots))

    def parse(text: str) -> tuple[str, str, str]:
        for relation, pattern, _slots in patterns:
            match = pattern.fullmatch(text)
            if match is None:
                continue
            groups = match.groupdict()
            if relation == "instance_of":
                return relation, groups["ENTITY"], groups["CATEGORY"]
            return relation, groups["CATEGORY"], groups["VALUE"]
        raise ValueError("no frozen train-template rule matched")
    return parse


def gold_bio_labels(text: str, fact: dict, offsets: list[tuple[int, int]]) -> list[int]:
    labels = [LABEL_TO_ID["O"]] * len(offsets)
    spans = ((fact["subject"], "ENTITY" if fact["relation"] == "instance_of" else "CATEGORY"),
             (fact["object"], "CATEGORY" if fact["relation"] == "instance_of" else "VALUE"))
    occupied = set()
    for surface, kind in spans:
        start = text.find(surface)
        if start < 0 or text.find(surface, start + 1) >= 0:
            raise ValueError("fact symbol does not occur exactly once in its text")
        end = start + len(surface)
        token_indices = [i for i, (left, right) in enumerate(offsets) if right > left and left < end and right > start]
        if not token_indices:
            raise ValueError("tokenizer offsets did not cover a gold symbol")
        if offsets[token_indices[0]][0] > start or offsets[token_indices[-1]][1] < end:
            raise ValueError("tokenizer split does not cover the full gold symbol")
        for position, token_index in enumerate(token_indices):
            if token_index in occupied:
                raise ValueError("overlapping BIO gold spans")
            occupied.add(token_index)
            labels[token_index] = LABEL_TO_ID[("B-" if position == 0 else "I-") + kind]
    return labels


def make_head() -> nn.Linear:
    return nn.Linear(384, 7)


def load_encoder(model_dir: Path):
    from transformers import AutoModel, AutoTokenizer

    weight = model_dir / "model.safetensors"
    if not weight.is_file() or sha256(weight) != MODEL_SHA256:
        raise ValueError("MiniLM model.safetensors SHA-256 does not match the frozen revision")
    tokenizer_json, config_json = model_dir / "tokenizer.json", model_dir / "config.json"
    if not tokenizer_json.is_file() or git_blob_sha1(tokenizer_json) != TOKENIZER_GIT_BLOB:
        raise ValueError("MiniLM tokenizer.json does not match the frozen revision")
    if not config_json.is_file() or git_blob_sha1(config_json) != CONFIG_GIT_BLOB:
        raise ValueError("MiniLM config.json does not match the frozen revision")
    tokenizer = AutoTokenizer.from_pretrained(model_dir, use_fast=True, local_files_only=True)
    if not tokenizer.is_fast:
        raise ValueError("H1 requires a fast tokenizer with character offsets")
    encoder = AutoModel.from_pretrained(model_dir, local_files_only=True, use_safetensors=True)
    encoder.eval()
    for parameter in encoder.parameters():
        parameter.requires_grad_(False)
    return tokenizer, encoder


def ensure_model_dir(model_dir: Path | None) -> Path:
    if model_dir is not None:
        return model_dir.resolve(strict=True)
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(
        repo_id=MODEL_ID, revision=MODEL_REVISION,
        allow_patterns=["model.safetensors", "config.json", "tokenizer.json", "tokenizer_config.json",
                        "special_tokens_map.json", "vocab.txt", "added_tokens.json"],
        max_workers=4,
    ))


def encode_fact_batch(texts: list[str], tokenizer, encoder) -> tuple[list[np.ndarray], list[list[tuple[int, int]]], int, int]:
    tokenization_start = time.perf_counter_ns()
    encoded = tokenizer(texts, truncation=True, max_length=64, padding=True, return_offsets_mapping=True, return_tensors="pt")
    offsets = [[(int(a), int(b)) for a, b in row] for row in encoded.pop("offset_mapping").tolist()]
    tokenization_ns = time.perf_counter_ns() - tokenization_start
    encoder_start = time.perf_counter_ns()
    with torch.inference_mode():
        hidden = encoder(**encoded).last_hidden_state.to(torch.float16).cpu().numpy()
    encoder_ns = time.perf_counter_ns() - encoder_start
    states = [hidden[i, :int(encoded["attention_mask"][i].sum())].copy() for i in range(len(texts))]
    offsets = [row[:len(states[i])] for i, row in enumerate(offsets)]
    return states, offsets, tokenization_ns, encoder_ns


def prepare_ragged_cache(worlds: list[dict], seed: int, tokenizer, encoder, work: Path) -> dict:
    state_path, label_path = work / "states.f16", work / "labels.u1"
    row_offsets = [0]
    sentences = []
    state_hash = hashlib.sha256()
    label_hash = hashlib.sha256()
    facts = [(world["inputs"]["story"][fact["input_index"]], fact)
             for world in worlds if world["seed"] == seed for fact in world["annotations"]["facts"]]
    tokenization_ns = encoder_ns = 0
    with state_path.open("xb") as state_stream, label_path.open("xb") as label_stream:
        for start in range(0, len(facts), 64):
            batch = facts[start:start + 64]
            states, offsets, token_ns, enc_ns = encode_fact_batch([row[0] for row in batch], tokenizer, encoder)
            tokenization_ns += token_ns
            encoder_ns += enc_ns
            for (text, fact), hidden, token_offsets in zip(batch, states, offsets, strict=True):
                labels = np.asarray(gold_bio_labels(text, fact, token_offsets), dtype=np.uint8)
                if len(hidden) != len(labels) or len(labels) == 0:
                    raise ValueError("empty or mismatched ragged cache record")
                state_bytes = hidden.tobytes(order="C")
                label_bytes = labels.tobytes()
                state_stream.write(state_bytes)
                label_stream.write(label_bytes)
                state_hash.update(state_bytes)
                label_hash.update(label_bytes)
                row_offsets.append(row_offsets[-1] + len(labels))
                sentences.append(len(labels))
    return {"state_path": state_path, "label_path": label_path, "offsets": np.asarray(row_offsets, dtype=np.int64),
            "lengths": np.asarray(sentences, dtype=np.int32), "rows": len(sentences),
            "state_sha256": state_hash.hexdigest(), "label_sha256": label_hash.hexdigest(),
            "state_bytes": state_path.stat().st_size, "offline_tokenization_ns": tokenization_ns,
            "offline_encoder_ns": encoder_ns}


def fit_head(cache: dict, seed: int) -> nn.Linear:
    states = np.memmap(cache["state_path"], mode="r", dtype=np.float16, shape=(int(cache["offsets"][-1]), 384))
    labels = np.memmap(cache["label_path"], mode="r", dtype=np.uint8, shape=(int(cache["offsets"][-1]),))
    head = make_head()
    torch.manual_seed(seed)
    optimizer = torch.optim.AdamW(head.parameters(), lr=0.001, weight_decay=0.01)
    rng = np.random.Generator(np.random.PCG64(seed))
    batch_size = 256
    head.train()
    for _epoch in range(3):
        order = rng.permutation(cache["rows"])
        for start in range(0, len(order), batch_size):
            rows = order[start:start + batch_size]
            max_length = int(cache["lengths"][rows].max())
            x = torch.zeros((len(rows), max_length, 384), dtype=torch.float32)
            y = torch.full((len(rows), max_length), -100, dtype=torch.long)
            for batch_index, row_index in enumerate(rows):
                left, right = int(cache["offsets"][row_index]), int(cache["offsets"][row_index + 1])
                length = right - left
                x[batch_index, :length] = torch.from_numpy(np.asarray(states[left:right], dtype=np.float32).copy())
                y[batch_index, :length] = torch.from_numpy(np.asarray(labels[left:right], dtype=np.int64).copy())
            optimizer.zero_grad(set_to_none=True)
            logits = head(x)
            loss = nn.functional.cross_entropy(logits.reshape(-1, 7), y.reshape(-1), ignore_index=-100)
            loss.backward()
            optimizer.step()
    head.eval()
    return head


def evaluate_a(world: dict, parser_a) -> tuple[list[dict], list[dict], list[dict]]:
    facts = world["annotations"]["facts"]
    story = world["inputs"]["story"]
    wid = world["world_id"]
    predictions, extractions, timings = [], [], []
    wall_start, cpu_start = time.perf_counter_ns(), time.process_time_ns()
    raw_start = time.perf_counter_ns()
    raw = []
    for index, fact in enumerate(facts):
        try:
            parsed_relation, subject, object_ = parser_a(story[index])
            line = "|".join((parsed_relation, subject, object_))
        except Exception as exc:
            line = ""
        raw.append(line)
        extractions.append({"world_id": wid, "item_index": index, "route": "A", "mode": "factwise", "raw_output": line})
    raw_parse = time.perf_counter_ns() - raw_start
    graph_start = time.perf_counter_ns()
    try:
        triples = runtime.parse_triples("\n".join(raw), world["scale"]["entities"], world["scale"]["categories"], world["scale"]["values"])
        graph = runtime.build_graph(triples)
    except Exception:
        graph = None
    graph_ns = time.perf_counter_ns() - graph_start
    query_start = time.perf_counter_ns()
    answers = []
    if graph is not None:
        for question in world["inputs"]["questions"]:
            try:
                answers.append(runtime.marker_answer(graph, runtime.parse_query(question["text"], world["scale"]["entities"])))
            except Exception:
                answers.append(None)
    else:
        answers = [None] * len(world["inputs"]["questions"])
    query_ns = time.perf_counter_ns() - query_start
    decode_start = time.perf_counter_ns()
    for question, answer in zip(world["inputs"]["questions"], answers, strict=True):
                predictions.append({"world_id": wid, "query_id": question["query_id"], "route": "A", "cell": "all", "answer": answer or ""})
    decode_ns = time.perf_counter_ns() - decode_start
    components = {"raw_parse_ns": raw_parse, "lexical_graph_ns": graph_ns, "query_ns": query_ns, "answer_decode_ns": decode_ns}
    elapsed = time.perf_counter_ns() - wall_start
    components["answer_decode_ns"] += max(0, elapsed - sum(components.values()))
    timings.append({"world_id": wid, "route": "A", "cell": "all", "answer_count": len(answers),
                    "elapsed_wall_ns": sum(components.values()), "elapsed_cpu_ns": max(1, time.process_time_ns() - cpu_start),
                    "components_ns": components})
    return predictions, extractions, timings


def evaluate_b(world: dict, tokenizer, encoder, head) -> tuple[list[dict], list[dict], list[dict]]:
    facts = world["annotations"]["facts"]
    story = world["inputs"]["story"]
    wid, entities = world["world_id"], world["scale"]["entities"]
    predictions, extractions = [], []
    cpu_start, wall_start = time.process_time_ns(), time.perf_counter_ns()
    batch_states, batch_offsets = [], []
    tokenization_ns = encoder_ns = 0
    for start in range(0, len(story), 64):
        states, offsets, token_time, encoder_time = encode_fact_batch(story[start:start + 64], tokenizer, encoder)
        tokenization_ns += token_time
        encoder_ns += encoder_time
        batch_states.extend(states)
        batch_offsets.extend(offsets)
    tokenization_ns = max(1, tokenization_ns)
    encoder_ns = max(1, encoder_ns)
    decode_start = time.perf_counter_ns()
    raw = []
    for index, (text, fact, hidden, offsets) in enumerate(zip(story, facts, batch_states, batch_offsets, strict=True)):
        with torch.inference_mode():
            logits = head(torch.from_numpy(hidden.astype(np.float32, copy=False)))
            predicted = logits.argmax(dim=1).tolist()
        try:
            triple = runtime.decode_bio_fact_offsets(text, offsets, [ID_TO_LABEL[label] for label in predicted])
            line = "|".join(triple)
        except Exception:
            line = ""
        raw.append(line)
        extractions.append({"world_id": wid, "item_index": index, "route": "B", "mode": "factwise", "raw_output": line})
    head_decode_ns = time.perf_counter_ns() - decode_start
    graph_start = time.perf_counter_ns()
    try:
        triples = runtime.parse_triples("\n".join(raw), world["scale"]["entities"], world["scale"]["categories"], world["scale"]["values"])
        graph = runtime.build_graph(triples)
    except Exception:
        graph = None
    graph_compile_ns = time.perf_counter_ns() - graph_start
    query_start = time.perf_counter_ns()
    answers = []
    if graph is not None:
        for question in world["inputs"]["questions"]:
            try:
                answers.append(runtime.marker_answer(graph, runtime.parse_query(question["text"], entities)))
            except Exception:
                answers.append(None)
    else:
        answers = [None] * len(world["inputs"]["questions"])
    query_ns = time.perf_counter_ns() - query_start
    answer_start = time.perf_counter_ns()
    for question, answer in zip(world["inputs"]["questions"], answers, strict=True):
        predictions.append({"world_id": wid, "query_id": question["query_id"], "route": "B", "cell": "all", "answer": answer or ""})
    answer_decode_ns = time.perf_counter_ns() - answer_start
    components = {"tokenization_ns": max(1, tokenization_ns), "encoder_ns": encoder_ns,
                  "head_decode_ns": head_decode_ns, "graph_compile_ns": graph_compile_ns,
                  "query_ns": query_ns, "answer_decode_ns": answer_decode_ns}
    elapsed = time.perf_counter_ns() - wall_start
    components["answer_decode_ns"] += max(0, elapsed - sum(components.values()))
    timings = [{"world_id": wid, "route": "B", "cell": "all", "answer_count": len(answers),
                "elapsed_wall_ns": sum(components.values()), "elapsed_cpu_ns": max(1, time.process_time_ns() - cpu_start),
                "components_ns": components}]
    return predictions, extractions, timings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit-worlds", required=True, type=Path)
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--mode", choices=("mechanics-only", "registered"), required=True)
    parser.add_argument("--partition", choices=("development", "confirmation"))
    parser.add_argument("--model-dir", type=Path, help="local pinned MiniLM snapshot; omitted downloads exact public revision")
    parser.add_argument("--development-manifest", type=Path)
    parser.add_argument("--authorization", type=Path)
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        parser.error(f"refusing to overwrite nonempty output directory: {output_dir}")
    if args.mode == "registered" and args.partition is None:
        raise ValueError("registered mode requires an explicit partition before reading evaluation input")
    if args.mode == "registered" and not output_dir.is_relative_to(ROOT.resolve()):
        raise ValueError("registered output directory must be inside repository")

    # Read train input first. For confirmation, verify the prior development gate
    # before opening the confirmation worlds file.
    fit_worlds = read_jsonl(args.fit_worlds)
    partition = args.partition
    dev_manifest = auth = None
    if partition == "confirmation":
        if args.mode != "registered" or args.development_manifest is None or args.authorization is None:
            raise ValueError("confirmation requires registered mode plus development manifest and authorization")
        from scripts.verify_controlled_property_run_manifest import verify_manifest
        dev_path = args.development_manifest.resolve(strict=True)
        auth_path = args.authorization.resolve(strict=True)
        dev_manifest = json.loads(dev_path.read_text())
        auth = json.loads(auth_path.read_text())
        if verify_manifest(dev_path, ROOT).get("status") != "PASS":
            raise ValueError("development manifest did not independently verify")
        if auth.get("status") != "PASS" or auth.get("confirmation_dataset_generation_allowed") is not True or auth.get("development_manifest_sha256") != sha256(dev_path) or auth.get("development_run_id") != dev_manifest.get("run_id"):
            raise ValueError("development gate authorization failed or does not match manifest")
        if auth.get("lanes", {}).get("H1", {}).get("status") != "ELIGIBLE":
            raise ValueError("development gate did not authorize H1")
        if dev_manifest.get("artifacts", {}).get("fit_worlds", {}).get("sha256") != sha256(args.fit_worlds):
            raise ValueError("confirmation fit worlds differ from development")
        if dev_manifest.get("fit_configuration", {}).get("B") != FIT_CONFIGURATION:
            raise ValueError("development B fit configuration differs from frozen runner")

    eval_worlds = read_jsonl(args.worlds)
    seeds = sorted({row.get("seed") for row in fit_worlds})
    if not fit_worlds or not eval_worlds or sorted({row.get("seed") for row in eval_worlds}) != seeds:
        raise ValueError("fit/evaluation seed inventory mismatch")
    if any(row.get("partition") != "train" for row in fit_worlds):
        raise ValueError("H1 fitting requires train-only fit worlds")
    partitions = {row.get("partition") for row in eval_worlds}
    if len(partitions) != 1 or next(iter(partitions)) not in {"development", "confirmation"}:
        raise ValueError("evaluation input must contain exactly one development/confirmation partition")
    observed_partition = next(iter(partitions))
    if partition is not None and partition != observed_partition:
        raise ValueError("evaluation input partition does not match explicit partition")
    partition = observed_partition
    if args.mode == "registered":
        if tuple(seeds) != SEEDS:
            raise ValueError("registered H1 requires the five frozen seeds")
        expected = {seed: {n: 1000 for n in (16, 64)} for seed in SEEDS}
        actual = {seed: {n: sum(w.get("seed") == seed and w.get("scale", {}).get("entities") == n for w in fit_worlds) for n in (16, 64)} for seed in SEEDS}
        if actual != expected:
            raise ValueError(f"registered train seed/scale counts mismatch: {actual}")
        count = 100 if partition == "development" else 250
        expected_eval = {seed: {n: count for n in (16, 64)} for seed in SEEDS}
        actual_eval = {seed: {n: sum(w.get("seed") == seed and w.get("scale", {}).get("entities") == n for w in eval_worlds) for n in (16, 64)} for seed in SEEDS}
        if actual_eval != expected_eval:
            raise ValueError(f"registered evaluation seed/scale counts mismatch: {actual_eval}")
    model_dir = ensure_model_dir(args.model_dir)
    tokenizer, encoder = load_encoder(model_dir)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    parser_a = train_template_parser()
    predictions, extractions, timings, learned, fit_reports = [], [], [], [], {}
    warmup_reports = {}
    artifact_prefix = Path(output_dir.relative_to(ROOT).as_posix()) if output_dir.is_relative_to(ROOT.resolve()) else None
    if args.mode == "registered" and artifact_prefix is None:
        raise ValueError("registered output directory must be inside repository")

    for seed in seeds:
        seed_fit = [world for world in fit_worlds if world["seed"] == seed]
        if partition == "confirmation":
            matches = [item for item in dev_manifest.get("learned_artifacts", []) if item.get("route") == "B" and item.get("seed") == seed and item.get("scale_entities") is None]
            if len(matches) != 1:
                raise ValueError(f"development B head missing for seed {seed}")
            entry = matches[0]
            head_path = (ROOT / entry["path"]).resolve(strict=True)
            if not head_path.is_relative_to(ROOT.resolve()) or head_path.stat().st_size != entry["bytes"] or sha256(head_path) != entry["sha256"]:
                raise ValueError("development B head path/size/hash mismatch")
            head = make_head()
            head.load_state_dict(load_file(str(head_path), device="cpu"), strict=True)
            head.eval()
        else:
            fit_wall_start, fit_cpu_start = time.perf_counter_ns(), time.process_time_ns()
            with tempfile.TemporaryDirectory(prefix=f"legacy_ar_h1_cache_{seed}_") as temp_name:
                cache = prepare_ragged_cache(seed_fit, seed, tokenizer, encoder, Path(temp_name))
                cache_wall_ns = time.perf_counter_ns() - fit_wall_start
                head = fit_head(cache, seed)
                fit_reports[str(seed)] = {"fit_fact_rows": cache["rows"], "cache_state_bytes": cache["state_bytes"],
                                          "cache_state_sha256": cache["state_sha256"], "cache_label_sha256": cache["label_sha256"],
                                          "offline_tokenization_ns": cache["offline_tokenization_ns"],
                                          "offline_encoder_ns": cache["offline_encoder_ns"],
                                          "cache_build_wall_ns": cache_wall_ns,
                                          "fit_total_wall_ns": time.perf_counter_ns() - fit_wall_start,
                                          "fit_total_cpu_ns": time.process_time_ns() - fit_cpu_start}
            rel = Path("models") / "B" / f"seed_{seed}" / "head.safetensors"
            path = output_dir / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            save_file({name: tensor.detach().cpu().contiguous() for name, tensor in head.state_dict().items()}, str(path))
            learned.append({"route": "B", "seed": seed, "scale_entities": None,
                            "path": (artifact_prefix / rel).as_posix() if artifact_prefix is not None else rel.as_posix(),
                            "bytes": path.stat().st_size, "sha256": sha256(path), "format": "safetensors"})
        seed_eval = [world for world in eval_worlds if world["seed"] == seed]
        if not warmup_reports:
            for entities in (16, 64):
                profile_world = build_world(909091, "train", entities, 0)
                warm_cpu_start = time.process_time_ns()
                warm_wall_start = time.perf_counter_ns()
                a_predictions, a_extractions, a_timing = evaluate_a(profile_world, parser_a)
                a_wall_ns = time.perf_counter_ns() - warm_wall_start
                warm_wall_start = time.perf_counter_ns()
                b_predictions, b_extractions, b_timing = evaluate_b(profile_world, tokenizer, encoder, head)
                b_wall_ns = time.perf_counter_ns() - warm_wall_start
                warmup_reports[str(entities)] = {
                    "profile_seed": 909091, "profile_partition": "train", "routes": ["A", "B"],
                    "a_wall_ns": a_wall_ns, "b_wall_ns": b_wall_ns,
                    "process_cpu_ns": time.process_time_ns() - warm_cpu_start,
                    "prediction_rows_discarded": len(a_predictions) + len(b_predictions),
                    "extraction_rows_discarded": len(a_extractions) + len(b_extractions),
                    "timing_group_count_discarded": len(a_timing) + len(b_timing),
                }
        for world in seed_eval:
            pred, ext, timing = evaluate_a(world, parser_a)
            predictions.extend(pred); extractions.extend(ext); timings.extend(timing)
            pred, ext, timing = evaluate_b(world, tokenizer, encoder, head)
            predictions.extend(pred); extractions.extend(ext); timings.extend(timing)

    write_jsonl(output_dir / "predictions.jsonl", predictions)
    write_jsonl(output_dir / "extractions.jsonl", extractions)
    write_jsonl(output_dir / "timing_records.jsonl", timings)
    model_files = []
    for filename in ("model.safetensors", "tokenizer.json", "config.json"):
        model_file = model_dir / filename
        item = {"filename": filename, "bytes": model_file.stat().st_size, "sha256": sha256(model_file)}
        if filename != "model.safetensors":
            item["git_blob_sha1"] = git_blob_sha1(model_file)
        model_files.append(item)
    report = {
        "status": "PASS_MECHANICS_ONLY" if args.mode == "mechanics-only" else "RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY",
        "study_id": SPEC["study_id"], "partition": partition, "routes": ["A", "B"],
        "fit_configuration": dev_manifest["fit_configuration"] if partition == "confirmation" else {"B": FIT_CONFIGURATION},
        "learned_artifacts": list(dev_manifest["learned_artifacts"]) if partition == "confirmation" else learned,
        "training_cache_reports": fit_reports,
        "warmup_profile": warmup_reports,
        "model": {"model_id": MODEL_ID, "revision": MODEL_REVISION, "weight_sha256": sha256(model_dir / "model.safetensors"),
                  "files": model_files},
        "input_hashes": {"fit_worlds": sha256(args.fit_worlds), "worlds": sha256(args.worlds)},
        "output_hashes": {name: sha256(output_dir / name) for name in ("predictions.jsonl", "extractions.jsonl", "timing_records.jsonl")},
        "environment": {"python": platform.python_version(), "platform": platform.platform(), "torch": torch.__version__,
                        "numpy": np.__version__, "threads": torch.get_num_threads(), "device": "cpu", "precision": "float32"},
        "scope": "H1 A/B fact extraction to fixed marker executor; no H2, H3, or efficiency adjudication",
    }
    (output_dir / "runner_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "prediction_rows": len(predictions), "extraction_rows": len(extractions),
                      "timing_rows": len(timings), "heads": len(report["learned_artifacts"]), "partition": partition}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
