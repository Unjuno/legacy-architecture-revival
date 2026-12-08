#!/usr/bin/env python3
"""Data-free profile of the remaining synthetic property-task runtime paths."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GENERATOR_PATH = ROOT / "scripts/generate_controlled_property_inheritance.py"
AUDITOR_PATH = ROOT / "scripts/audit_controlled_property_inheritance.py"
RUNTIME_PATH = ROOT / "experiments/controlled_property_inheritance/runtime.py"
REPLAY_PATH = ROOT / "scripts/replay_controlled_property_profile.py"
SPEC_PATH = ROOT / "experiments/controlled_property_inheritance/study_spec_001.json"
PROFILE_SEED = 909091
COUNTS = {"development": 200, "confirmation": 500}
H2_PER_PARTITION = 5


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def timed(phases: dict, name: str, fn):
    cpu, wall = time.process_time(), time.perf_counter()
    value = fn()
    phases[name] = {
        "process_cpu_seconds": time.process_time() - cpu,
        "wall_seconds": time.perf_counter() - wall,
    }
    return value


def h2_indices(study_seed: int, partition: str, count: int) -> set[int]:
    key = f"legacy-ar:controlled-property-inheritance:v1:h2-world-sample:{study_seed}:{partition}:16"
    seed = int.from_bytes(hashlib.sha256(key.encode()).digest()[:16], "little")
    return set(sorted(np.random.Generator(np.random.PCG64(seed)).permutation(count)[:H2_PER_PARTITION].tolist()))


def jsonl_write(stream, row):
    stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def make_triple_text(world):
    facts = world["annotations"]["facts"]
    return "\n".join(f"{f['relation']}|{f['subject']}|{f['object']}" for f in facts)


def make_answer_text(world, questions):
    answers = {row["query_id"]: row["answer"] for row in world["annotations"]["answers"]}
    return "\n".join(answers[q["query_id"]] for q in questions)


def write_record_pair(expected_stream, observed_stream, world_id, route, cell, query_id, output):
    common = {"world_id": world_id, "route": route, "cell": str(cell), "query_id": query_id}
    jsonl_write(expected_stream, common)
    jsonl_write(observed_stream, {**common, "output": output})


def bootstrap_profile(n_clusters: int, metric_count: int, replicates: int, seed: int) -> dict:
    rng = np.random.Generator(np.random.PCG64(seed))
    paired = rng.choice(np.array([-1.0, 0.0, 1.0]), size=(5, n_clusters, metric_count), p=[0.2, 0.6, 0.2])
    draws = np.empty((replicates, metric_count), dtype=np.float64)
    chunk_size = 32
    cursor = 0
    while cursor < replicates:
        size = min(chunk_size, replicates - cursor)
        sampled_seeds = rng.integers(0, 5, size=(size, 5))
        sampled_clusters = rng.integers(0, n_clusters, size=(size, 5, n_clusters))
        selected = paired[sampled_seeds[:, :, None], sampled_clusters, :]
        draws[cursor : cursor + size] = selected.mean(axis=(1, 2))
        cursor += size
    interval = np.quantile(draws, [0.025, 0.975])
    return {
        "replicates": replicates,
        "clusters_per_seed": n_clusters,
        "paired_endpoints": metric_count,
        "draw_sha256": hashlib.sha256(draws.tobytes()).hexdigest(),
        "percentile_interval_computed": True,
        "interval_sha256": hashlib.sha256(interval.tobytes()).hexdigest(),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report_path = args.report.resolve()
    if report_path.exists():
        parser.error(f"refusing to overwrite report: {report_path}")

    gen = load_module("remaining_paths_generator", GENERATOR_PATH)
    runtime = load_module("controlled_property_runtime", RUNTIME_PATH)
    registered_seeds = list(gen.SPEC["partition_seeds"])
    if PROFILE_SEED in registered_seeds:
        raise RuntimeError("profile-only seed collides with registered seeds")

    import torch
    from torch import nn

    torch.set_num_threads(1)
    torch.manual_seed(910007)
    phases: dict[str, dict] = {}
    profile_world_count = 0
    h1_fact_count = 0
    h3_query_count = 0
    h2_world_count = 0
    h2_route_count = 0
    replay_report = None
    bootstraps = {}
    per_partition_hashes = []
    h1_fact_token_counts = []
    start_cpu, start_wall = time.process_time(), time.perf_counter()
    status = "PASS_REMAINING_PATHS_PROFILE_ONLY"
    error = None

    with tempfile.TemporaryDirectory(prefix=f"legacy-ar-rempaths-{PROFILE_SEED}-") as temp_name:
        temp = Path(temp_name)
        worlds = []
        profile_paths = []
        for partition, count in COUNTS.items():
            path = temp / f"profile_only_{partition}.jsonl"
            c0, w0 = time.process_time(), time.perf_counter()
            generated = gen.build_dataset_partition(partition, PROFILE_SEED, path, count_override=count)
            phases[f"generate_{partition}"] = {
                "process_cpu_seconds": time.process_time() - c0,
                "wall_seconds": time.perf_counter() - w0,
                "worlds": generated["world_count"],
                "bytes": path.stat().st_size,
                "sha256": generated["sha256"],
            }
            per_partition_hashes.append(generated["sha256"])
            profile_paths.append(path)
        load_cpu0, load_wall0 = time.process_time(), time.perf_counter()
        for path in profile_paths:
            with path.open(encoding="utf-8") as stream:
                worlds.extend(json.loads(line) for line in stream)
        profile_world_count = len(worlds)
        phases["read_and_parse_synthetic_profile_jsonl"] = {
            "process_cpu_seconds": time.process_time() - load_cpu0,
            "wall_seconds": time.perf_counter() - load_wall0,
            "worlds": profile_world_count,
        }

        expected_path, observed_path = temp / "expected.jsonl", temp / "observed.jsonl"
        h1_cpu0, h1_wall0 = time.process_time(), time.perf_counter()
        with expected_path.open("x", encoding="utf-8") as expected_stream, observed_path.open("x", encoding="utf-8") as observed_stream:
            for world in worlds:
                n = world["scale"]["entities"]
                c = world["scale"]["categories"]
                v = world["scale"]["values"]
                story = world["inputs"]["story"]
                facts = world["annotations"]["facts"]
                triples = []
                token_count = 0
                for fact in facts:
                    tokens, labels = runtime.make_bio_tags(
                        story[fact["input_index"]], fact["subject"], fact["object"], fact["relation"]
                    )
                    token_count += len(tokens)
                    h1_fact_token_counts.append(len(tokens))
                    triples.append(runtime.decode_bio_fact(tokens, labels))
                h1_fact_count += len(facts)
                h1_graph = runtime.build_graph(runtime.parse_triples(
                    "\n".join("|".join(row) for row in triples), n, c, v
                ))
                for question in world["inputs"]["questions"]:
                    entity = runtime.parse_query(question["text"], n)
                    answer = runtime.marker_answer(h1_graph, entity)
                    write_record_pair(expected_stream, observed_stream, world["world_id"], "h1_bio_marker", "all", question["query_id"], answer)

                del token_count

        phases["h1_bio_decode_graph_query_marker_and_record"] = {
            "process_cpu_seconds": time.process_time() - h1_cpu0,
            "wall_seconds": time.perf_counter() - h1_wall0,
            "facts": h1_fact_count,
        }

        # Profile the exact affine head at the conservative registered maximum
        # token length, with batch 256 sentences. Logits are discarded.
        import torch.nn as nn
        bio_head = nn.Linear(384, 7).eval()
        head_cpu0, head_wall0 = time.process_time(), time.perf_counter()
        with torch.inference_mode():
            for start in range(0, len(h1_fact_token_counts), 256):
                sentence_count = min(256, len(h1_fact_token_counts) - start)
                hidden = torch.zeros((sentence_count * 64, 384), dtype=torch.float32)
                bio_head(hidden)
        phases["h1_affine_head_maxlen64_batch256"] = {
            "process_cpu_seconds": time.process_time() - head_cpu0,
            "wall_seconds": time.perf_counter() - head_wall0,
            "sentences": len(h1_fact_token_counts),
            "max_tokens_per_sentence": 64,
            "nonpadding_tokens_profiled": sum(h1_fact_token_counts),
        }

        # Exercise direct/extraction parsing again as an isolated H2 cost measurement.
        h2_cpu0, h2_wall0 = time.process_time(), time.perf_counter()
        h2_expected_path, h2_observed_path = temp / "h2_expected.jsonl", temp / "h2_observed.jsonl"
        with h2_expected_path.open("x", encoding="utf-8") as h2_expected, h2_observed_path.open("x", encoding="utf-8") as h2_observed:
            for world in worlds:
                if world["scale"]["entities"] != 16:
                    continue
                selected = h2_indices(world["seed"], world["partition"], COUNTS[world["partition"]] // 2)
                if world["world_index"] not in selected:
                    continue
                h2_world_count += 1
                n, c, v = world["scale"]["entities"], world["scale"]["categories"], world["scale"]["values"]
                triple_text = make_triple_text(world)
                graph = runtime.build_graph(runtime.parse_triples(triple_text, n, c, v))
                for q_count in (1, 4, 16):
                    questions = world["inputs"]["questions"][:q_count]
                    direct = runtime.parse_direct_answers(make_answer_text(world, questions), q_count, v)
                    for question, answer in zip(questions, direct):
                        write_record_pair(h2_expected, h2_observed, world["world_id"], "h2_direct_parse", q_count, question["query_id"], answer)
                    for question in questions:
                        answer = runtime.marker_answer(graph, runtime.parse_query(question["text"], n))
                        write_record_pair(h2_expected, h2_observed, world["world_id"], "h2_extract_marker", q_count, question["query_id"], answer)
                    h2_route_count += q_count * 2
        with expected_path.open("a", encoding="utf-8") as expected_stream, h2_expected_path.open(encoding="utf-8") as h2_expected:
            expected_stream.write(h2_expected.read())
        with observed_path.open("a", encoding="utf-8") as observed_stream, h2_observed_path.open(encoding="utf-8") as h2_observed:
            observed_stream.write(h2_observed.read())
        phases["h2_strict_direct_extract_parse_and_marker"] = {
            "process_cpu_seconds": time.process_time() - h2_cpu0,
            "wall_seconds": time.perf_counter() - h2_wall0,
            "selected_small_worlds": h2_world_count,
            "route_query_rows": h2_route_count,
        }

        model_cpu0, model_wall0 = time.process_time(), time.perf_counter()
        model_by_scale = {}
        for n, c, v in ((16, 8, 8), (64, 32, 32)):
            dim = n * c + c * v + n
            model_by_scale[n] = nn.Sequential(nn.Linear(dim, 128), nn.ReLU(), nn.Linear(128, v)).eval()
        phases["instantiate_random_h3_head_shapes"] = {
            "process_cpu_seconds": time.process_time() - model_cpu0,
            "wall_seconds": time.perf_counter() - model_wall0,
            "parameter_counts": {
                str(n): sum(parameter.numel() for parameter in model.parameters())
                for n, model in model_by_scale.items()
            },
        }

        graph_cpu0, graph_wall0 = time.process_time(), time.perf_counter()
        h3_worlds = []
        for world in worlds:
            n, c, v = world["scale"]["entities"], world["scale"]["categories"], world["scale"]["values"]
            triples = [
                (fact["relation"], fact["subject"], fact["object"])
                for fact in world["annotations"]["facts"]
            ]
            graph = runtime.build_graph(triples)
            base = runtime.make_graph_feature_base(graph, n, c, v)
            h3_worlds.append((world, graph, base))
        phases["h3_oracle_graph_and_feature_base"] = {
            "process_cpu_seconds": time.process_time() - graph_cpu0,
            "wall_seconds": time.perf_counter() - graph_wall0,
            "worlds": len(h3_worlds),
        }

        marker_cpu0, marker_wall0 = time.process_time(), time.perf_counter()
        for world, graph, _ in h3_worlds:
            n = world["scale"]["entities"]
            q_cells = gen.SCALE_ROWS[n]["h3_query_counts"]
            for q_count in q_cells:
                for question in world["inputs"]["questions"][:q_count]:
                    entity = runtime.parse_query(question["text"], n)
                    runtime.marker_answer(graph, entity)
                    h3_query_count += 1
        phases["h3_marker_registered_q_cells"] = {
            "process_cpu_seconds": time.process_time() - marker_cpu0,
            "wall_seconds": time.perf_counter() - marker_wall0,
            "query_rows": h3_query_count,
        }

        h3_expected_path, h3_observed_path = temp / "h3_expected.jsonl", temp / "h3_observed.jsonl"
        batch1_cpu0, batch1_wall0 = time.process_time(), time.perf_counter()
        batch1_digest = hashlib.sha256()
        with h3_expected_path.open("x", encoding="utf-8") as h3_expected, h3_observed_path.open("x", encoding="utf-8") as h3_observed:
            with torch.inference_mode():
                for world, _, base in h3_worlds:
                    n = world["scale"]["entities"]
                    model = model_by_scale[n]
                    for q_count in gen.SCALE_ROWS[n]["h3_query_counts"]:
                        for question in world["inputs"]["questions"][:q_count]:
                            entity = runtime.parse_query(question["text"], n)
                            feature = runtime.make_mlp_feature(base, entity, n)
                            value = int(model(torch.from_numpy(feature).unsqueeze(0)).argmax(dim=-1).item())
                            answer = f"value_{value:02d}"
                            batch1_digest.update(answer.encode())
                            write_record_pair(h3_expected, h3_observed, world["world_id"], "h3_mlp_batch1", q_count, question["query_id"], answer)
        with expected_path.open("a", encoding="utf-8") as expected_stream, h3_expected_path.open(encoding="utf-8") as h3_expected:
            expected_stream.write(h3_expected.read())
        with observed_path.open("a", encoding="utf-8") as observed_stream, h3_observed_path.open(encoding="utf-8") as h3_observed:
            observed_stream.write(h3_observed.read())
        phases["h3_mlp_batch_one_inference"] = {
            "process_cpu_seconds": time.process_time() - batch1_cpu0,
            "wall_seconds": time.perf_counter() - batch1_wall0,
            "query_rows": h3_query_count,
            "output_digest": batch1_digest.hexdigest(),
        }

        # Q-batched H3 forwards measure the second registered serving unit.
        batchq_cpu0, batchq_wall0 = time.process_time(), time.perf_counter()
        batchq_rows = 0
        batchq_digest = hashlib.sha256()
        with torch.inference_mode():
            for world, _, base in h3_worlds:
                n = world["scale"]["entities"]
                model = model_by_scale[n]
                for q_count in gen.SCALE_ROWS[n]["h3_query_counts"]:
                    questions = world["inputs"]["questions"][:q_count]
                    features = np.stack([
                        runtime.make_mlp_feature(base, runtime.parse_query(q["text"], n), n)
                        for q in questions
                    ])
                    outputs = model(torch.from_numpy(features)).argmax(dim=-1).tolist()
                    batchq_rows += len(outputs)
                    batchq_digest.update(bytes(outputs))
        phases["h3_mlp_q_batched_inference"] = {
            "process_cpu_seconds": time.process_time() - batchq_cpu0,
            "wall_seconds": time.perf_counter() - batchq_wall0,
            "query_rows": batchq_rows,
            "output_digest": batchq_digest.hexdigest(),
        }

        replay_report_path = temp / "replay_report.json"
        replay_cpu0, replay_wall0 = time.process_time(), time.perf_counter()
        replay_proc = subprocess.run(
            [sys.executable, str(REPLAY_PATH), "--expected", str(expected_path), "--observed", str(observed_path), "--report", str(replay_report_path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if replay_proc.returncode != 0:
            raise RuntimeError(f"integrity replay failed: {replay_proc.stderr[-1000:]}")
        replay_report = json.loads(replay_report_path.read_text())
        if replay_report["status"] != "PASS_PROFILE_INTEGRITY_ONLY":
            raise RuntimeError("independent integrity replay did not pass")
        if profile_world_count != 700 or h1_fact_count != 42000:
            raise RuntimeError("profile world/fact counts differ from the frozen workload")
        if h2_world_count != 10 or h2_route_count != 420:
            raise RuntimeError("H2 profile sample/route counts differ from Amendment 005")
        if h3_query_count != 35700 or replay_report["records"] != 64120:
            raise RuntimeError("H3 query or replay row count differs from the frozen workload")
        phases["independent_integrity_replay"] = {
            "parent_process_cpu_seconds": time.process_time() - replay_cpu0,
            "wall_seconds": time.perf_counter() - replay_wall0,
            **replay_report,
        }

        # Profile fixed 10k hierarchical paired cluster bootstrap draws using
        # synthetic dummy outcomes only; no confidence interval is interpreted.
        bootstraps["h1_h3_development"] = timed(
            phases, "bootstrap_h1_h3_development_10000", lambda: bootstrap_profile(200, 7, 10000, 910007)
        )
        bootstraps["h1_h3_confirmation"] = timed(
            phases, "bootstrap_h1_h3_confirmation_10000", lambda: bootstrap_profile(500, 7, 10000, 910008)
        )
        bootstraps["h2_development"] = timed(
            phases, "bootstrap_h2_development_10000", lambda: bootstrap_profile(5, 3, 10000, 910009)
        )
        bootstraps["h2_confirmation"] = timed(
            phases, "bootstrap_h2_confirmation_10000", lambda: bootstrap_profile(5, 3, 10000, 910010)
        )

    total_cpu = time.process_time() - start_cpu
    total_wall = time.perf_counter() - start_wall
    gen_cpu = sum(phases[p]["process_cpu_seconds"] for p in phases if p.startswith("generate_"))
    other_cpu = sum(
        row.get("process_cpu_seconds", row.get("parent_process_cpu_seconds", 0.0))
        for key, row in phases.items()
        if not key.startswith("generate_")
    )
    projected_other_raw = other_cpu * 5
    generator_audit_five_seed_raw = 8.127304519 * 5
    previously_measured_raw = 11577.4
    preflight_cpu_reserve = 27.882628
    projected_full_raw = previously_measured_raw + generator_audit_five_seed_raw + projected_other_raw + preflight_cpu_reserve
    projected_with_margin = projected_full_raw * 1.5
    status = "PASS_REMAINING_PATHS_PROFILE_ONLY"
    if projected_other_raw > 2781.963477405:
        status = "NOT_RUN_BUDGET_EXCEEDED"
    max_rss_kib = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    if max_rss_kib >= 12 * 1024 * 1024:
        status = "NOT_RUN_BUDGET_EXCEEDED"

    result = {
        "status": status,
        "profile_only": True,
        "profile_seed": PROFILE_SEED,
        "registered_seeds_used": False,
        "registered_data_generated": False,
        "pretrained_model_weights_loaded_or_invoked": False,
        "random_untrained_mlp_heads_invoked": True,
        "trained_h3_model_used": False,
        "teacher_outputs_used": False,
        "task_accuracy_or_gold_comparison": False,
        "profile_world_count": profile_world_count,
        "h1_fact_count": h1_fact_count,
        "h3_query_count": h3_query_count,
        "h2_selected_world_count": h2_world_count,
        "h2_parser_and_marker_query_rows": h2_route_count,
        "phases": phases,
        "bootstrap_dummy_outcome_summaries": bootstraps,
        "total_process_cpu_seconds": total_cpu,
        "total_wall_seconds": total_wall,
        "peak_process_rss_kib": max_rss_kib,
        "budget_projection": {
            "previously_measured_component_subtotal_cpu_seconds": previously_measured_raw,
            "generation_audit_five_seed_cpu_seconds": generator_audit_five_seed_raw,
            "other_profiled_paths_five_seed_cpu_seconds": projected_other_raw,
            "conservative_model_preflight_cpu_reserve_seconds": preflight_cpu_reserve,
            "total_projected_raw_cpu_seconds": projected_full_raw,
            "total_with_1_5x_margin_cpu_seconds": projected_with_margin,
            "cap_cpu_seconds": 21600,
            "remaining_other_path_raw_allowance_cpu_seconds": 2781.963477405,
        },
        "source_sha256": {
            "generator": file_hash(GENERATOR_PATH),
            "auditor": file_hash(AUDITOR_PATH),
            "runtime": file_hash(RUNTIME_PATH),
            "profile_script": file_hash(Path(__file__).resolve()),
            "replay_script": file_hash(REPLAY_PATH),
            "study_spec": file_hash(SPEC_PATH),
        },
        "runtime": {"python": platform.python_version(), "platform": platform.platform(), "numpy": np.__version__},
        "profile_partition_hashes": per_partition_hashes,
        "limitations": [
            "BIO tags are synthesized from profile-only annotations; decoder timing is not extraction accuracy",
            "MLP weights are random and untrained; inference timing is not H3 quality",
            "valid synthetic outputs are used; parser timing is not teacher adequacy or malformed-output rate",
            "MiniLM and FLAN weights and their measured encoder/generation costs are covered by earlier profiles, not this run",
            "one nonregistered profile seed; no registered task outcomes or labels are accessed",
        ],
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if status == "PASS_REMAINING_PATHS_PROFILE_ONLY" else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        report_arg = None
        for index, value in enumerate(sys.argv[:-1]):
            if value == "--report":
                report_arg = Path(sys.argv[index + 1]).resolve()
                break
        if report_arg is not None and not report_arg.exists():
            report_arg.parent.mkdir(parents=True, exist_ok=True)
            with report_arg.open("x", encoding="utf-8") as stream:
                json.dump(
                    {"status": "FAIL_PROFILE_MECHANICS", "error": f"{type(exc).__name__}: {exc}"},
                    stream,
                    indent=2,
                    sort_keys=True,
                )
                stream.write("\n")
        raise
