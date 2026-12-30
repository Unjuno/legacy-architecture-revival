#!/usr/bin/env python3
"""One isolated validation worker for R73; hard-coded to qa2_valid only."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import pickle
import platform
import resource
import sys
import tarfile
import time
from pathlib import Path

os.environ.update({"OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","MKL_NUM_THREADS":"1","NUMEXPR_NUM_THREADS":"1"})

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.babi_task02.runtime import parse_validation_stories, predict_story_query, lexical_extractor
from experiments.babi_task03_h1_h2_h3.representations import EventStudent, SpacyEventParser

ARCHIVE = ROOT / "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
ARCHIVE_SHA = "0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
MEMBER = "tasks_1-20_v1-2/en-valid/qa2_valid.txt"
MODEL_ROOT = ROOT / "results/r40_babi_task03_h1_h2_h3_20261205_r1"
MODEL_SHA = {4101:"8f9fca5ee733878bd32a78ceba2e2ae4448a43dcae73323a5299010003e30a79",4102:"0f7549b9c1fe07f0533e8b21e207e1973e626bfaba7a45b49312882ede1061e2",4103:"d063f92ec6bf16cd3cb0a987692f5a8fb73f9941d4a4e431d377010e04ee893c"}
MODEL_BYTES = 40445


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_valid_member():
    raw_archive = ARCHIVE.read_bytes()
    if sha(raw_archive) != ARCHIVE_SHA:
        raise SystemExit("source archive hash mismatch")
    with tarfile.open(ARCHIVE, "r:gz") as tf:
        member = tf.getmember(MEMBER)
        file = tf.extractfile(member)
        if file is None:
            raise SystemExit("validation member missing")
        raw = file.read()
    return raw, member.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", choices=("A", "D", "C"), required=True)
    ap.add_argument("--seed", type=int, choices=tuple(MODEL_SHA))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    root = ROOT
    out = args.output if args.output.is_absolute() else root / args.output
    if out.exists():
        raise SystemExit(f"preserve worker attempt: {out}")
    if (args.method == "C") != (args.seed is not None):
        raise SystemExit("C needs a registered seed; A and D do not accept seeds")
    out.mkdir(parents=True)
    t0 = time.perf_counter()
    raw, member_bytes = read_valid_member()
    data_ready = time.perf_counter()
    stories, parse_errors = parse_validation_stories(raw.decode("utf-8"))
    if parse_errors:
        raise SystemExit(f"validation schema parse errors: {len(parse_errors)}")
    if not stories or any(not s.queries for s in stories):
        raise SystemExit("validation corpus has empty stories or no questions")
    model_bytes = 0
    if args.method == "A":
        extractor = lexical_extractor
        model_seconds = 0.0
    elif args.method == "D":
        start = time.perf_counter()
        model = SpacyEventParser()
        model_seconds = time.perf_counter() - start
        extractor = model.parse
    else:
        path = MODEL_ROOT / f"C_seed{args.seed}.pkl"
        model_raw = path.read_bytes()
        if len(model_raw) != MODEL_BYTES or sha(model_raw) != MODEL_SHA[args.seed]:
            raise SystemExit("frozen C artifact identity mismatch")
        start = time.perf_counter()
        model = pickle.loads(model_raw)
        if not isinstance(model, EventStudent) or not model._fitted:
            raise SystemExit("frozen C artifact is not a fitted EventStudent")
        model_seconds = time.perf_counter() - start
        model_bytes = len(model_raw)
        extractor = model.parse
    init_done = time.perf_counter()
    rows, latency = [], []
    for story in stories:
        for qi, query in enumerate(story.queries):
            q0 = time.perf_counter()
            prediction, diag = predict_story_query(story, query, extractor)
            elapsed = (time.perf_counter() - q0) * 1000
            latency.append({"story_id": story.story_id, "query_index": qi, "latency_ms": elapsed})
            row_key = f"{story.story_id}\0{qi}\0{query.line_id}\0{query.text.casefold()}"
            rows.append({"row_id": hashlib.sha256(row_key.encode()).hexdigest(), "story_id": story.story_id, "query_index": qi, "line_id": query.line_id, "gold": query.answer, "prediction": prediction, "correct": prediction == query.answer, **diag})
    (out / "predictions.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in rows))
    (out / "latency.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in latency))
    modules = sorted({name.split(".")[0] for name in sys.modules})
    report = {
        "study_id":"R73","split":"validation","source_archive_sha256":ARCHIVE_SHA,
        "source_member":MEMBER,"source_member_bytes":member_bytes,"source_member_sha256":sha(raw),
        "method":args.method,"seed":args.seed,"queries":len(rows),"stories":len(stories),
        "accuracy":sum(r["correct"] for r in rows)/len(rows),
        "unparsed_facts":sum(r["facts_unparsed"] for r in rows),
        "query_parse_failures":sum(r["query_parse_failed"] for r in rows),
        "model_artifact_bytes":model_bytes,"model_load_seconds":model_seconds,
        "source_load_seconds":data_ready-t0,"process_seconds_after_imports":init_done-t0,
        "peak_rss_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
        "imports":{"spacy":"spacy" in modules,"torch":"torch" in modules,"transformers":"transformers" in modules,"numpy":"numpy" in modules,"sklearn":"sklearn" in modules},
        "environment":{"python":sys.version,"platform":platform.platform(),"numpy":importlib.metadata.version("numpy"),"scikit_learn":importlib.metadata.version("scikit-learn"),"spacy":importlib.metadata.version("spacy") if "spacy" in modules else None,"spaCy_model":importlib.metadata.version("en-core-web-sm") if "spacy" in modules else None,"logical_cpus":os.cpu_count(),"backend":"single-thread CPU"},
    }
    (out / "worker.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps({"method":args.method,"seed":args.seed,"queries":len(rows),"accuracy":report["accuracy"],"unparsed_facts":report["unparsed_facts"],"peak_rss_bytes":report["peak_rss_bytes"]},sort_keys=True))


if __name__ == "__main__":
    main()
